# Lesson 5 - Docker deployment
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Addons (optional - uncomment for full stack)
COPY requirements-addons.txt .
RUN pip install --no-cache-dir -r requirements-addons.txt

COPY app/ ./app/

EXPOSE 8000

# Ollama typically runs on host - override OLLAMA_BASE_URL if needed
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
