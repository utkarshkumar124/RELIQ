@echo off
echo Starting RELIQ Servers...

echo Starting Backend on port 8000...
start "RELIQ Backend" cmd /k "cd backend && call venv\Scripts\activate.bat && set PYTHONPATH=%%CD%% && uvicorn app.main:app --port 8000 --reload"

echo Starting Frontend...
start "RELIQ Frontend" cmd /k "cd frontend && npm run dev"

echo RELIQ is starting up! The frontend will be available at http://localhost:5173/
