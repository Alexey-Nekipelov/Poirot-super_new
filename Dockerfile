FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

RUN apt-get update \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot ./bot
COPY assets ./assets

RUN python -c "from pathlib import Path; from bot.stickers import ensure_stickers; ensure_stickers(Path('assets/stickers'))"

CMD ["python", "-m", "bot"]
