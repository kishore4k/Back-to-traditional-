# Back to Traditional

**Preserving Tamil Nadu's traditional craft knowledge through a local, source-aware generative AI learning platform.**

Back to Traditional makes documented craft knowledge easier to explore through an interactive catalogue, structured learning paths and an AI-powered question-answering assistant called **Ask the Artisan**. It is designed to support learning, not replace artisans or hands-on instruction.

**Local RAG verified on Windows · 16 craft entries · 672 indexed passages · No paid API required**

## Project demo

![Ask the Artisan running locally with LangChain, FAISS and Ollama](docs/images/ask-the-artisan-demo.png)

Actual browser screenshot from the project owner's local test on December 11, 2026. The interface displays the selected craft, generated answer and actual generation method. This example confirms integration; the answer is relevant but incomplete (it emphasizes painting materials), illustrating a remaining retrieval-quality limitation.

## Key features

- **Explore crafts:** browse 16 traditional crafts, with craft-specific illustrations and documented history, materials, techniques and geographical information where available.
- **Learning paths:** structured lessons derived from available manufacturing records, with browser-local progress tracking.
- **Ask the Artisan:** retrieval-augmented generation (RAG) using MiniLM semantic embeddings, LangChain, FAISS and the Qwen2.5 3B language model through Ollama.
- **Evidence-aware answers:** craft filtering, relevance checks, source references, rejection of unrelated questions and extractive fallback when local generation is unavailable.
- **Local-first architecture:** no cloud account or paid inference API required for the verified Ollama mode. Initial dependency and model downloads require internet access.

<details>
<summary>View the 16 craft illustrations</summary>

![Locally bundled craft-specific vector illustrations](docs/images/craft-illustrations.jpg)

These are interpretive illustrations, not documentary photographs or verified GI-certified products. See [image inventory](docs/CRAFT_IMAGES.md).
</details>

## Technology stack

| Layer | Technology |
| --- | --- |
| Frontend | React, Vite, React Router, CSS |
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| Retrieval | LangChain, FAISS, MiniLM (`all-MiniLM-L6-v2`), TF-IDF relevance checks |
| Local generation | Ollama, Qwen2.5:3b |
| Knowledge | Structured JSON and Markdown craft research, processed passages |
| Testing | Python unittest, Node test runner, ESLint, GitHub Actions |
| Optional cloud extension | Amazon Bedrock Converse and S3-backed Knowledge Base setup (live deployment unverified) |

## How the RAG pipeline works

```mermaid
flowchart TD
    U[User question and optional craft selection] --> F[React interface]
    F --> API[FastAPI]
    API --> R[Relevance and craft filtering]
    D[672 indexed craft passages] --> R
    R -->|Relevant| E[MiniLM semantic embeddings]
    E --> V[LangChain and FAISS retrieval]
    V --> C[Top relevant passages]
    C --> O[Ollama / Qwen2.5 3B]
    O --> S[Validate returned source identifiers]
    S --> A[Answer with source references]
    R -->|Insufficient evidence| N[Abstain]
    C -->|Generation failure| X[Extractive fallback]
    A --> F
    N --> F
    X --> F
```

The local semantic retriever ranks eligible passages. The generator receives retrieved evidence and returns structured text with source identifiers. Citation validation checks identifiers against the supplied evidence; it does not prove factual entailment or eliminate hallucinations. The optional cloud paths are documented separately.

## Run locally (Windows)

### Prerequisites

- Python 3.11 recommended (3.12 also supported by the intended dependency setup).
- Node.js 22.13+ in the 22.x series, or 24+; npm.
- [Ollama for Windows](https://ollama.com/download/windows), running locally.
- Enough RAM and disk space for Python dependencies, the MiniLM model and the roughly 1.9 GB Qwen2.5 3B model. CPU inference can be slow.

Open a terminal in the repository root (the folder containing `package.json`).

### 1. Install dependencies

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-semantic.txt
.\.venv\Scripts\python.exe -m pip check
npm ci
ollama pull qwen2.5:3b
```

### 2. Configure the backend

Copy the example to a private configuration file:

```powershell
Copy-Item backend/.env.example backend/.env
```

If an existing `backend/.env` is present, edit it rather than overwriting it. Ensure these settings appear once:

```dotenv
RAG_MODE=ollama_faiss
OLLAMA_MODEL=qwen2.5:3b
LOCAL_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### 3. Verify actual local AI generation

```powershell
.\.venv\Scripts\python.exe backend/scripts/verify_rag.py --ollama
```

The first run may download the embedding model and build its cache. The verifier checks the actual FAISS retrieval and Ollama response method; it does not accept a fallback as a successful generation test. `AWS NOT TESTED` is expected.

### 4. Start the application

Keep Ollama running. Start the backend and frontend in separate terminals from the project root.

**Terminal 1 — API**

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

**Terminal 2 — UI**

```powershell
npm run dev
```

| Local address | Purpose |
| --- | --- |
| http://localhost:5173 | Website |
| http://localhost:8000/docs | Interactive REST API documentation |
| http://localhost:8000/api/health/rag | RAG status and configuration |

For macOS/Linux use `python3 -m venv .venv` and `.venv/bin/python` in place of the Windows Python executable, and install Ollama for your operating system. See [Ollama setup and troubleshooting](docs/OLLAMA_SETUP.md) for details.

## Example questions

| Select craft | Question |
| --- | --- |
| Thanjavur Doll | What materials are used in this craft? |
| Thanjavur Veena | How is this instrument manufactured? |
| Toda Embroidery | What are its traditional techniques? |
| Thanjavur Doll | What is the weather today? (Expected: reject unrelated question.) |

Select the matching craft or the unfiltered option. A mismatched selection can prevent retrieval of the requested craft. The two introductory craft records have limited evidence; insufficient detail should produce an abstention rather than invented instructions.

## Verification status

| Capability | Evidence |
| --- | --- |
| Dependency compatibility | Owner's Windows `pip check`: no broken requirements |
| MiniLM, LangChain and FAISS | Actual local verifier passed; 672 indexed passages |
| Ollama generation | Actual `ollama_faiss` response with two sources in local verifier |
| Craft filtering and unrelated question rejection | Passed local verifier |
| Browser demo | Owner supplied screenshot showing generated local AI answer |
| Backend regression and provider-contract suites | 33 passed; 1 optional real FAISS test skipped in packaging environment |
| Craft image mapping | 4 automated tests passed in packaging environment |
| Full frontend production build | Not rerun for this packaging release |
| Live Bedrock and S3 | Not tested; optional future extension |

See [current release verification](docs/RELEASE_VERIFICATION.md) for scope, reproducible commands and known limitations. These checks are smoke/contract tests, not a measured accuracy benchmark across all crafts.

## Repository layout

```text
backend/
  app/                  FastAPI routes, services, retrieval and generators
  scripts/              Ingestion, verification and optional cloud staging
  requirements*.txt     Python dependencies
src/                    React pages, components, services and assets
public/crafts/          16 local craft illustrations plus fallback
data/                  Craft research, processed corpus and evaluation questions
docs/                  Setup, verification and historical documentation
tests/                 Frontend asset tests
.github/workflows/     Automated checks (no live AWS calls)
```

## Development and evaluation

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s backend -p test_repository.py -v
.\.venv\Scripts\python.exe -m unittest discover -s backend -p test_cloud_pipeline.py -v
.\.venv\Scripts\python.exe -m unittest discover -s backend -p test_ollama_pipeline.py -v
node --test tests/craft-images.test.mjs
npm run lint
npm run build
```

Rebuild the processed corpus after changing the craft research with `python backend/scripts/ingest_craft_knowledge.py` (using the virtual environment); restart the backend afterward. Existing HTTP test scripts require a running backend and were designed around local extraction; consult their expected modes before running them.

## Data, limitations and future work

- 16 current craft entries comprise 14 detailed research dossiers and two introductory records (Toda Embroidery and Chettinad Kottan). The 672 indexed passages exclude a separately retained legacy Kalamkari corpus.
- Source identifiers point to retrieved records; direct reference links appear where the underlying records provide them. The knowledge base is documented research, not a verified archive of artisan interviews.
- Future improvements: more complete answers through retrieval evaluation, better craft-selection UX, expanded research for introductory crafts, Tamil support and licensed documentary photos.
- [Optional AWS setup](backend/BEDROCK_SETUP.md) is included for future live Bedrock/S3 work. The verified release uses local Ollama; no AWS resources are provisioned or required.

## Publication and security

Keep the repository private until you have reviewed the reuse rights for the supplied research PDFs, source text, images and other third-party material. Public availability of a source does not necessarily grant republication rights. No blanket software or data license has been assigned. Model downloads are governed by their respective licenses.

Do not commit `.env` files, credentials, model weights, local caches, `.venv`, `node_modules` or generated build output. The supplied `.gitignore` excludes standard local artifacts. Keep the backend and Ollama bound to local interfaces for this development setup; public hosting requires additional security and deployment work.
