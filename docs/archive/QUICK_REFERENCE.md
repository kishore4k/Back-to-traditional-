# Quick Reference - Back to Traditional

## Current Status (Day 3 Complete)

**Backend:** http://localhost:8000  
**Frontend:** http://localhost:5173  
**Status:** All tests passing ✅  

## Key Files

### Backend API
- `backend/app/main.py` - FastAPI app
- `backend/app/routes/ai.py` - Ask the Artisan endpoint
- `backend/app/services/ai_service.py` - AI question answering

### RAG System (Day 3)
- `backend/app/rag/bedrock_client.py` - Bedrock integration
- `backend/app/rag/retriever.py` - Retriever with fallback
- `backend/app/rag/prompt.py` - Hallucination control

### Data
- `data/crafts/` - 15 Tamil Nadu crafts
- `data/crafts/crafts_index.json` - Craft metadata
- `data/processed/documents/` - RAG documents

## API Endpoints

### Health
```bash
GET /api/health
GET /api/health/rag
```

### Ask the Artisan
```bash
POST /api/ask
{
  "question": "What is Kalamkari?",
  "craft_id": "kalamkari"
}
```

### Crafts
```bash
GET /api/crafts
GET /api/crafts/{craft_id}
```

## Run Tests

```bash
cd backend
python test_rag_integration.py
```

## Start Services

### Backend
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
npm run dev
```

## Configuration

### Current (.env)
```bash
# Local fallback mode (no AWS config)
```

### To Enable Bedrock (.env)
```bash
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
BEDROCK_KNOWLEDGE_BASE_ID=your_kb_id
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
```

## Documentation

- `README.md` - Main project overview
- `backend/BEDROCK_SETUP.md` - AWS setup guide
- `.kiro/DAY_3_COMPLETION.md` - Full Day 3 report
- `.kiro/DAY_3_FINAL_STATUS.md` - Test results
- `DAY_3_SUMMARY.md` - Quick summary

## 15 Tamil Nadu Crafts

1. Thanjavur Doll ✅ (example complete)
2. Arumbavur Wood Carving
3. Nachiarkoil Kuthuvilakku
4. Mahabalipuram Stone Sculpture
5. Pattamadai Pai
6. Toda Embroidery
7. Thanjavur Painting
8. Thanjavur Veenai
9. Chettinad Kottan
10. Madurai Sungudi
11. Bhavani Jamakkalam
12. Kallakurichi Wood Carving
13. Karuppur Kalamkari
14. Temple Jewellery of Nagercoil
15. Thanjavur Netti Works

## Common Commands

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

cd ..
npm install

# Run tests
cd backend
python test_rag_integration.py

# Check API
curl http://localhost:8000/api/health
curl http://localhost:8000/api/health/rag

# Test ask endpoint
curl -X POST http://localhost:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"What is Kalamkari?","craft_id":"kalamkari"}'
```

## Project Structure

```
back-to-traditional/
├── backend/
│   ├── app/
│   │   ├── rag/               # Day 3: Bedrock RAG
│   │   ├── routes/            # API endpoints
│   │   ├── services/          # Business logic
│   │   └── models/            # Data models
│   ├── BEDROCK_SETUP.md       # AWS guide
│   └── test_rag_integration.py
├── src/                       # React frontend
├── data/
│   ├── crafts/                # 15 Tamil Nadu crafts
│   └── processed/             # RAG documents
└── .kiro/                     # Documentation
```

## Support

See detailed documentation:
- Implementation: `.kiro/DAY_3_COMPLETION.md`
- AWS Setup: `backend/BEDROCK_SETUP.md`
- API Docs: http://localhost:8000/docs
