# Research Agent BAckend

FastAPI backend for the AI Engineer research-agent tech test.
Users upload text files and ask research questions.
A Gemini agent answers in Markdown, streams the answer, and decides itself when to search the uploaded files or the web.

The app lets a user:

- enter a research request
- upload source files
- view a streamed markdown response

Architecture, design decisions, limitations, evaluation and next steps are in [docs/documentation.pdf](docs/documentation.pdf).

![Architecture](docs/architecture.png)

## Requirements

- Python 3.12+ and [uv](https://docs.astral.sh/uv/)
- Node.js 20+ and npm (for frontend)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com)

## Setup

```sh
git clone <repo-url>
cd agentic_chat/backend
uv sync
cp .env.example .env
```

Put your key in `backend/.env`:

```text
GEMINI_API_KEY=your-key-here
```

Settings are in `backend/config.py`:

| Setting | Default | Meaning |
|---|---|---|
| `GEMINI_MODEL` | `gemini-3.6-flash` | Model the agent uses |
| `EMBEDDING_MODEL` | `gemini-embedding-001` | Model for embeddings |
| `CHUNK_WORDS` / `CHUNK_OVERLAP` | `300` / `50` | Chunk size and overlap, in words |
| `TOP_K` | `6` | Passages returned per document search |
| `MAX_TOOL_CALLS` | `4` | Maximum tool calls per question |
| `ENABLE_GOOGLE_SEARCH` | `False` | Web search, needs a key with billing enabled |



## Run

Backend (port 8787, which the frontend expects):

```sh
cd backend
uv run uvicorn main:app --port 8787 --reload
```

Frontend, in a second terminal:

```sh
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.



## What it app does in general

- `POST /api/sources`: reads uploaded text files, splits them into chunks, embeds them and stores them in memory.
- `POST /api/research`: runs a Gemini agent on the question and streams the answer as plain text.
- The agent has tools:
  - `search_documents`: searches the uploaded files.
  - Google Search (optional): searches the web. Needs a Gemini key with billing enabled.
- The agent cites the file passages it uses, e.g. `[example.txt, part 2]`.

## Project structure

```text
agentic_chat/
├── backend/
│   ├── main.py           # FastAPI app and the two endpoints
│   ├── agent.py          # Gemini agent and its tools
│   ├── prompts.py        # system prompt
│   ├── sources.py        # splits text into chunks
│   ├── embeddings.py     # Gemini embeddings, batches in parallel
│   ├── vector_store.py   # in-memory FAISS index
│   ├── config.py         # models and settings
│   └── .env.example
├── frontend/             # provided React app (unchanged)
├── example.txt
└── docs/
    ├── documentation.pdf
```

Notes:

- Uploaded files live in memory. Restarting the backend (also every `--reload`) clears them. Upload again after a restart.
- The free Gemini tier allows only a few requests per minute. One question can use 2 to 3 requests. If you see a rate-limit error, wait a minute.

## Web search

Web search uses Gemini's built-in Google Search.
It does not work on the free tier (the API returns a 429 quota error).

To turn it on:

1. Use a Gemini key with billing enabled.
2. Set `ENABLE_GOOGLE_SEARCH = True` in `backend/config.py`.

## Try it

Upload [example.txt](example.txt).
It is a fictional requirements specification for a battery management unit, with requirement IDs, standards, customer needs, open issues and a change log.

Questions about the document:

| Question | Expected answer |
|---|---|
| What is the maximum continuous and peak discharge current of the BMU-48, and how is it verified? | 40 A continuous, 80 A peak for 10 s. Verified by test case TC-ELE-03 (REQ-ELE-003). |
| Are there any conflicting requirements in the BMU-48 specification? | Yes. REQ-THM-002 allows charging only from 0 °C, REQ-CHG-004 allows charging down to -5 °C. Tracked as OI-01. |
| Which requirements are still open, and who owns the open issues? | REQ-PRT-004, REQ-COM-002, REQ-ENV-003. OI-01: Lena Hoffmann, OI-02: fleet backend team, OI-03: functional safety team. |
| Which customer need does REQ-THM-001 come from, and what changed in version 0.8? | CN-03 (winter use). In v0.8 the peak discharge current went from 60 A to 80 A. |

General question (answered without searching the files):

| Question | Expected answer |
|---|---|
| What is the difference between verification and validation in systems engineering? | Verification: "did we build it right?" Validation: "did we build the right thing?" |

Web questions (need `ENABLE_GOOGLE_SEARCH = True` and a billing-enabled key, not tested on the free tier):

| Question | Expected answer |
|---|---|
| What is SAP's share price today? | Current price with web sources. |
| What is NVIDIA's stock price today? | Current price with web sources. |
| Does the BMU-48 charging temperature range match common guidance for lithium-ion cells? | Values from the document plus web sources. |

Wording changes between runs. The facts should stay the same.

## Documentation

See [docs/documentation.pdf](docs/documentation.pdf) for:

- architecture and design decisions
- limitations
- evaluation plan (how and why)
- next steps
