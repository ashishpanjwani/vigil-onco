#!/bin/bash
set -e

echo "=== Vigil Setup ==="

# Backend
echo ""
echo "1. Installing backend dependencies..."
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -q -r requirements.txt

echo ""
echo "2. Seeding database with 20 mock survivors..."
python seed.py

echo ""
echo "3. Ingesting COG LTFU guidelines into vector store..."
echo "   (Downloads PDFs from survivorshipguidelines.org, falls back to structured summaries)"
python ingest.py

echo ""
echo "4. Starting backend on http://localhost:8000 ..."
uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!

cd ..

# Frontend
echo ""
echo "5. Installing frontend dependencies..."
cd frontend
npm install -q

echo ""
echo "6. Starting frontend on http://localhost:3000 ..."
npm run dev &
FRONTEND_PID=$!

cd ..

echo ""
echo "=== Vigil is running ==="
echo "  Frontend: http://localhost:3000"
echo "  Backend:  http://localhost:8000"
echo "  API docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers."

wait $BACKEND_PID $FRONTEND_PID
