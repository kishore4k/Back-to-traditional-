# Back to Traditional

An AI-powered traditional craft knowledge preservation and learning platform.

## Project Overview

Back to Traditional preserves documented traditional craft knowledge and makes it accessible to younger learners through a structured digital learning experience with RAG-powered AI assistance.

### Core Concept

- **Preserve** traditional craft knowledge in digital format
- **Structure** knowledge into progressive learning paths
- **Connect** learners with documented artisan wisdom
- **Assist** learning through AI-powered Q&A with knowledge retrieval

**Important Principle:** AI does not replace the artisan. It helps make documented artisan knowledge more accessible.

## Current Status

✅ **Day 1:** Complete Frontend Foundation  
✅ **Day 2:** Data + FastAPI + RAG Foundation  
✅ **Day 3:** Amazon Bedrock RAG Integration  
🔜 **Day 4:** Final Polish & Deployment (Planned)

## Architecture

### Frontend (React + Vite)
- Professional UI for craft learning
- Ask the Artisan interface
- Progress tracking
- Responsive design

### Backend (FastAPI)
- RESTful API
- Knowledge retrieval system
- Source attribution
- Hallucination control

### Data Layer
- Hybrid dataset (public reference + artisan knowledge)
- Structured knowledge records
- RAG-ready documents
- Source tracking

## Tech Stack

- **Frontend:** React 19 + Vite 8 + React Router
- **Backend:** Python 3.11 + FastAPI + Pydantic
- **Data:** JSON-based knowledge base
- **Styling:** Pure CSS with dark mode support

## Project Structure

```
├── src/                    # Frontend React application
│   ├── components/         # Reusable UI components
│   ├── pages/             # Page components
│   ├── services/          # API services
│   └── data/              # Frontend data
├── backend/               # FastAPI backend
│   └── app/
│       ├── routes/        # API endpoints
│       ├── services/      # Business logic
│       ├── models/        # Pydantic schemas
│       └── rag/           # RAG implementation
└── data/                  # Knowledge base
    ├── public/            # Public reference data
    ├── artisan/           # Artisan knowledge
    ├── processed/         # RAG-ready documents
    └── evaluation/        # Test questions
```

## Getting Started

### Prerequisites
- Node.js 18+ (for frontend)
- Python 3.11+ (for backend)

### Installation

1. **Install frontend dependencies:**
```bash
npm install
```

2. **Install backend dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

3. **Configure environment:**
```bash
# Frontend (.env)
VITE_API_URL=http://localhost:8000

# Backend (backend/.env)
PORT=8000
HOST=0.0.0.0
CORS_ORIGINS=http://localhost:5173,http://localhost:5174
DATA_DIR=../data
```

### Running the Application

**Start Backend:**
```bash
cd backend
python -m app.main
# Runs on http://localhost:8000
# API Docs: http://localhost:8000/docs
```

**Start Frontend:**
```bash
npm run dev
# Runs on http://localhost:5173
```

### Development Commands

```bash
# Frontend
npm run dev          # Start development server
npm run build        # Build for production
npm run lint         # Run ESLint

# Backend
cd backend
python -m app.main   # Start FastAPI server
```

## API Endpoints

### Health & Info
- `GET /api/health` - Health check
- `GET /` - API info

### Crafts
- `GET /api/crafts` - List all crafts
- `GET /api/crafts/{craft_id}` - Get craft details
- `GET /api/crafts/{craft_id}/lessons` - Get craft lessons
- `GET /api/crafts/{craft_id}/knowledge` - Get craft knowledge

### AI
- `POST /api/ask` - Ask a question and get answer with sources

## Current Features

### Day 1 (Complete)
- ✅ Professional landing page
- ✅ Craft exploration interface
- ✅ Learning path system
- ✅ Lesson navigation
- ✅ Ask the Artisan UI
- ✅ Progress tracking
- ✅ Responsive design

### Day 2 (Complete)
- ✅ Kalamkari knowledge base (10 records)
- ✅ FastAPI backend with 7 endpoints
- ✅ Knowledge retrieval system
- ✅ Source attribution
- ✅ Hallucination control
- ✅ Frontend-backend integration
- ✅ Hybrid data architecture

### Day 3 (Complete)
- ✅ Amazon Bedrock RAG integration
- ✅ BedrockRAGClient with Knowledge Base support
- ✅ Unified RAGRetriever with automatic fallback
- ✅ 15 Tamil Nadu crafts data structure
- ✅ Craft metadata support
- ✅ Environment configuration for AWS
- ✅ Hallucination prevention prompts
- ✅ Comprehensive Bedrock setup documentation
- ✅ Local fallback preserved
- ✅ API compatibility maintained

## Knowledge Base

### Tamil Nadu Traditional Crafts (15 Crafts)

The platform now supports 15 traditional crafts from Tamil Nadu:

1. **Thanjavur Doll** - Traditional dancing dolls
2. **Arumbavur Wood Carving** - Intricate wood carving
3. **Nachiarkoil Kuthuvilakku** - Traditional lamps
4. **Mahabalipuram Stone Sculpture** - Stone carving art
5. **Pattamadai Pai** - Traditional mats
6. **Toda Embroidery** - Tribal embroidery
7. **Thanjavur Painting** - Classical painting
8. **Thanjavur Veenai** - Musical instrument
9. **Chettinad Kottan** - Traditional baskets
10. **Madurai Sungudi** - Tie-dye textiles
11. **Bhavani Jamakkalam** - Traditional rugs
12. **Kallakurichi Wood Carving** - Wood carving art
13. **Karuppur Kalamkari** - Hand-painted textiles
14. **Temple Jewellery of Nagercoil** - Traditional jewelry
15. **Thanjavur Netti Works** - Metal crafts

**Data Structure:**
- `knowledge.md` - Primary RAG knowledge (for Bedrock ingestion)
- `knowledge.json` - Structured metadata
- `knowledge.pdf` - Reference documentation

**Sources:**
All knowledge sourced from credible public references about Tamil Nadu traditional crafts.

## Data Ethics

This project follows strict data ethics:
- ✅ No fabricated artisan information
- ✅ Clear source attribution
- ✅ Proper consent for artisan knowledge
- ✅ Transparent about data types
- ✅ Respect for traditional knowledge

## Next Steps (Day 4)

- [ ] Enable Bedrock Knowledge Base with actual AWS setup
- [ ] Ingest 15 craft knowledge.md files into Knowledge Base
- [ ] Test end-to-end RAG with real generation
- [ ] Add remaining craft knowledge files
- [ ] Final UI polish and optimizations
- [ ] Production deployment preparation

## Design Philosophy

- **Clean:** Modern, minimal interface
- **Warm:** Traditional culture meets modern technology
- **Educational:** Learning-focused, not commercial
- **Accessible:** Mobile-responsive, clear navigation
- **Ethical:** Proper attribution and consent

## Browser Support

- Modern browsers with ES6+ support
- Responsive design (mobile, tablet, desktop)
- Dark mode support

## License

Copyright © 2026 Back to Traditional

---

**Built for interview preparation** - 4-day MVP timeline  
**Day 1 Status:** ✅ Complete Frontend Foundation  
**Day 2 Status:** ✅ Data + FastAPI + RAG Foundation
