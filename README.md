# AI Chatbot Platform

Modular AI chatbot backend built for teaching. Each lesson adds one optional addon without breaking the core.

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) installed and running
- `ollama run tinyllama` (or another model)

## Quick Start (Lesson 1 - MVP)

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

```bash
# Test
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{"message": "Hello!"}'
```

## Project Structure

```
app/
├── main.py           # FastAPI app
├── config.py         # Settings from .env
├── core/             # Core chatbot (always present)
│   ├── ollama.py     # Ollama API client
│   └── chat.py       # Chat service
├── api/routes/       # Endpoints
├── schemas/          # Pydantic models
└── addons/           # Optional modules
    ├── mongodb/      # Lesson 2 - persistence
    ├── auth/         # Lesson 3 - JWT
    └── redis/        # Lesson 4 - caching
```

## Addons

### Lesson 2 - MongoDB (Persistence)

```bash
pip install -r requirements-addons.txt
```

Set in `.env`:
```
MONGODB_ENABLED=true
MONGODB_URI=mongodb://localhost:27017
```

New endpoints:
- `POST /conversations` - create conversation
- `GET /conversations/{id}` - get history
- `POST /conversations/{id}/messages` - chat with history

### Lesson 3 - Authentication

```
AUTH_ENABLED=true
MONGODB_ENABLED=true  # Required for user storage
JWT_SECRET=your-secret
```

New endpoints:
- `POST /auth/register` - register
- `POST /auth/login` - login (returns JWT)

Protected routes require `Authorization: Bearer <token>`.

### Lesson 4 - Redis (Caching)

```
REDIS_ENABLED=true
REDIS_URL=redis://localhost:6379
```

Caches recent chat responses for faster repeats.

### Lesson 5 - Docker

```bash
docker-compose up --build
```

Runs API + MongoDB + Redis. Ollama must run on host (or set `OLLAMA_BASE_URL`).

On Linux, add to docker-compose `api` service:
```yaml
extra_hosts:
  - "host.docker.internal:172.17.0.1"
```

## Configuration Reference

| Variable | Default | Description |
|----------|---------|-------------|
| OLLAMA_BASE_URL | http://localhost:11434 | Ollama server |
| OLLAMA_MODEL | tinyllama:latest | Model name |
| MONGODB_ENABLED | false | Enable persistence |
| MONGODB_URI | mongodb://localhost:27017 | MongoDB connection |
| AUTH_ENABLED | false | Enable JWT auth |
| JWT_SECRET | change-me-in-production | Signing key |
| REDIS_ENABLED | false | Enable caching |
| REDIS_URL | redis://localhost:6379 | Redis connection |

## Tests

```bash
pytest tests/ -v
```

## Lesson Progression

| Day | Addon | Question |
|-----|-------|----------|
| 1 | None | How do we connect AI to an API? |
| 2 | MongoDB | How do we store conversations? |
| 3 | Auth | How do we support multiple users? |
| 4 | Redis | How do we make it faster? |
| 5 | Docker | How do we deploy? |
