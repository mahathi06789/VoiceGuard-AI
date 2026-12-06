FROM python:3.11.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 VOICEGUARD_DB=/app/data/voiceguard.db
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY tests ./tests
COPY sample_data ./sample_data
RUN mkdir -p /app/data
EXPOSE 8000
CMD ["sh", "-c", "python -m src.demo && uvicorn src.main:app --host 0.0.0.0 --port 8000"]
