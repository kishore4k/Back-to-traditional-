# LangChain / FAISS / AWS integration — verification

> **Release update:** See [current verification](RELEASE_VERIFICATION.md) for the project owner’s successful December 11 Windows runtime tests. Earlier packaging-environment results below are historical.

This iteration starts from the previous corrected repository and retains the original frontend design, 16 craft entries and 672 processed current documents. `docs/VERIFICATION.md` records the prior iteration, not newly repeated checks.

## Newly executed in this environment

| Check | Result |
| --- | --- |
| Repository regression | 17 passed (one checks the mocked managed Bedrock request) |
| New cloud contracts | 9 passed; AWS SDK request validated with Botocore Stubber, no live requests |
| Real LangChain / FAISS integration and vector-cache test | 1 skipped: packages not installed and package host DNS unavailable |
| Strict FAISS verifier | Correctly exited 1 with ModuleNotFoundError, did not report a fallback as success |
| Uvicorn HTTP smoke | Health, local grounded answer with retrieval method, and off-topic rejection passed |
| S3 upload staging | 672 text files and 672 corresponding metadata sidecars validated locally; not uploaded |
| Python compilation | Passed |
| Frontend ESLint | Passed using available supplied dependencies |
| Frontend production build/browser | Not verified; prior environment had Windows native dependencies and no package-network access |
| Live AWS STS, Bedrock inference, managed KB/S3 ingestion | Not executed: no authorized AWS account/profile available; no cloud resources created |

The executed backend tests used preinstalled Python 3.13.5 libraries; a clean installation of the revised requirements has not been verified. GitHub Actions is included to run actual FAISS hashing tests and frontend build on a network-enabled runner; its run has not been observed. The learned MiniLM model download, vector index and live model generation must still be verified on the user's machine. No cloud claims should be made until those checks pass.

## Changes

- Use LangChain Documents, an actual FAISS index, and optional local MiniLM embeddings. Keep deterministic hashing only as a no-model-download smoke test. Cache vectors by model and corpus hash using non-pickle NumPy files.
- Search eligible craft candidates using FAISS over the complete current corpus (legacy Kalamkari separate), retaining relevance gating and document IDs.
- Add `bedrock_faiss` mode, with Bedrock Converse receiving the top three local passages. Strict JSON citation IDs must refer to actual input documents. Invalid or insufficient responses fall back safely. This is not a guarantee of factual entailment.
- Keep optional separate managed `bedrock_kb` mode and S3 ingestion staging; managed cloud resources remain unprovisioned.
- Add per-request method labels and observational RAG health status. No paid invocation from a health request; no cloud call when relevance or FAISS gate fails in combined mode.
- Add strict local/live verifier, AWS setup guide, GitHub Actions, dependency lists, and cache exclusions. No keys, private environment files, dependencies, or cached model vectors included.

## Remaining acceptance steps

1. On an internet-connected Python 3.11/3.12 environment install `backend/requirements-semantic.txt` and run `backend/scripts/verify_rag.py`.
2. Use an authorized AWS account/profile and supported model. Review potential charges and dataset rights. Run `backend/scripts/verify_rag.py --live`.
3. If managed S3/Knowledge Base ingestion is required, follow `backend/BEDROCK_SETUP.md` and additionally verify with `--live --mode bedrock_kb`.
4. Run frontend build and browser demo; verify displayed method labels and actual cited answers. See README and setup guide for commands.
