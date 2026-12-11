# Quick Start Guide
**Back to Traditional - Application Startup**

---

## ✅ Both Services Are Now Running!

### Frontend (React + Vite)
- **URL:** http://localhost:5173/
- **Status:** ✅ Running
- **Process:** Terminal ID 7

### Backend (FastAPI + Python)
- **URL:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Status:** ✅ Running  
- **Process:** Terminal ID 5

---

## How to Access the Application

### Option 1: Frontend (Recommended)
**Open in browser:** http://localhost:5173/

This is the main application interface with:
- Craft exploration
- Learning paths
- Ask the Artisan Q&A interface

### Option 2: Backend API Directly
**Open in browser:** http://localhost:8000/docs

This shows the FastAPI documentation where you can test endpoints directly.

---

## Common URLs

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:5173/ | Main application |
| Backend API | http://localhost:8000/ | API info |
| API Health | http://localhost:8000/api/health | Health check |
| API Docs | http://localhost:8000/docs | Interactive API documentation |
| Get Crafts | http://localhost:8000/api/crafts | List all crafts |

---

## ⚠️ Important: Port Numbers

The screenshot shows you tried to access **127.0.0.1:8000** directly in the browser.

- **127.0.0.1:8000** = Backend API (returns JSON, not a web page)
- **localhost:5173** = Frontend web interface (the actual website)

**To use the application, visit: http://localhost:5173/**

---

## Starting the Services (If They Stop)

### Start Backend
```bash
cd backend
python -m app.main
```

### Start Frontend (in a separate terminal)
```bash
npm run dev
```

---

## Stopping the Services

### Stop Backend
- Press `Ctrl+C` in the backend terminal

### Stop Frontend
- Press `Ctrl+C` in the frontend terminal

---

## Troubleshooting

### "Cannot reach this page" Error
**Problem:** Trying to access wrong port  
**Solution:** Use http://localhost:5173/ for the frontend

### Port Already in Use
**Problem:** Another process is using the port  
**Solution:**
```bash
# Find what's using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

### Backend Not Responding
**Problem:** Backend crashed or not started  
**Solution:**
```bash
cd backend
python -m app.main
```

### Frontend Shows "Unable to connect"
**Problem:** Backend not running or CORS issue  
**Solution:**
1. Verify backend is running: http://localhost:8000/api/health
2. Check CORS_ORIGINS in backend/.env includes http://localhost:5173

---

## Verification Tests

### Test Backend
```bash
cd backend
python test_ingested_data.py
```

### Test Frontend Integration
```bash
python test_frontend_integration.py
```

---

## Current Status Summary

✅ Backend running on port 8000  
✅ Frontend running on port 5173  
✅ 16 crafts available  
✅ Local RAG fallback operational  
✅ All tests passing (17/17)  

**Next Step:** Open http://localhost:5173/ in your browser
