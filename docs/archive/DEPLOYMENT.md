# Deployment Guide - Back to Traditional

## Current Setup (Day 2)

### Local Development

**System Requirements:**
- Node.js 18+
- Python 3.11+
- Modern web browser

**Current Architecture:**
```
Frontend (React)          Backend (FastAPI)       Data Layer
localhost:5173      →     localhost:8000     →    JSON files
```

### Quick Start

1. **Clone and Setup:**
```bash
git clone [repository]
cd back-to-tradition
```

2. **Frontend Setup:**
```bash
npm install
cp .env.example .env
# Edit .env if needed (default: VITE_API_URL=http://localhost:8000)
npm run dev
```

3. **Backend Setup:**
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env if needed (default port: 8000)
python -m app.main
```

4. **Verify:**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Testing

**Backend API Tests:**
```bash
cd backend
python test_api.py
```

**Frontend Tests:**
```bash
npm run lint
npm run build
```

## Environment Variables

### Frontend (.env)
```bash
VITE_API_URL=http://localhost:8000
```

### Backend (backend/.env)
```bash
PORT=8000
HOST=0.0.0.0
CORS_ORIGINS=http://localhost:5173,http://localhost:5174
DATA_DIR=../data
```

## Data Structure

```
data/
├── public/
│   ├── crafts/          # Craft definitions
│   ├── references/      # Knowledge records
│   └── images/          # Image metadata
├── artisan/
│   ├── interviews/      # Artisan interviews (future)
│   └── knowledge/       # Artisan knowledge (future)
├── processed/
│   ├── documents/       # RAG documents
│   └── chunks/          # Document chunks (future)
└── evaluation/
    └── questions.json   # Test questions
```

## API Endpoints

### Public Endpoints
- `GET /` - API info
- `GET /api/health` - Health check
- `GET /api/crafts` - List crafts
- `GET /api/crafts/{id}` - Craft details
- `GET /api/crafts/{id}/lessons` - Craft lessons
- `GET /api/crafts/{id}/knowledge` - Craft knowledge
- `POST /api/ask` - Ask question

### API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Production Considerations (Future)

### Day 3+ Deployment Requirements

**AWS Services (Planned):**
- AWS Bedrock (LLM)
- Amazon OpenSearch/Vector DB (embeddings)
- AWS Lambda (serverless functions)
- Amazon S3 (data storage)
- Amazon CloudFront (CDN)
- AWS Secrets Manager (credentials)

**Environment Variables (Future):**
```bash
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=xxx
AWS_SECRET_ACCESS_KEY=xxx
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0

# Vector Database
OPENSEARCH_ENDPOINT=xxx
OPENSEARCH_INDEX=kalamkari-knowledge

# Production URLs
API_URL=https://api.backtotraditional.com
FRONTEND_URL=https://backtotraditional.com
```

### Security (Future)

**Required for Production:**
- [ ] API authentication
- [ ] Rate limiting
- [ ] HTTPS/TLS
- [ ] Secrets management
- [ ] Input validation
- [ ] CORS restrictions
- [ ] Logging and monitoring

### Performance (Future)

**Optimizations:**
- [ ] Vector search caching
- [ ] CDN for static assets
- [ ] Database connection pooling
- [ ] Response compression
- [ ] Load balancing

### Monitoring (Future)

**Metrics to Track:**
- API response times
- Error rates
- Knowledge retrieval accuracy
- User engagement
- Source attribution

## Current Limitations

**Day 2 MVP:**
- ✅ Local keyword-based retrieval (not semantic search)
- ✅ No authentication required
- ✅ Single craft (Kalamkari)
- ✅ Development responses (not full RAG)
- ✅ JSON file storage (not database)

**Will be addressed in Day 3+**

## Troubleshooting

### Frontend Issues

**Port already in use:**
```bash
# Vite will automatically try next available port
# Check terminal output for actual port
```

**API connection failed:**
```bash
# Verify backend is running on correct port
curl http://localhost:8000/api/health

# Check VITE_API_URL in .env
cat .env
```

### Backend Issues

**Port 8000 in use:**
```bash
# Change PORT in backend/.env
PORT=8001

# Update frontend .env accordingly
VITE_API_URL=http://localhost:8001
```

**Module not found:**
```bash
cd backend
pip install -r requirements.txt
```

**CORS errors:**
```bash
# Add your frontend URL to CORS_ORIGINS in backend/.env
CORS_ORIGINS=http://localhost:5173,http://localhost:5174
```

### Data Issues

**Knowledge not found:**
```bash
# Verify data files exist
ls data/public/crafts/kalamkari.json
ls data/public/references/kalamkari_knowledge.json
ls data/processed/documents/kalamkari_docs.json
```

## Project Status

**Completed:**
- ✅ Day 1: Frontend foundation
- ✅ Day 2: Data + FastAPI + RAG foundation

**Next Steps:**
- 🔜 Day 3: AWS Bedrock integration
- 🔜 Vector embeddings
- 🔜 Semantic search
- 🔜 Enhanced answer generation

## Support

For issues or questions:
1. Check this deployment guide
2. Review README.md
3. Check API documentation at /docs
4. Review .kiro/DAY_1_COMPLETION.md and DAY_2_COMPLETION.md

---

**Last Updated:** Day 2 - October 5, 2026
