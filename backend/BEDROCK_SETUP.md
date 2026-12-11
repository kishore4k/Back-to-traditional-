# Activate Amazon Bedrock safely

**Status:** AWS API request and error handling have been tested against Botocore Stubber. No live AWS calls were made in the preparation environment. Actual LangChain/FAISS execution requires installation on a machine with internet access. Choose a mode below. An authorized AWS account, IAM permission, and model availability are required for any live mode. AWS inference, storage and managed vector resources can incur charges.

## A. Run LangChain + FAISS locally (no AWS charges)

From the repository root in VS Code PowerShell, using Python 3.11 or 3.12:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-semantic.txt
.\.venv\Scripts\python.exe backend/scripts/verify_rag.py
```

The first run downloads the MiniLM model and creates the local vector cache. `verify_rag.py` fails with nonzero exit status unless the actual LangChain/FAISS path ran. It checks retrieval, craft isolation, sources, and an unrelated question. It cannot silently treat TF-IDF fallback as successful. The default learned model is `sentence-transformers/all-MiniLM-L6-v2` (English-focused). In the app, enable `LOCAL_EMBEDDING_MODEL` in `backend/.env` as below. The smaller `requirements-faiss.txt` plus `--embedding-model hashing` can verify FAISS without model weights, but this is not a learned semantic embedding test. Delete `backend/.rag_cache/` after changing model revisions to rebuild. The corpus has 672 current documents; retrieval uses TF-IDF relevance gates before FAISS reranking, not unrestricted semantic-only retrieval.

## B. Connect FAISS directly to live Bedrock (recommended first)

This mode does not require an AWS Knowledge Base, OpenSearch, or an S3 bucket; it sends the top retrieved local documents to the model via Converse. It is the quickest path to a combined LangChain/FAISS + Bedrock demo and avoids creating a managed vector store.

1. Sign in to your authorized AWS account. Review your credits and billing dashboard; create a budget alert before inference. Budget alerts are not guaranteed spending caps. Review rights to use the research before sending document excerpts to AWS. Do not use the AWS root user or someone else's credentials. Use an IAM role or least-privilege identity with `bedrock:InvokeModel` for your selected model. For inference profiles, the profile and permitted destination model resources may both need authorization.
2. Install AWS CLI v2 if needed. For accounts with IAM Identity Center, run `aws configure sso --profile btt-dev`, then `aws sso login --profile btt-dev`. For other authorized identities, follow the AWS CLI authentication documentation. Verify the identity privately with `aws sts get-caller-identity --profile btt-dev`. Do not share its account/ARN output, credentials, or session tokens in chat, screenshots or GitHub.
3. In the Bedrock console select an enabled region and a supported Converse model. Amazon Nova Lite is an example (`amazon.nova-lite-v1:0` in `us-east-1` where supported). If your account requires an inference profile, use its supported ID or ARN (e.g. `us.amazon.nova-lite-v1:0` for a supported US source region). Check availability and routing policy for your account; this example is not a guarantee of access.
4. Create a private backend environment file (`Copy-Item backend/.env.example backend/.env`) and update these lines:

```dotenv
RAG_MODE=bedrock_faiss
LOCAL_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
AWS_REGION=us-east-1
AWS_PROFILE=btt-dev
BEDROCK_MODEL_ID=amazon.nova-lite-v1:0
BEDROCK_KNOWLEDGE_BASE_ID=
```

Use your actual authorized region/profile/model. AWS credentials remain in the standard credential provider chain, not the repository. If the default profile already works, omit `AWS_PROFILE`.

5. After reviewing potential inference charges, run:

```powershell
.\.venv\Scripts\python.exe backend/scripts/verify_rag.py --live
```

This authenticates STS (identifiers hidden), verifies actual FAISS retrieval, makes one model inference request for a documented question, validates source IDs and checks that an unrelated question is rejected. If it fails, it reports the actual failure state; it never calls a fallback answer a live success. Expected success indicators: `PASS: actual LangChain/FAISS retrieval and craft filter`, `PASS: AWS identity authenticated`, `PASS: bedrock_faiss answer with ... source(s)`. These are expected examples, not results already obtained. The model receives up to three truncated evidence passages; prompts and citation-ID validation reduce unsupported claims but cannot prove factual entailment.

6. Start the app:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

In a second terminal run `npm ci` and `npm run dev`. The first FAISS question may take time if the model/index is not warmed; the verification script caches document vectors for subsequent server startup. Open http://localhost:5173. In Ask the Artisan, select Thanjavur Doll, then ask what materials are used. The response label must say `LangChain / FAISS + Amazon Bedrock`. In the API inspect `method: bedrock_faiss`, `retrieval_method: langchain_faiss`, and nonempty sources. `faiss_local` or `local_fallback` means AWS generation did not succeed. `/api/health/rag` reports last observed runtime status; it makes no paid health request and initially reports `not_tested`.

## C. Optional S3 + managed Amazon Bedrock Knowledge Base

This is a separate deployment mode, not required for FAISS + Converse. It is necessary if you want to claim actual S3/managed Knowledge Base ingestion. Use only your authorized resources. A managed vector database can incur ongoing charges even when idle. Review pricing and your budget first.

1. Review dataset redistribution and cloud-processing rights. Stage the local corpus (no cloud writes):

```powershell
.\.venv\Scripts\python.exe backend/scripts/prepare_bedrock_data.py
```

The `bedrock_upload/` directory contains `.txt` passages and matching `.metadata.json` files carrying `craft_id`, `document_id`, and source metadata. Use a new private bucket or an isolated prefix in your own account, with public access blocked. Review all files before upload. When authorized, upload with the AWS CLI (replace placeholders):

```powershell
aws s3 sync bedrock_upload/ s3://YOUR-PRIVATE-BUCKET/back-to-traditional/ --profile btt-dev
```

2. In the Bedrock console, create a Knowledge Base with a supported embedding model and vector store. Set its S3 data source to that bucket/prefix and configure a scoped service role for S3 read, embedding invocation and vector storage. Choose an appropriate chunking strategy (the staged files are already small passages). Start a data-source sync and wait for successful ingestion. Retain the Knowledge Base ID. Check that craft_id metadata is indexed for filtering.
3. Edit `backend/.env` and set `RAG_MODE=bedrock_kb`, `BEDROCK_KNOWLEDGE_BASE_ID` to the actual ID, `BEDROCK_MODEL_ID` to a supported foundation model ID or full inference-profile ARN (not a bare profile ID), `AWS_REGION` to the KB region, and the authorized AWS profile. Keep `LOCAL_EMBEDDING_MODEL` for local fallback. The application role needs `bedrock:RetrieveAndGenerate` and the appropriate model/KB permissions; ingestion uses a separate service role.
4. Run `python backend/scripts/verify_rag.py --live --mode bedrock_kb` with the virtual-environment Python. Expect `method: bedrock_rag` and nonempty citations from the correct craft, after successful STS and local FAISS checks. Review the KB ingestion status in the AWS console as independent confirmation. A fallback does not prove cloud ingestion. Restart FastAPI to use the new mode.
5. When finished, turn off cloud mode and clean up only resources you created, including any vector store that accrues costs. Do not delete shared or existing resources.

## Troubleshooting

| State | Meaning / action |
| --- | --- |
| FAISS error / `ModuleNotFoundError` | Install semantic requirements in the same virtual environment used to run the script. |
| Model download error | Ensure internet access and model availability; try the offline hashing smoke test to isolate FAISS installation. |
| `NoCredentialsError`, expired credentials or STS failure | Configure or renew your authorized profile. |
| `AccessDeniedException` | Check the selected model, region, inference profile, IAM permissions and account restrictions. |
| Invalid model response | The strict JSON/citation contract failed or model abstained; use local evidence and review a compatible model. |
| `faiss_unavailable` | No cloud inference was made in combined mode because actual FAISS retrieval did not succeed. |
| `local_fallback` | TF-IDF fallback; do not claim Bedrock or FAISS success. |
| `faiss_local` | FAISS succeeded, but no usable cloud generation was returned. |

For public deployment, require HTTPS, authentication where appropriate, restricted CORS, rate limits and usage monitoring before exposing a paid inference endpoint. This is a local development/demo configuration, not a hardened production service.

Official references:
- [AWS CLI authentication / IAM Identity Center](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html)
- [Bedrock Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html)
- [Nova Lite model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-lite.html)
- [Bedrock S3 data source](https://docs.aws.amazon.com/bedrock/latest/userguide/s3-data-source-connector.html)
- [Bedrock Knowledge Base RetrieveAndGenerate](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-test-retrieve-generate.html)
