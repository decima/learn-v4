FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    FASTEMBED_CACHE_PATH=/models \
    EMBED_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

WORKDIR /app

RUN pip install --no-cache-dir fastembed==0.4.2

COPY server.py /app/server.py

EXPOSE 8085

CMD ["python3", "-u", "/app/server.py"]
