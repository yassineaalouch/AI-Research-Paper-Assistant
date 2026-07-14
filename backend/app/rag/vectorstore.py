"""Sharded FAISS storage with an on-disk layout and an in-memory LRU cache.

Layout per paper (paper_dir/faiss/):
    manifest.json     - embedding dim, shard size, shard count, total vectors
    shard-00000.faiss - FAISS IndexFlatIP holding up to FAISS_SHARD_SIZE vectors
    shard-00000.json  - chunk texts + metadata aligned with the shard rows

Vectors are L2-normalized so inner product equals cosine similarity.
Only up to FAISS_CACHE_SHARDS shards live in memory at once (global LRU),
so processing many papers does not bloat RAM.
"""

import json
import logging
import threading
from collections import OrderedDict
from pathlib import Path

import faiss
import numpy as np

from app.core.errors import APIError
from app.core.settings import get_settings
from app.rag.documents import Chunk
from app.services.llm.client import embed_query, embed_texts

logger = logging.getLogger(__name__)

_cache_lock = threading.Lock()
_shard_cache: OrderedDict[str, tuple[faiss.Index, list[dict]]] = OrderedDict()


def _normalize(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0.0] = 1.0
    return matrix / norms


def _load_shard(shard_path: Path) -> tuple[faiss.Index, list[dict]]:
    """Load a shard through the global LRU cache."""
    key = str(shard_path.resolve())
    settings = get_settings()
    with _cache_lock:
        if key in _shard_cache:
            _shard_cache.move_to_end(key)
            return _shard_cache[key]

    index = faiss.read_index(str(shard_path))
    payload = json.loads(shard_path.with_suffix(".json").read_text(encoding="utf-8"))

    with _cache_lock:
        _shard_cache[key] = (index, payload)
        _shard_cache.move_to_end(key)
        while len(_shard_cache) > settings.faiss_cache_shards:
            evicted_key, _ = _shard_cache.popitem(last=False)
            logger.debug("Evicted FAISS shard from cache: %s", evicted_key)
    return index, payload


async def save_faiss_index(chunks: list[Chunk], target_dir: Path) -> None:
    settings = get_settings()
    target_dir.mkdir(parents=True, exist_ok=True)

    vectors = await embed_texts([chunk.text for chunk in chunks])
    matrix = _normalize(np.asarray(vectors, dtype=np.float32))
    dim = matrix.shape[1]

    shard_size = settings.faiss_shard_size
    shard_count = 0
    start = 0
    while start < len(chunks):
        end = min(start + shard_size, len(chunks))
        shard_index = faiss.IndexFlatIP(dim)
        shard_index.add(matrix[start:end])

        shard_path = target_dir / f"shard-{shard_count:05d}.faiss"
        faiss.write_index(shard_index, str(shard_path))
        shard_path.with_suffix(".json").write_text(
            json.dumps([chunks[i].to_dict() for i in range(start, end)], ensure_ascii=True),
            encoding="utf-8",
        )
        shard_count += 1
        start = end

    (target_dir / "manifest.json").write_text(
        json.dumps(
            {
                "dim": dim,
                "shard_size": shard_size,
                "shard_count": shard_count,
                "total_vectors": len(chunks),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    logger.info("Saved %s vectors across %s shard(s) in %s", len(chunks), shard_count, target_dir)


async def search_index(target_dir: Path, query: str, k: int) -> list[Chunk]:
    manifest_path = target_dir / "manifest.json"
    if not manifest_path.exists():
        raise APIError("Vector index not found for this paper", status_code=404)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    query_vector = np.asarray([await embed_query(query)], dtype=np.float32)
    query_vector = _normalize(query_vector)

    # Search every shard, keep the global top-k by cosine similarity.
    scored: list[tuple[float, dict]] = []
    shard_id = 0
    while shard_id < manifest["shard_count"]:
        shard_path = target_dir / f"shard-{shard_id:05d}.faiss"
        index, payload = _load_shard(shard_path)
        scores, ids = index.search(query_vector, min(k, index.ntotal))
        for score, row in zip(scores[0].tolist(), ids[0].tolist()):
            if row >= 0:
                scored.append((float(score), payload[row]))
        shard_id += 1

    scored.sort(key=lambda item: item[0], reverse=True)
    results: list[Chunk] = []
    for score, chunk_payload in scored[:k]:
        chunk = Chunk.from_dict(chunk_payload)
        chunk.metadata["score"] = score
        results.append(chunk)
    return results
