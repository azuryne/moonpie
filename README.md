<div align="center">

# 🌙 LunaChat

### A streaming LLM chat application with persistent conversation memory

Luna remembers your conversation across sessions, streams responses token-by-token,<br/>and switches between OpenAI, Groq, and Ollama with a single config change.

<br/>

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

</div>

<br/>

---

## ✨ Features

| | Feature | Description |
|:--:|:--|:--|
| ⚡ | **Token-by-token streaming** | Responses stream live via Server-Sent Events (SSE) |
| 🧠 | **Persistent memory** | LangGraph + PostgresSaver checkpoints state across sessions |
| 📝 | **Automatic summarization** | Long conversations compress so the LLM never exceeds its context window |
| 🔄 | **Multi-provider LLM** | Switch between OpenAI, Groq, and Ollama via one env variable |
| 🛡️ | **Guardrails** | Input validation, length limits, and prompt injection blocking |
| 🚦 | **Rate limiting** | Sliding window limiter protects the chat endpoint |
| 🐳 | **Dockerized** | The whole stack runs with one command |

<br/>

## 🛠️ Tech Stack

<table>
<tr>
<td><b>Backend</b></td>
<td>FastAPI + LangGraph</td>
<td><b>Database</b></td>
<td>PostgreSQL (checkpointer)</td>
</tr>
<tr>
<td><b>Frontend</b></td>
<td>React + Vite</td>
<td><b>LLM</b></td>
<td>Groq / OpenAI / Ollama</td>
</tr>
<tr>
<td><b>Testing</b></td>
<td>pytest + httpx</td>
<td><b>Deployment</b></td>
<td>Docker + Docker Compose</td>
</tr>
</table>

<br/>

## 📋 Prerequisites

- **Docker Desktop** — for the easiest setup
- **A Groq API key** (free) — sign up at [console.groq.com](https://console.groq.com)
  - Alternatively: an OpenAI API key, or Ollama running locally

<br/>

## 🚀 Quick Start (Docker)

> The simplest way to run everything. Two containers, one command.

**1. Clone the repository**

```bash
git clone <your-repo-url>
cd stream_chat
```

**2. Create your environment file**

```bash
cp .env.example .env
```

Open `.env` and add your Groq API key:

```bash
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
GROQ_API_KEY=gsk-your-key-here
GROQ_BASE_URL=https://api.groq.com/openai/v1
```

**3. Start the app**

```bash
docker compose up --build
```

**4. Open your browser**

👉 **http://localhost:8000**

That's it — start chatting with Luna.

To stop:

```bash
docker compose down
```

<br/>

## 💻 Local Development

> Run backend and frontend separately for hot reload.

<details>
<summary><b>Click to expand local setup steps</b></summary>

<br/>

**1. Start PostgreSQL**

```bash
docker run -d --name pg -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=llm_chat -p 5433:5432 postgres:16-alpine
```

**2. Configure environment**

```bash
cp .env.example .env
```

Set your database URL and API key in `.env`:

```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5433/llm_chat
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
GROQ_API_KEY=gsk-your-key-here
GROQ_BASE_URL=https://api.groq.com/openai/v1
```

**3. Run the backend**

```bash
uv sync
uv run uvicorn app.main:app --reload
```

API runs on **http://localhost:8000** · Docs at **http://localhost:8000/docs**

**4. Run the frontend** (separate terminal)

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on **http://localhost:3000** and proxies API requests to the backend.

</details>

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

First pull a model and start Ollama:

```bash
ollama pull llama3.2
ollama serve
```

Then set:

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

Run a single test file:

```bash
uv run pytest tests/test_guardrails.py -v
```

The suite covers three layers:

- **Unit tests** (`test_guardrails.py`) — input validation logic
- **Integration tests** (`test_api.py`) — API endpoints, SSE format, error handling
- **Graph logic tests** (`test_graph.py`) — summarization threshold and message trimming

<br/>

## ⚙️ Configuration

All settings live in `.env`.

| Variable | Default | Description |
|:--|:--|:--|
| `DATABASE_URL` | `postgresql://...@localhost:5433/llm_chat` | Postgres connection string |
| `LLM_PROVIDER` | `groq` | `groq`, `openai`, or `ollama` |
| `LLM_MODEL` | `llama-3.3-70b-versatile` | Model name for the chosen provider |
| `GROQ_API_KEY` | — | Groq API key |
| `GROQ_BASE_URL` | `https://api.groq.com/openai/v1` | Groq endpoint |
| `OPENAI_API_KEY` | — | OpenAI API key (if using OpenAI) |
| `OLLAMA_BASE_URL` | `http://localhost:11434/v1` | Ollama endpoint (if using Ollama) |
| `SUMMARY_THRESHOLD` | `10` | Summarize after this many messages |
| `MAX_RECENT_TOKENS` | `6000` | Token budget for recent messages |
| `KEEP_RECENT_COUNT` | `4` | Messages kept verbatim after summarizing |
| `RATE_LIMIT_RPM` | `15` | Requests per minute per IP on the chat endpoint |
| `MAX_MESSAGE_LENGTH` | `4000` | Maximum characters per message |

<br/>

## 🔌 API Endpoints

| Method | Path | Description |
|:--|:--|:--|
| `POST` | `/api/chat` | Stream LLM response token-by-token via SSE |
| `POST` | `/api/thread` | Create a new conversation thread |
| `GET` | `/api/history/{thread_id}` | Get conversation history for a thread |
| `GET` | `/api/health` | Health check |

<br/>

## 📁 Project Structure

```
stream_chat/
├── app/
│   ├── main.py              # FastAPI entrypoint + SSE streaming
│   ├── config.py            # Settings from environment
│   ├── database.py          # Postgres pool + checkpointer
│   ├── llm.py               # LLM factory (provider switching)
│   ├── schemas.py           # Request/response models
│   ├── middleware.py        # Rate limiting
│   ├── guardrails.py        # Input validation
│   ├── constant.py          # System + summarization prompts
│   └── graph/
│       ├── state.py         # Graph state definition
│       ├── builder.py       # Graph assembly
│       └── nodes/
│           ├── call_model.py    # Context assembly + LLM call
│           └── summarize.py     # Conversation compression
├── frontend/
│   └── src/
│       ├── App.jsx          # React chat UI with streaming
│       └── main.jsx         # Entry point
├── tests/
│   ├── test_api.py
│   ├── test_graph.py
│   └── test_guardrails.py
├── Dockerfile               # Multi-stage build (frontend + backend)
├── docker-compose.yml       # Postgres + app
├── pyproject.toml           # Python dependencies (uv)
└── .env.example
```

<br/>

## 🧩 How It Works

### Streaming

When you send a message, the backend runs it through the LangGraph agent using `astream_events`, which emits an event for every token the LLM generates. Each token is wrapped as a Server-Sent Event and streamed to the browser, where React appends it to the message in real time.

### Memory

Every conversation has a `thread_id`. LangGraph's `PostgresSaver` checkpoints the full conversation state to Postgres after each turn, so conversations persist across page refreshes and server restarts.

When a conversation exceeds `SUMMARY_THRESHOLD` messages, a summarization step compresses the older messages into a running summary and removes them from the active state. The summary is injected into the LLM's context on each turn — so Luna remembers earlier details without the token cost of the full history.

<br/>

## 🩹 Troubleshooting

<details>
<summary><b>Port 5432 already in use</b></summary>

<br/>

You likely have a local Postgres running. The Docker setup uses port `5433` to avoid this — make sure your `DATABASE_URL` matches.

</details>

<details>
<summary><b>Connection failed in the UI</b></summary>

<br/>

Check that your API key is set correctly in `.env` and that you restarted the app after changing it (settings are cached at startup).

</details>

<details>
<summary><b>Database authentication failed</b></summary>

<br/>

Remove the old container and volume, then recreate:

```bash
docker rm -f pg
docker volume prune -f
```

</details>

<details>
<summary><b>Model not found</b></summary>

<br/>

Make sure `LLM_MODEL` matches a model available for your chosen provider.

</details>

<br/>

<div align="center">

Built with 💜 using FastAPI, LangGraph, and React

</div>