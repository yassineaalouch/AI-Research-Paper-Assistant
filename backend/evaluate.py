"""Native RAG evaluation primitive (G-Eval / RAGAS-style, no external eval libs).

Metrics:
  faithfulness       - decompose the answer into atomic claims, then verify each
                       claim against the retrieved context (supported / total).
  context_precision  - judge each retrieved chunk's relevance to the question,
                       rank-weighted like RAGAS precision@k.

Usage (from backend/, venv active):
  python evaluate.py --paper-id <uuid>
  python evaluate.py --paper-id <uuid> --questions questions.json
  python evaluate.py --list-papers

questions.json format: ["question 1", "question 2", ...]
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from app.core.settings import get_settings
from app.prompts.templates import CHAT_PROMPT
from app.services.llm.client import generate_json, generate_text
from app.utils.paper_context import build_context_for_paper
from app.utils.storage import ensure_paper_exists

RATE_LIMIT_RETRIES = 4
RATE_LIMIT_WAIT_SECONDS = 30

DEFAULT_QUESTIONS = [
    "What is the main contribution of this paper?",
    "What methodology or model architecture does the paper propose?",
    "What datasets and evaluation metrics are used, and what are the key results?",
]

CLAIM_EXTRACTION_PROMPT = """Decompose the following answer into a list of short, atomic factual claims.
Return valid JSON: {{"claims": ["claim 1", "claim 2", ...]}}

Answer:
{answer}
"""

CLAIM_VERIFICATION_PROMPT = """You are verifying claims against a source context (G-Eval style).
For each claim, output verdict 1 if the claim is directly supported by the context, else 0.
Return valid JSON: {{"verdicts": [{{"claim": "...", "verdict": 0 or 1, "reason": "..."}}]}}

Context:
{context}

Claims:
{claims}
"""

CONTEXT_RELEVANCE_PROMPT = """You are judging retrieval quality.
For each numbered chunk, output verdict 1 if it contains information useful to answer the question, else 0.
Return valid JSON: {{"verdicts": [{{"chunk": 1, "verdict": 0 or 1}}]}}

Question:
{question}

Chunks:
{chunks}
"""


async def _call_patiently(coro_factory):
    """Free-tier friendly wrapper: waits and retries on 429 instead of crashing."""
    attempt = 0
    while True:
        try:
            return await coro_factory()
        except Exception as error:
            is_rate_limit = "429" in str(error) or "quota" in str(error).lower()
            if not is_rate_limit or attempt >= RATE_LIMIT_RETRIES:
                raise
            attempt += 1
            print(
                f"  Rate limited; waiting {RATE_LIMIT_WAIT_SECONDS}s "
                f"(retry {attempt}/{RATE_LIMIT_RETRIES})..."
            )
            await asyncio.sleep(RATE_LIMIT_WAIT_SECONDS)


async def _generate_json_patiently(prompt: str, *, list_key: str) -> dict:
    return await _call_patiently(lambda: generate_json(prompt, list_key=list_key))


async def score_faithfulness(answer: str, context: str) -> tuple[float, list[dict]]:
    claims_payload = await _generate_json_patiently(
        CLAIM_EXTRACTION_PROMPT.format(answer=answer), list_key="claims"
    )
    claims = [str(claim) for claim in claims_payload.get("claims", []) if str(claim).strip()]
    if not claims:
        return 0.0, []

    claims_block = "\n".join(f"- {claim}" for claim in claims)
    verdict_payload = await _generate_json_patiently(
        CLAIM_VERIFICATION_PROMPT.format(context=context, claims=claims_block),
        list_key="verdicts",
    )
    verdicts = [item for item in verdict_payload.get("verdicts", []) if isinstance(item, dict)]
    if not verdicts:
        return 0.0, []

    supported = sum(1 for item in verdicts if int(item.get("verdict", 0)) == 1)
    return supported / len(verdicts), verdicts


async def score_context_precision(question: str, chunk_texts: list[str]) -> float:
    """Rank-weighted precision@k as in RAGAS: mean over k of (precision@i * relevant_i)."""
    if not chunk_texts:
        return 0.0

    chunks_block = "\n\n".join(
        f"[{idx + 1}]\n{text[:1500]}" for idx, text in enumerate(chunk_texts)
    )
    payload = await _generate_json_patiently(
        CONTEXT_RELEVANCE_PROMPT.format(question=question, chunks=chunks_block),
        list_key="verdicts",
    )
    verdict_by_chunk: dict[int, int] = {}
    for item in payload.get("verdicts", []):
        if isinstance(item, dict):
            verdict_by_chunk[int(item.get("chunk", 0))] = int(item.get("verdict", 0))

    flags = [verdict_by_chunk.get(idx + 1, 0) for idx in range(len(chunk_texts))]
    total_relevant = sum(flags)
    if total_relevant == 0:
        return 0.0

    weighted_sum = 0.0
    hits = 0
    for position, flag in enumerate(flags, start=1):
        if flag == 1:
            hits += 1
            weighted_sum += hits / position
    return weighted_sum / total_relevant


async def evaluate_question(paper_dir: Path, question: str) -> dict:
    context, chunks = await build_context_for_paper(paper_dir, question)
    answer = await _call_patiently(
        lambda: generate_text(CHAT_PROMPT.format(context=context, question=question))
    )

    faithfulness, verdicts = await score_faithfulness(answer, context)
    precision = await score_context_precision(question, [chunk.text for chunk in chunks])

    return {
        "question": question,
        "answer": answer,
        "faithfulness": round(faithfulness, 3),
        "context_precision": round(precision, 3),
        "retrieved_chunks": len(chunks),
        "claim_verdicts": verdicts,
    }


async def run_evaluation(paper_id: str, questions: list[str]) -> dict:
    paper_dir = ensure_paper_exists(paper_id)
    results = []
    for question in questions:
        print(f"Evaluating: {question}")
        result = await evaluate_question(paper_dir, question)
        print(
            f"  faithfulness={result['faithfulness']:.3f}  "
            f"context_precision={result['context_precision']:.3f}"
        )
        results.append(result)

    report = {
        "paper_id": paper_id,
        "questions": len(results),
        "mean_faithfulness": round(
            sum(item["faithfulness"] for item in results) / len(results), 3
        ),
        "mean_context_precision": round(
            sum(item["context_precision"] for item in results) / len(results), 3
        ),
        "results": results,
    }

    report_path = paper_dir / "evaluation_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=True), encoding="utf-8")
    print(f"\nMean faithfulness:       {report['mean_faithfulness']:.3f}")
    print(f"Mean context precision:  {report['mean_context_precision']:.3f}")
    print(f"Report saved to: {report_path}")
    return report


def list_papers() -> None:
    settings = get_settings()
    papers_dir = settings.data_dir / "papers"
    if not papers_dir.exists():
        print("No papers ingested yet.")
        return
    for paper_dir in sorted(papers_dir.iterdir()):
        doc_path = paper_dir / "doc.json"
        if doc_path.exists():
            doc = json.loads(doc_path.read_text(encoding="utf-8"))
            print(f"{doc['paper_id']}  {doc['filename']}  ({doc['chunks']} chunks)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Native RAG evaluation (faithfulness + context precision)")
    parser.add_argument("--paper-id", help="Paper UUID under data/papers/")
    parser.add_argument("--questions", help="Path to JSON file with a list of questions")
    parser.add_argument("--list-papers", action="store_true", help="List ingested papers")
    args = parser.parse_args()

    if args.list_papers:
        list_papers()
        return

    if not args.paper_id:
        parser.error("--paper-id is required (or use --list-papers)")

    questions = DEFAULT_QUESTIONS
    if args.questions:
        questions = json.loads(Path(args.questions).read_text(encoding="utf-8"))

    asyncio.run(run_evaluation(args.paper_id, questions))


if __name__ == "__main__":
    sys.exit(main())
