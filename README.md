<div align="center">

# 🌙 Moonpie

### A physics chatbot with the brain of Sheldon and the warmth of Meemaw

Moonpie answers questions about the real physics behind _The Big Bang Theory_ —<br/>
grounded in the actual papers, lectures, and textbooks referenced on the show.

<br/>

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![pgvector](https://img.shields.io/badge/pgvector-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![BGE--M3](https://img.shields.io/badge/BGE--M3-multilingual-FF6F00?style=for-the-badge)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

</div>

<br/>

---

## 🎬 What is this?

_The Big Bang Theory_ is a sitcom, but the physics on Sheldon's whiteboard is real. Every "string theory" joke, every offhand mention of Feynman diagrams, dark matter, the arrow of time, or Schrödinger's cat traces back to actual peer-reviewed work.

**Moonpie is a RAG chatbot that ingests those actual papers.** Ask it what Sheldon was talking about in S3E10 and get a real physics answer — with citations to the paper, lecture, or textbook the show was referencing.

The persona is inspired by Sheldon's grandmother nickname: rigorous like Sheldon, warm like Meemaw. You get the physics without the condescension.

<br/>

## ✨ Features

|     | Feature                            | Description                                                                       |
| :-: | :--------------------------------- | :-------------------------------------------------------------------------------- |
| 🧠  | **Physics-domain RAG**             | Retrieves from a curated corpus of real papers referenced on the show             |
| ☁️  | **Google Drive ingest**            | Add a PDF to a Drive folder, re-run ingest, it appears in Moonpie                 |
| 🔍  | **Metadata-filtered search**       | Filter by topic (string theory, QM, cosmology), episode, source type              |
| 🌙  | **Meemaw voice**                   | Answers are warm and encouraging, but the physics stays rigorous                  |
| 📎  | **Citations on every answer**      | Every claim links back to the actual source                                       |
| 🔌  | **MCP server**                     | Expose Moonpie's retrieval tools to Claude Desktop, Cursor, and other MCP clients |
| ⚡  | **Token-by-token streaming**       | Responses stream live via Server-Sent Events (SSE)                                |
| 🧵  | **Persistent conversation memory** | LangGraph + PostgresSaver checkpoints state across sessions                       |
| 🐳  | **Dockerized**                     | The whole stack runs with one command                                             |

<br/>

## 🎯 Scope

**MVP (Phase 1):** ~40 curated sources spanning the physics-heavy episodes of Seasons 1–4. Focus on the recurring themes: string theory, quantum mechanics, cosmology, Feynman's work, and the specific papers name-dropped in the show.

<details>
<summary><b>Phase roadmap</b></summary>

<br/>

- **Phase 1 (current):** Seasons 1-4, core physics corpus (~40 sources)
- **Phase 2:** Seasons 5-8, expand to biology (Amy), astrophysics (Raj), engineering (Howard)
- **Phase 3:** Full 12-season coverage + episode-referenced sources catalogued by scene
- **Phase 4:** MCP server public, deploy to a real host so Claude Desktop users can add Moonpie without cloning the repo

</details>

<br/>

## 🛠️ Tech Stack

<table>
<tr>
<td><b>Backend</b></td>
<td>FastAPI + LangGraph</td>
<td><b>Vector DB</b></td>
<td>PostgreSQL + pgvector</td>
</tr>
<tr>
<td><b>Frontend</b></td>
<td>React + Vite</td>
<td><b>Embeddings</b></td>
<td>BGE-M3 (BAAI, multilingual)</td>
</tr>
<tr>
<td><b>LLM</b></td>
<td>Groq / OpenAI / Ollama / Claude</td>
<td><b>Corpus source</b></td>
<td>Google Drive folder</td>
</tr>
<tr>
<td><b>Checkpointer</b></td>
<td>LangGraph PostgresSaver</td>
<td><b>Testing</b></td>
<td>pytest + httpx</td>
</tr>
<tr>
<td><b>MCP</b></td>
<td>FastMCP (stdio + HTTP)</td>
<td><b>Deployment</b></td>
<td>Docker + Docker Compose</td>
</tr>
</table>

<br/>

## 📋 Prerequisites

- **Docker Desktop** — for the easiest setup
- **A Groq API key** (free) — sign up at [console.groq.com](https://console.groq.com)
  - Alternatively: OpenAI, Anthropic, or Ollama running locally
- **Google Cloud service account JSON** — for Drive ingest (setup below)
- **~2 GB disk** for the BGE-M3 model (downloaded on first ingest run)

<br/>

## 🚀 Quick Start (Docker)

> Two containers, one command. Postgres comes pre-loaded with pgvector.

**1. Clone the repository**

```bash
git clone <your-repo-url>
cd moonpie
```

**2. Create your environment file**

```bash
cp .env.example .env
```

Open `.env` and add your Groq API key + Drive folder ID:

```bash
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
GROQ_API_KEY=gsk-your-key-here
GROQ_BASE_URL=https://api.groq.com/openai/v1
EMBED_MODEL=BAAI/bge-m3
GDRIVE_FOLDER_ID=your-drive-folder-id
GDRIVE_CREDENTIALS_PATH=secrets/gcp-service-account.json
```

**3. Drop your Google Cloud service account JSON at `secrets/gcp-service-account.json`**

(See the Drive setup section below if you don't have one yet.)

**4. Start the app**

```bash
docker compose up --build
```

**5. Run the ingest pipeline** (first time, and any time you add sources to Drive)

```bash
docker compose exec app uv run python -m ingest.run_ingest
```

**6. Open your browser**

Head to **http://localhost:8000** and ask Moonpie something:

- _"What was Sheldon working on in the pilot episode?"_
- _"Explain string theory the way Leonard would."_
- _"Is the arrow-of-time joke actually correct?"_

<br/>

## 📥 The Ingest Pipeline

> Runs offline. Not part of the running app. Backed by a Google Drive folder as the corpus source of truth.

**How it works:**

1. Point `GDRIVE_FOLDER_ID` at a folder in your Drive (shared with the service account)
2. Drop PDFs into that folder as you find episode-referenced papers
3. Re-run `ingest/run_ingest.py`
4. Only _new or changed_ files are ingested — already-processed files are skipped

**Setting up Google Drive access (one-time)**

1. Go to [Google Cloud Console](https://console.cloud.google.com/), create a project called `moonpie-ingest`
2. Enable the **Google Drive API**
3. Create a **service account**, download the JSON credentials
4. In your Google Drive, create a folder called `moonpie-sources`
5. Share that folder with the service account's email (looks like `moonpie-ingest@moonpie-ingest.iam.gserviceaccount.com`), give it Viewer access
6. Copy the folder ID from its URL, put it in `.env` as `GDRIVE_FOLDER_ID`
7. Save the JSON credentials to `secrets/gcp-service-account.json` (gitignored)

**Source metadata**

Metadata lives in `ingest/sources.yaml` — one entry per PDF, keyed by Drive file ID:

```yaml
- drive_file_id: "1a2b3c4d5e6f7g8h"
  title: "The Elegant Universe"
  authors: "Brian Greene"
  year: 1999
  topic: string_theory
  subtopic: extra_dimensions
  source_type: popular_science
  referenced_in:
    - season: 1
      episode: 1
      scene: "Sheldon explains string theory to Penny"
```

Re-running is idempotent — files with an existing `drive_file_id` are skipped unless `--force` is passed.

<br/>

## 🔌 MCP Server

Moonpie exposes its retrieval layer as an MCP server so you can query the corpus from Claude Desktop, Cursor, or any MCP-compatible client — without opening the Moonpie UI.

**Add to Claude Desktop** (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "moonpie": {
      "command": "uv",
      "args": ["run", "python", "-m", "mcp_server.server"],
      "cwd": "/absolute/path/to/moonpie"
    }
  }
}
```

Restart Claude Desktop, and Moonpie's tools appear in any conversation.

**Exposed tools:**

- `search_physics(query, topic?, top_k?)` — semantic search over the corpus
- `search_by_episode(season, episode)` — get all sources referenced in a specific episode
- `search_by_topic(topic)` — sources on string theory / QM / cosmology / etc.
- `get_source(source_id)` — full metadata + summary of a specific source

<br/>

## 🔄 Switching LLM Providers

> Edit `.env` and restart. No code changes needed.

<details>
<summary><b>Groq</b> — free and fast</summary>

<br/>

```bash
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
GROQ_API_KEY=gsk-your-key-here
GROQ_BASE_URL=https://api.groq.com/openai/v1
```

</details>

<details>
<summary><b>Claude</b> — best for nuanced physics explanation</summary>

<br/>

```bash
LLM_PROVIDER=anthropic
LLM_MODEL=claude-sonnet-4-6
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

</details>

<details>
<summary><b>OpenAI</b></summary>

<br/>

```bash
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=sk-your-key-here
```

</details>

<details>
<summary><b>Ollama</b> — fully local, no API key</summary>

<br/>

```bash
ollama pull llama3.2
ollama serve
```

```bash
LLM_PROVIDER=ollama
LLM_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434/v1
```

</details>

<br/>

## 🧪 Running Tests

```bash
uv sync --dev
uv run pytest tests/ -v
```

The suite covers four layers:

- **Unit tests** (`test_guardrails.py`) — input validation and off-topic detection
- **Integration tests** (`test_api.py`) — API endpoints, SSE format, error handling
- **Graph logic** (`test_graph.py`) — retrieve to call_model to summarize wiring
- **Retrieval** (`test_retrieve.py`) — pgvector queries, metadata filters, top-k ordering

<br/>

## ⚙️ Configuration

All settings live in `.env`.

| Variable                  | Default                                   | Description                                          |
| :------------------------ | :---------------------------------------- | :--------------------------------------------------- |
| `DATABASE_URL`            | `postgresql://...@localhost:5433/moonpie` | Postgres connection (checkpoints + pgvector)         |
| `LLM_PROVIDER`            | `groq`                                    | `groq`, `openai`, `anthropic`, or `ollama`           |
| `LLM_MODEL`               | `llama-3.3-70b-versatile`                 | Model name for the chosen provider                   |
| `EMBED_MODEL`             | `BAAI/bge-m3`                             | Embedding model (loaded via sentence-transformers)   |
| `TOP_K`                   | `6`                                       | Number of chunks retrieved per query                 |
| `SIMILARITY_THRESHOLD`    | `0.5`                                     | Minimum cosine similarity for a chunk to be included |
| `GDRIVE_FOLDER_ID`        | —                                         | Google Drive folder holding source PDFs              |
| `GDRIVE_CREDENTIALS_PATH` | `secrets/gcp-service-account.json`        | Path to service account JSON                         |
| `SUMMARY_THRESHOLD`       | `10`                                      | Summarize after this many messages                   |
| `MAX_RECENT_TOKENS`       | `6000`                                    | Token budget for recent messages                     |
| `KEEP_RECENT_COUNT`       | `4`                                       | Messages kept verbatim after summarizing             |
| `RATE_LIMIT_RPM`          | `15`                                      | Requests per minute per IP on the chat endpoint      |
| `MAX_MESSAGE_LENGTH`      | `4000`                                    | Maximum characters per message                       |

<br/>

## 🔌 API Endpoints

| Method | Path                       | Description                                                |
| :----- | :------------------------- | :--------------------------------------------------------- |
| `POST` | `/api/chat`                | Stream LLM response token-by-token via SSE, with citations |
| `POST` | `/api/thread`              | Create a new conversation thread                           |
| `GET`  | `/api/history/{thread_id}` | Get conversation history for a thread                      |
| `GET`  | `/api/sources`             | List ingested sources with metadata                        |
| `GET`  | `/api/health`              | Health check                                               |

<br/>

## 📁 Project Structure

```
moonpie/
    app/
        main.py                 # FastAPI entrypoint + SSE streaming
        config.py               # Settings (adds EMBED_MODEL, TOP_K, Drive, etc.)
        database.py             # Postgres pool + checkpointer
        llm.py                  # LLM factory (provider switching)
        schemas.py              # Request/response models
        middleware.py           # Rate limiting
        guardrails.py           # Input validation + off-topic detection
        constant.py             # Prompt templates
        rag/
            embeddings.py       # BGE-M3 wrapper
            vector_store.py     # pgvector queries + metadata filters
            prompts.py          # Moonpie persona system prompt
        graph/
            state.py            # State (adds retrieved_chunks)
            builder.py          # retrieve -> call_model -> summarize
            nodes/
                retrieve.py     # Embed query, search pgvector
                call_model.py   # Inject chunks, call LLM
                summarize.py    # Compress older messages
    ingest/
        run_ingest.py           # Main script: Drive -> chunks -> embeddings -> pgvector
        drive_source.py         # Google Drive auth + list + download
        parsers.py              # PDF / HTML / text loaders
        chunker.py              # Chunking with sentence-boundary awareness
        sources.yaml            # Declarative source catalogue
    mcp_server/
        server.py               # FastMCP server exposing Moonpie tools
        tools.py                # search_physics, search_by_episode, etc.
    migrations/
        001_enable_pgvector.sql
        002_create_rag_tables.sql
    secrets/                    # gitignored
        gcp-service-account.json
    frontend/
        src/
            App.jsx             # React chat UI with streaming
            components/
                Chat.jsx
                Citations.jsx   # Source list under each answer
            main.jsx
    tests/
        test_api.py
        test_graph.py
        test_guardrails.py
        test_retrieve.py
    Dockerfile
    docker-compose.yml          # Postgres (pgvector variant) + app
    pyproject.toml
    .env.example
```

<br/>

## 🧩 How It Works

### The persona

Moonpie's system prompt gives it Sheldon's rigor and Meemaw's warmth. Answers stay technically correct — but they land like your smart, patient friend is explaining, not like a lecture. The chatbot will happily correct you (Sheldon would), but always kindly (Meemaw would).

### Retrieval

Each user query is embedded with BGE-M3, then compared against every chunk in `pgvector` using cosine similarity. Metadata filters (topic, subtopic, episode) can narrow the search — a question about string theory won't pull chunks about quantum entanglement unless they're genuinely related.

The top-K chunks are injected into the prompt with source labels, and Moonpie is instructed to cite each claim by chunk ID. The frontend maps those IDs back to full source metadata for the Citations panel.

### The Drive-first corpus

Source PDFs live in Google Drive rather than the repo, because the corpus grows organically — you spot a paper in an episode, drop it in the folder, re-run ingest. This keeps the codebase clean, the corpus flexible, and the whole ingest step feels like curating a Spotify playlist rather than fighting with Git LFS.

### Memory

Same as the underlying architecture from LunaChat — every conversation has a `thread_id`. LangGraph's `PostgresSaver` checkpoints the full conversation state after each turn. Long conversations are compressed via a `summarize` node when they exceed `SUMMARY_THRESHOLD`, so context stays lean without losing continuity.

<br/>

## 🩹 Troubleshooting

<details>
<summary><b>pgvector extension not found</b></summary>

<br/>

You're probably using a stock `postgres:16` image. Switch to `pgvector/pgvector:pg16` in `docker-compose.yml` and rebuild:

```bash
docker compose down -v
docker compose up --build
```

</details>

<details>
<summary><b>Google Drive: 404 or permission denied</b></summary>

<br/>

The service account can't see the folder unless it's been shared with the service account's email address explicitly. Open the folder in Drive, click Share, paste the service account email, give it Viewer access.

</details>

<details>
<summary><b>BGE-M3 download is slow on first run</b></summary>

<br/>

The model is ~2 GB and downloads from Hugging Face on first ingest. Subsequent runs use the cache. Pre-warm inside the container:

```bash
docker compose exec app python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-m3')"
```

</details>

<details>
<summary><b>Retrieval returns no chunks</b></summary>

<br/>

Check three things: (1) ingest actually ran (`SELECT count(*) FROM chunks;` in DBeaver), (2) `SIMILARITY_THRESHOLD` isn't too aggressive (try lowering to `0.3` while debugging), (3) metadata filters aren't excluding everything.

</details>

<br/>

## 📚 A note on sources

Moonpie is a fan project, built for fun and portfolio purposes. Every ingested source is either open-access, in the public domain, or a legitimately purchased copy used for personal reference (with metadata only exposed to the chatbot, not full text redistribution).

_The Big Bang Theory_ is © Warner Bros. Television and Chuck Lorre Productions. This project is not affiliated with, endorsed by, or in any way officially connected to the show or its creators.

<br/>

<div align="center">

Built with 🌙 — brainy like Sheldon, warm like Meemaw

</div>
