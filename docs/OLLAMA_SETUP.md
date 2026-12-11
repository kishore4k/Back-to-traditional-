# Local generative AI (Ollama + FAISS)

> **Release update:** See [current verification](RELEASE_VERIFICATION.md) for the project owner’s successful December 11 Windows runtime tests. Earlier packaging-environment results below are historical.

This optional mode uses a local LLM to synthesize answers from retrieved craft evidence. It does not require AWS credentials, cloud credits, or an API key. Internet is needed for the initial software/model downloads. The default model is Qwen2.5 3B (~1.9 GB model download); see its model license at https://ollama.com/library/qwen2.5:3b. The smaller qwen2.5:1.5b (~986 MB) is an alternative if RAM or disk is limited, with possible quality loss. Model files are not included in this repository. CPU generation can be slow. Model outputs are not guaranteed factual; source IDs are validated, not semantic entailment.

## Apply the update to an existing Windows project

Stop the existing frontend/backend (Ctrl+C in each terminal). Extract the update-only ZIP into the existing project root (the folder with package.json), replacing files with the same names. No need to delete .venv, node_modules or the existing embedding cache. For a fresh clone, first install the semantic Python requirements and frontend dependencies per README.

1. Install Ollama from https://ollama.com/download/windows and open a fresh PowerShell terminal. Keep the Ollama app running. Run:

```powershell
ollama --version
ollama pull qwen2.5:3b
```

2. From the project root, create `backend/.env` from `backend/.env.example` if it does not exist. Otherwise update the following keys in the existing `backend/.env` (do not duplicate them):

```dotenv
RAG_MODE=ollama_faiss
OLLAMA_MODEL=qwen2.5:3b
LOCAL_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

3. Verify the actual local model and FAISS retrieval, not just a fallback:

```powershell
.\.venv\Scripts\python.exe backend/scripts/verify_rag.py --ollama
```

Expected: actual LangChain/FAISS retrieval and craft filter PASS, `PASS: ollama_faiss answer with ... source(s)`, unrelated question rejected PASS. AWS NOT TESTED is expected. If the method is `faiss_local`, Ollama generation did not pass. Inspect the printed `ollama` health status and check `ollama list` and whether the Ollama app is running. For lower-memory systems try `ollama pull qwen2.5:1.5b` and change `OLLAMA_MODEL` to that exact tag.

4. Run the backend in one terminal and frontend in another (from project root):

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

```powershell
npm run dev
```

Open http://localhost:5173, ask about Thanjavur Doll materials in Ask the Artisan, and verify the method label reads `LangChain / FAISS + Ollama (local AI)` and sources appear. Test an unrelated question too. If generation fails, the app returns local evidence with the original fallback label, rather than claiming successful AI generation. Health endpoint: http://localhost:8000/api/health/rag. The backend uses only the loopback Ollama endpoint, with bounded timeouts, a structured response schema and citation validation. Keep both services local; do not expose Ollama's port publicly.

## Test evidence

Seven mocked Ollama HTTP contract tests passed. The existing 17 repository and nine AWS contract tests also passed; one optional real FAISS test was skipped because its dependencies are unavailable in the packaging environment. No actual Ollama model has been run in that environment. Run the strict verifier on your own laptop. AWS features remain optional and unverified in live cloud use. Do not claim deployed AWS resources in a resume unless tested.

Official documentation: https://docs.ollama.com/windows ; https://docs.ollama.com/api/chat ; https://docs.ollama.com/capabilities/structured-outputs .
