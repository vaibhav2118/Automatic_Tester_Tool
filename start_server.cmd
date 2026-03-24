@echo off
echo Starting TestGenie API Server...
echo Restricted reload directory to 'backend' so report generations don't trigger crashes.
python -m uvicorn backend.main:app --reload --reload-dir backend --port 8000
