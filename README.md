# AI Research Paper Assistant

### Assistant multimodal intelligent pour l’analyse et l’interrogation d’articles scientifiques

> **Système RAG multimodal** — ingestion PDF vision-aware · recherche vectorielle FAISS shardée · génération ancrée avec citations · artefacts scientifiques structurés · évaluation native de la qualité RAG.

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img alt="Next.js" src="https://img.shields.io/badge/Next.js-15-000000?style=flat-square&logo=nextdotjs&logoColor=white" />
  <img alt="Gemini" src="https://img.shields.io/badge/Google-Gemini-4285F4?style=flat-square&logo=google&logoColor=white" />
  <img alt="Claude" src="https://img.shields.io/badge/Anthropic-Claude-D4A27F?style=flat-square" />
  <img alt="FAISS" src="https://img.shields.io/badge/FAISS-Vector%20Search-00A3A1?style=flat-square" />
  <img alt="RAG" src="https://img.shields.io/badge/Architecture-Pure%20Python%20RAG-7B2CBF?style=flat-square" />
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green?style=flat-square" />
</p>

---

## Table des matières

1. [Contexte et problématique](#1-contexte-et-problématique)
2. [Objectif et valeur du projet](#2-objectif-et-valeur-du-projet)
3. [Contributions principales](#3-contributions-principales)
4. [Architecture globale](#4-architecture-globale)
5. [Pipeline d’ingestion multimodale](#5-pipeline-dingestion-multimodale)
6. [Boucle RAG (Python pur)](#6-boucle-rag-python-pur)
7. [Stockage vectoriel FAISS shardé](#7-stockage-vectoriel-faiss-shardé)
8. [Fonctionnalités applicatives](#8-fonctionnalités-applicatives)
9. [Frontend et expérience utilisateur](#9-frontend-et-expérience-utilisateur)
10. [Couche LLM et fournisseurs](#10-couche-llm-et-fournisseurs)
11. [Évaluation de la qualité RAG](#11-évaluation-de-la-qualité-rag)
12. [Structure du projet](#12-structure-du-projet)
13. [Stack technologique](#13-stack-technologique)
14. [Installation et lancement](#14-installation-et-lancement)
15. [Variables d’environnement](#15-variables-denvironnement)
16. [Documentation API](#16-documentation-api)
17. [Persistance disque (par article)](#17-persistance-disque-par-article)
18. [Perspectives](#18-perspectives)
19. [Licence](#19-licence)

---

## 1. Contexte et problématique

Les articles scientifiques sont des documents **multimodaux** : texte narratif, formules mathématiques, tableaux, figures et graphiques coexistent dans un même PDF. Les extracteurs textuels classiques (PyMuPDF, pdfminer, etc.) perdent fréquemment :

- les **formules** (souvent rendues en images ou en chemins vectoriels) ;
- la **structure des tableaux** ;
- le **contenu sémantique des figures** (courbes, architectures, schémas).

Par ailleurs, un chercheur qui lit un article a besoin de plus qu’un simple résumé : il veut **poser des questions ancrées**, obtenir des **citations**, extraire des **entités**, générer des **pistes de recherche** et évaluer sa compréhension (quiz). Les frameworks RAG génériques (wrappers type LangChain) masquent souvent la boucle de contrôle — ce qui nuit à la **reproductibilité** et à la **lisibilité scientifique** du système.

Ce projet répond à ces deux enjeux : **récupérer l’information multimodalement**, puis **raisonner de façon transparente et évaluable** sur le contenu d’un article.

---

## 2. Objectif et valeur du projet

**AI Research Paper Assistant** est une application complète (backend + frontend) qui permet à un chercheur de :

1. **Déposer** un PDF scientifique.
2. **Indexer** son contenu via un pipeline multimodal (texte natif + vision sélective).
3. **Interroger** l’article en langage naturel avec réponses streamées et citations.
4. **Générer** des artefacts académiques structurés (résumé, mots-clés, idées de recherche, quiz).
5. **Mesurer** la qualité du RAG (fidélité et précision du contexte) sans bibliothèque d’évaluation externe.

### Valeur pour un jury / un contexte doctoral

| Dimension | Apport |
|-----------|--------|
| **Scientifique** | Pipeline RAG explicite, métriques alignées sur la littérature (G-Eval / RAGAS-style), embeddings asymétriques document/query |
| **Technique** | Architecture en couches, orchestration Python pure (sans LangChain), FAISS shardé + cache LRU, vision bornée en coût |
| **Applicatif** | Interface bout-en-bout utilisable pour la lecture assistée d’articles |
| **Méthodologique** | Évaluation offline reproductible (`evaluate.py`) sur articles ingérés |

---

## 3. Contributions principales

1. **Ingestion multimodale à heuristiques de complexité** — détection des pages « difficiles » (texte sparse, images, dessins vectoriels denses), capture PNG, parsing Gemini Vision (LaTeX, tableaux Markdown, description structurelle des graphiques), fusion avec le texte natif PyMuPDF.
2. **Orchestration RAG en Python pur** — boucle `retrieve → prompt → generate/stream` écrite avec `asyncio`, sans abstraction opaque de framework agentique.
3. **Index FAISS shardé avec cache LRU global** — similarité cosinus exacte (`IndexFlatIP` + vecteurs L2-normalisés), mémoire bornée multi-articles.
4. **Artefacts scientifiques structurés** — résumé sectionné, extraction d’entités, 5 idées de recherche, quiz MCQ à 10 questions, avec cache disque.
5. **Évaluation native** — *faithfulness* (vérification claim-by-claim) et *context precision* (précision rangée type RAGAS), sans dépendance RAGAS/DeepEval.
6. **Double fournisseur LLM** — Claude ou Gemini pour chat/vision/JSON ; embeddings toujours Gemini (espace vectoriel stable).

---

## 4. Architecture globale

### Vue d’ensemble des composants

```mermaid
flowchart TB
    subgraph Frontend["Frontend — Next.js 15"]
        UI[Pages & Sidebar]
        CQ[TanStack Query]
        SSE[Chat SSE Client]
        UI --> CQ
        UI --> SSE
    end

    subgraph Backend["Backend — FastAPI"]
        API[API Routes /api]
        SVC[Services métier]
        LLM[LLM Dispatcher]
        RAG[Module RAG]
        API --> SVC
        SVC --> LLM
        SVC --> RAG
    end

    subgraph External["Fournisseurs externes"]
        Claude[Anthropic Claude]
        Gemini[Google Gemini<br/>Chat · Vision · Embeddings]
    end

    subgraph Storage["Stockage local"]
        PDF[(source.pdf)]
        Chunks[(chunks.jsonl)]
        FAISS[(FAISS shards)]
        Artifacts[(summary · quiz · …)]
    end

    UI -->|HTTP / SSE| API
    LLM --> Claude
    LLM --> Gemini
    RAG --> PDF
    RAG --> Chunks
    RAG --> FAISS
    SVC --> Artifacts
```

### Flux de données bout-en-bout

```mermaid
sequenceDiagram
    actor User as Chercheur
    participant FE as Next.js
    participant API as FastAPI
    participant Ing as Ingestion
    participant VS as FAISS
    participant LLM as LLM

    User->>FE: Upload PDF
    FE->>API: POST /upload
    API->>Ing: extract + chunk + embed
    Ing->>VS: save_faiss_index
    API-->>FE: paper_id, pages, chunks

    User->>FE: Question
    FE->>API: POST /chat (SSE)
    API->>VS: search_index (top-k)
    VS-->>API: chunks + scores
    API->>LLM: stream_text(context, question)
    LLM-->>FE: tokens + citations finales

    User->>FE: Summary / Keywords / Ideas / Quiz
    FE->>API: GET /summary|keywords|…
    API->>LLM: generate_json (texte plein)
    API-->>FE: artefact structuré (cache disque)
```

### Couches backend

| Couche | Emplacement | Rôle |
|--------|-------------|------|
| Entrée HTTP | `app/main.py`, `app/api/` | FastAPI, CORS, routes `/api` |
| Services | `app/services/` | Ingestion, chat, résumé, quiz, etc. |
| LLM | `app/services/llm/` | Dispatch Claude / Gemini + embeddings |
| RAG | `app/rag/` | Parsing vision, chunking, FAISS |
| Prompts | `app/prompts/` | Templates ancrés |
| Core | `app/core/` | Settings, logging, erreurs |
| Éval | `evaluate.py` | Métriques offline |

---

## 5. Pipeline d’ingestion multimodale

Chaque PDF suit un pipeline déterministe, page par page.

```mermaid
flowchart LR
    A[PDF] --> B[PyMuPDF<br/>texte natif]
    B --> C{Page complexe ?}
    C -->|Non| D[Texte natif]
    C -->|Oui| E[Screenshot PNG]
    E --> F[Gemini Vision]
    F --> G[LaTeX · Tables · Charts]
    D --> H[Fusion page]
    G --> H
    H --> I[Chunking récursif]
    I --> J[Embeddings Gemini]
    J --> K[Shards FAISS]
```

### Heuristique de complexité

Une page est jugée complexe si **au moins une** condition est vraie :

| Critère | Seuil par défaut | Intuition |
|---------|------------------|-----------|
| Texte sparse | `< 200` caractères | page scannée / figure dominante |
| Images embarquées | `> 0` | figures bitmap |
| Dessins vectoriels | `≥ 40` | plots / schémas vectoriels |

### Contrôle du coût vision

- Au plus **12** pages vision par document (`VISION_MAX_PAGES`)
- Concurrence bornée par sémaphore (**3** appels simultanés)
- Rendu à **150 DPI**
- En cas d’échec vision : le texte natif est conservé (la vision est un **enrichissement**, pas un point de panne)

### Chunking (Python pur)

- Séparateurs du plus grossier au plus fin : `\n\n` → `\n` → `. ` → ` ` → `""`
- Taille **1200** caractères, chevauchement **200**
- Métadonnées de page propagées ; IDs `chunk-00000`, …
- Remplace explicitement les splitters LangChain

---

## 6. Boucle RAG (Python pur)

Principe directeur : **chaque étape est une fonction async lisible**, sans chaîne opaque.

```text
question
  → embed_query (Gemini, task RETRIEVAL_QUERY)
  → search_index (top-k = 5, cosine via IP normalisé)
  → formatage du contexte "[chunk_id | page N]"
  → CHAT_PROMPT (réponses ancrées uniquement sur le contexte)
  → stream_text → événements SSE (token, puis final + citations)
  → persistance chat_history.jsonl
```

Les fonctionnalités structurées (résumé, mots-clés, idées, quiz) utilisent le **texte plein** agrégé (`chunks.jsonl`, tronqué à ~30 000 caractères) et `generate_json`, avec **cache d’artefacts** sur disque pour éviter de régénérer à chaque visite.

---

## 7. Stockage vectoriel FAISS shardé

```mermaid
flowchart TB
    subgraph Disk["data/papers/uuid/faiss/"]
        M[manifest.json]
        S0[shard-00000.faiss + .json]
        S1[shard-00001.faiss + .json]
        SN[shard-N…]
    end

    subgraph Memory["Processus backend"]
        LRU[OrderedDict LRU<br/>max 8 shards]
    end

    Query[Requête] --> Emb[Embedding query]
    Emb --> Scan[Scan de tous les shards]
    Scan --> LRU
    LRU --> Merge[Fusion scores → top-k]
```

| Propriété | Choix | Justification |
|-----------|-------|---------------|
| Index | `IndexFlatIP` | recherche exacte, corpus par article (centaines de chunks) |
| Similarité | Cosinus via L2-normalize + produit scalaire | baseline transparente |
| Shard size | 256 vecteurs | écriture/lecture par blocs |
| Cache | LRU global (8 shards) | mémoire bornée multi-papiers |
| Embeddings | `gemini-embedding-001`, batch 64 | tâches `RETRIEVAL_DOCUMENT` / `RETRIEVAL_QUERY` |

---

## 8. Fonctionnalités applicatives

| Fonctionnalité | Endpoint | Comportement |
|----------------|----------|--------------|
| **Upload PDF** | `POST /upload` | Validation, ingestion multimodale, indexation, retour `paper_id` |
| **Chat RAG** | `POST /chat` | Streaming SSE + citations (`chunk_id`, page, score) |
| **Historique** | `GET /chat/history` | Messages persistés en JSONL |
| **Résumé structuré** | `GET /summary` | Abstract, contributions, méthodo, expériences, résultats, limites, travaux futurs |
| **Mots-clés & entités** | `GET /keywords` | Auteurs, institutions, datasets, modèles, métriques, keywords |
| **Idées de recherche** | `GET /research-ideas` | 5 pistes futures |
| **Quiz MCQ** | `GET /quiz` | 10 questions avec options, réponse et explications |
| **Santé** | `GET /health` | Contrôle de disponibilité |

---

## 9. Frontend et expérience utilisateur

Interface **Next.js 15** (App Router) + **React 18** + **TanStack Query** + **Tailwind CSS**, mode clair/sombre.

```mermaid
flowchart LR
    Home["/ Upload PDF"] --> Store["localStorage<br/>activePaperId"]
    Store --> Sum["/summary"]
    Store --> Chat["/chat"]
    Store --> KW["/keywords"]
    Store --> Ideas["/research-ideas"]
    Store --> Quiz["/quiz"]
```

### Parcours utilisateur

1. Déposer un PDF sur la page d’accueil → réception du `paper_id`.
2. Naviguer via la sidebar (Summary, Chat, Keywords, Research Ideas, Quiz).
3. Les pages d’analyse se chargent automatiquement dès qu’un `paper_id` est actif.
4. Le chat streame les tokens en direct ; l’historique est invalidé après chaque réponse complète.

### Découpage client

| Couche | Fichiers clés |
|--------|----------------|
| Pages | `app/page.tsx`, `app/chat/`, `app/summary/`, … |
| Composants | `sidebar`, `chat-panel`, `markdown-view`, `theme-toggle` |
| Hooks | `use-paper-id`, `use-paper-queries` |
| Services | Axios (`paper-api`) + `fetch` SSE (`chat-stream`) |

---

## 10. Couche LLM et fournisseurs

```mermaid
flowchart TB
    App[Services] --> Disp[llm/client.py]
    Disp -->|LLM_PROVIDER=claude| Claude[claude_client]
    Disp -->|LLM_PROVIDER=gemini| GeminiChat[gemini_client chat/vision/JSON]
    Disp -->|toujours| Emb[gemini_client embeddings]
```

| Capacité | Température défaut | Notes |
|----------|-------------------|-------|
| `stream_text` | 0.2 | Chat temps réel |
| `generate_text` | 0.2 | Réponses d’évaluation |
| `generate_json` | 0.1 | Artefacts structurés |
| `generate_from_image` | 0.1 | Parsing de pages |
| `embed_texts` / `embed_query` | — | Toujours Gemini |

Ce découplage permet de **changer le modèle de génération** (qualité rédactionnelle) sans invalider l’espace d’embeddings (stabilité du retrieval).

---

## 11. Évaluation de la qualité RAG

Script CLI : `backend/evaluate.py` — juges LLM natifs, **sans** bibliothèque RAGAS/DeepEval.

### Métriques

| Métrique | Idée | Calcul |
|----------|------|--------|
| **Faithfulness** | L’answer n’invente pas hors contexte | Décomposition en claims atomiques → vérification claim / contexte → `supported / total` |
| **Context precision** | Les chunks pertinents sont bien classés | Jugement de pertinence par chunk → précision pondérée par le rang (style RAGAS@k) |

### Utilisation

```powershell
cd backend
.venv\Scripts\activate
python evaluate.py --list-papers
python evaluate.py --paper-id <uuid>
python evaluate.py --paper-id <uuid> --questions my_questions.json
```

Le rapport est écrit dans :

```text
data/papers/<uuid>/evaluation_report.json
```

---

## 12. Structure du projet

```text
ai_research_paper_assistant/
├── README.md
├── backend/
│   ├── main.py                      # Point d’entrée uvicorn
│   ├── evaluate.py                  # Évaluation faithfulness + context precision
│   ├── requirements.txt
│   ├── .env.example
│   └── app/
│       ├── main.py                  # FastAPI, CORS, lifespan
│       ├── api/
│       │   ├── router.py
│       │   └── routes/              # upload, chat, summary, keywords, …
│       ├── core/                    # settings, errors, logging
│       ├── models/schemas.py
│       ├── prompts/templates.py
│       ├── rag/
│       │   ├── pdf_loader.py        # Vision + heuristiques
│       │   ├── chunker.py
│       │   ├── documents.py
│       │   └── vectorstore.py       # FAISS shardé + LRU
│       ├── services/
│       │   ├── paper_ingestion_service.py
│       │   ├── chat_service.py
│       │   ├── summary_service.py
│       │   ├── keywords_service.py
│       │   ├── research_ideas_service.py
│       │   ├── quiz_service.py
│       │   └── llm/                 # client, claude, gemini
│       └── utils/                   # storage, context, artifacts
└── frontend/
    ├── app/                         # Routes App Router
    ├── components/                  # UI
    ├── hooks/
    ├── lib/
    ├── services/
    └── package.json
```

---

## 13. Stack technologique

| Domaine | Technologie |
|---------|-------------|
| Backend | Python 3.11+, FastAPI, Uvicorn, Pydantic Settings |
| RAG / IR | PyMuPDF, FAISS (`faiss-cpu`), NumPy |
| LLM | `google-genai`, `anthropic` |
| Streaming | SSE (`sse-starlette`) |
| Frontend | Next.js 15, React 18, TypeScript, Tailwind |
| Data fetching | TanStack React Query, Axios, Fetch SSE |
| Rendu | `react-markdown` |
| Déploiement local | Processus natifs (sans Docker) |

---

## 14. Installation et lancement

### Prérequis

- Python **3.11** ou **3.12**
- Node.js **20+**
- Clé API **Google Gemini** (embeddings obligatoires)
- Clé API **Anthropic** si `LLM_PROVIDER=claude` (défaut)

### Backend

```powershell
cd backend
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Renseigner `GEMINI_API_KEY` (et `ANTHROPIC_API_KEY` si besoin) dans `backend/.env`.

### Frontend

```powershell
cd frontend
npm install
```

### Lancement (deux terminaux)

**Terminal 1 — backend**

```powershell
cd backend
.venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

**Terminal 2 — frontend**

```powershell
cd frontend
npm run dev
```

| Service | URL |
|---------|-----|
| Interface | http://localhost:3000 |
| API | http://localhost:8000 |
| Docs OpenAPI | http://localhost:8000/docs |

---

## 15. Variables d’environnement

### Backend (`backend/.env`)

| Variable | Description | Défaut |
|----------|-------------|--------|
| `LLM_PROVIDER` | `claude` ou `gemini` | `claude` |
| `ANTHROPIC_API_KEY` | Clé Claude | — |
| `ANTHROPIC_MODEL` | Modèle Claude | `claude-opus-4-8` |
| `ANTHROPIC_MAX_TOKENS` | Max tokens sortie | `8192` |
| `GEMINI_API_KEY` | Clé Gemini (toujours requise) | required |
| `GEMINI_MODEL` | Modèle chat Gemini | `gemini-2.5-flash` |
| `GEMINI_VISION_MODEL` | Modèle vision | `gemini-2.5-flash` |
| `GEMINI_EMBEDDING_MODEL` | Modèle embeddings | `models/gemini-embedding-001` |
| `MAX_PDF_SIZE_MB` | Taille max upload | `25` |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | Chunking | `1200` / `200` |
| `RETRIEVAL_K` | Chunks récupérés | `5` |
| `VISION_PARSING_ENABLED` | Activer la vision | `true` |
| `VISION_MAX_PAGES` | Max pages vision | `12` |
| `VISION_CONCURRENCY` | Concurrence vision | `3` |
| `VISION_RENDER_DPI` | DPI capture | `150` |
| `VISION_MIN_TEXT_CHARS` | Seuil texte sparse | `200` |
| `VISION_DRAWINGS_THRESHOLD` | Seuil dessins | `40` |
| `FAISS_SHARD_SIZE` | Vecteurs / shard | `256` |
| `FAISS_CACHE_SHARDS` | Shards en mémoire (LRU) | `8` |
| `EMBEDDING_BATCH_SIZE` | Batch embeddings | `64` |
| `LOG_LEVEL` | Niveau de logs | `INFO` |

### Frontend

| Variable | Description | Défaut |
|----------|-------------|--------|
| `NEXT_PUBLIC_API_BASE_URL` | Base URL API | `http://localhost:8000/api` |

---

## 16. Documentation API

Base : `http://localhost:8000/api`

### `POST /upload`

`multipart/form-data`, champ `file`.

```json
{
  "paper_id": "uuid",
  "filename": "paper.pdf",
  "pages": 12,
  "chunks": 48,
  "created_at": "2026-07-08T12:00:00"
}
```

### `POST /chat`

```json
{
  "paper_id": "uuid",
  "message": "What is the main contribution?"
}
```

Flux SSE :

- `event: token` — fragment de réponse
- `event: final` — JSON `{ "answer", "citations" }`
- `event: error` — erreur métier

### Autres

| Méthode | Chemin | Retour |
|---------|--------|--------|
| `GET` | `/summary?paper_id=` | Sections + markdown |
| `GET` | `/keywords?paper_id=` | Entités & keywords |
| `GET` | `/research-ideas?paper_id=` | Liste d’idées |
| `GET` | `/quiz?paper_id=` | QCM + explications |
| `GET` | `/chat/history?paper_id=` | Historique |
| `GET` | `/health` | `{ "status": "ok" }` |

---

## 17. Persistance disque (par article)

```text
data/papers/<paper_id>/
├── source.pdf
├── doc.json
├── chunks.jsonl
├── faiss/
│   ├── manifest.json
│   ├── shard-00000.faiss
│   └── shard-00000.json
├── chat_history.jsonl
├── summary.json
├── keywords.json
├── research_ideas.json
├── quiz.json
└── evaluation_report.json
```

Chaque article est un **espace isolé** : source, index, artefacts et historique ne se mélangent pas entre papiers.

---

## 18. Perspectives

- Authentification multi-utilisateurs et bibliothèques d’articles
- Surlignage des citations dans un visualiseur PDF
- Retrieval hybride (BM25 + vecteurs)
- File d’ingestion asynchrone pour les gros PDF
- Export résumé / quiz en PDF ou Markdown
- Tableau de bord des scores d’évaluation dans l’UI

---

## 19. Licence

MIT

---

<p align="center">
  <sub>
    Projet conçu comme démonstration d’un système RAG multimodal transparent, évaluable et utilisable en contexte de recherche scientifique.
  </sub>
</p>
