FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# /app/data is where the Fly volume is mounted — just ensure subdirs exist
RUN mkdir -p /app/data/guidelines /app/data/chroma

ENV PYTHONUNBUFFERED=1

EXPOSE 8000

# start.sh: seeds DB on first boot, then starts the server
CMD ["sh", "start.sh"]
