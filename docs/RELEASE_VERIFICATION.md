# Local Ollama release — verification

## Owner's Windows runtime evidence (December 11, 2026)

The project owner supplied terminal output for `pip check` and `backend/scripts/verify_rag.py --ollama`, and a browser screenshot. The following excerpts are transcribed from those results; they are not simulated test output.

```text
No broken requirements found.
PASS: actual LangChain/FAISS retrieval and craft filter
{
  "status": "ready",
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "learned_embeddings": true,
  "indexed_documents": 672,
  "error_type": null
}
PASS: ollama_faiss answer with 2 source(s)
PASS: unrelated question rejected
AWS NOT TESTED (no paid call). Run --live only after AWS configuration.
```

The owner also reported that the frontend and backend run locally. The supplied browser screenshot confirms an Ollama answer and the `LangChain / FAISS + Ollama (local AI)` method label. That answer focused on painting and omitted major doll-making materials. A separate screenshot showed an abstention for a Toda Embroidery question while Thanjavur Doll was selected; this is not a successful Toda-specific test. Actual source cards were not visible in the supplied screenshot; source count was verified by the terminal run.

See [browser screenshot](images/ask-the-artisan-demo.png). The screenshot is cropped only to remove browser chrome and the taskbar.

## Packaging release checks

The application source code in the full Ollama release was retained. Only documentation and demo assets were updated for this publication package.

| Command | Result |
| --- | --- |
| `python -m unittest discover -s backend -p test_repository.py -v` | 17 passed |
| `python -m unittest discover -s backend -p test_cloud_pipeline.py -v` | 9 passed, 1 skipped (optional real FAISS dependencies absent in packaging environment) |
| `python -m unittest discover -s backend -p test_ollama_pipeline.py -v` | 7 passed (mocked HTTP contracts) |
| `node --test tests/craft-images.test.mjs` | 4 passed |

Total: 37 passed, one skipped. The actual learned-embedding and Ollama checks were run by the owner on Windows, not repeated in the packaging environment. No AWS inference calls or S3 ingestion were run. The production frontend build was not rerun in this packaging iteration. There is no claim of production deployment, measured answer accuracy, or comprehensive security verification.

## Known limitations

- Retrieval completeness and generation accuracy still need a wider evaluation set.
- Two craft entries have introductory research rather than full instructional dossiers.
- Confirm all dataset and image reuse rights before a public release.
- Existing historical reports record earlier iterations and may describe now-superseded behavior.
- Optional cloud setup must be authenticated and independently verified before claiming live AWS integration.
