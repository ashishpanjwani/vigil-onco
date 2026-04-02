#!/bin/sh
set -e

# Ensure data directories exist on the mounted volume
mkdir -p /app/data/guidelines /app/data/chroma

# Seed the database on first boot (if DB doesn't exist yet)
if [ ! -f /app/data/vigil.db ]; then
  echo "==> First boot: seeding database..."
  python3 seed.py
  echo "==> Seeding complete."
fi

# Ingest COG guidelines into ChromaDB if not yet done
if [ ! -d /app/data/chroma/cog_ltfu_guidelines ] || [ -z "$(ls -A /app/data/chroma 2>/dev/null)" ]; then
  echo "==> First boot: ingesting COG LTFU guidelines..."
  python3 ingest.py || echo "==> Ingest failed (PDF may be unavailable) — falling back to built-in guidelines."
  echo "==> Ingest complete."
fi

echo "==> Starting Vigil API..."
exec uvicorn main:app --host 0.0.0.0 --port 8000
