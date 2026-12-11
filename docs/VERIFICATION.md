# Verification — 11 December 2026

> **Release update:** See [current verification](RELEASE_VERIFICATION.md) for the project owner’s successful December 11 Windows runtime tests. Earlier packaging-environment results below are historical.

## Newly executed checks

| Check | Result |
| --- | --- |
| Local FastAPI regression suite | 17/17 passed (includes mock Bedrock request/citations) |
| HTTP frontend-to-API contract suite | 7/7 passed against running Uvicorn |
| Ingested-data HTTP suite | 10/10 passed |
| Craft update HTTP suite | 6/6 passed |
| Basic API HTTP smoke suite | Passed |
| RAG integration HTTP suite | Passed in local fallback mode |
| Ingestion | 16/16 craft entries, 672 current chunks |
| Frontend ESLint | Passed, exit code 0 |
| Vite production build | Blocked: supplied Windows-only Rolldown binary cannot run on Linux; npm ci could not fetch the native Linux dependency in this environment |
| Browser end-to-end rendering | Not verified; build blocker above |
| Live AWS Bedrock/S3 | Not verified; requires configured AWS resources, permissions and ingestion |
| Optional LangChain/FAISS dense embeddings | Implemented as an opt-in adapter; not run because dependencies/model unavailable |

Backend checks used Python 3.13.5 and the preinstalled libraries (not a fresh pinned dependency installation). Node 22.16.0 was available. The previous development reports in `archive/` are historical and are not evidence of this verification. The API integration suite tests HTTP contracts; it is not a browser test.

## Changes

Fixed missing global retrieval, named-craft filtering, duplicate document identifiers, detail lookup for Thanjavur Veena and Netti works, actual lessons from manufacturing data, frontend handling of rich craft metadata and API failures, source references, question validation, CORS configuration, explicit progress completion and environment-file exclusions. Added six source-backed introductory documents for Toda Embroidery and Chettinad Kottan. The detailed research and lessons for those two remain pending. Added TF-IDF vector retrieval, optional dense reranking, and S3 ingestion staging with per-document metadata. Generic illustration remains instead of individual craft photographs.

## Remaining manual steps

Run `npm ci`, `npm run build`, and browser smoke tests on your computer. Configure and verify cloud integration only if you want live Bedrock generation. For a public GitHub repository, review third-party content permissions first. No actual `.env`, installed dependencies, caches, or build output are included.
