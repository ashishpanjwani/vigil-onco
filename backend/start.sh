#!/bin/sh
set -e

# Ensure data directories exist on the mounted volume
mkdir -p /app/data/guidelines /app/data/chroma

# Seed the database on first boot (lightweight — no ML models)
if [ ! -f /app/data/vigil.db ]; then
  echo "==> First boot: seeding database..."
  python3 seed.py
  echo "==> Seeding complete."
fi

echo "==> Starting Vigil API..."
exec uvicorn main:app --host 0.0.0.0 --port 8000
