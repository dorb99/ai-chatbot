## Lesson 1 – Core Chatbot (MVP)

- **Purpose**: Basic FastAPI chatbot talking to Ollama, no persistence or auth.
- **Files to walk through**
  - `app/main.py` – App factory, router registration, addon toggles.
  - `app/config.py` – Settings and feature flags from `.env`.
  - `app/core/ollama.py` – Thin client around the Ollama HTTP API.
  - `app/core/chat.py` – Chat service that calls Ollama.
  - `app/api/routes/chat.py` – `/chat` endpoint wiring request → service → response.
  - `app/api/routes/health.py` – Simple health check (good first endpoint to show).
  - `app/schemas/chat.py` – Pydantic models for chat request/response.

## Lesson 2 – MongoDB Persistence

- **Purpose**: Store conversations and messages in MongoDB.
- **Feature flag / config**
  - `.env` – `MONGODB_ENABLED`, `MONGODB_URI`.
  - `app/main.py` – `_register_addons` MongoDB branch.
- **Files to walk through**
  - `app/addons/mongodb/__init__.py` – Export surface + router registration.
  - `app/addons/mongodb/client.py` – MongoDB client + database wiring.
  - `app/addons/mongodb/models.py` – Conversation/message document models.
  - `app/addons/mongodb/repository.py` – CRUD helpers for conversations/messages.
  - `app/addons/mongodb/routes.py` – `/conversations` endpoints (create, get, add message).
  - `tests/test_mongodb_repository.py` – Repository behavior and edge cases.

## Lesson 3 – Authentication (JWT + Users)

- **Purpose**: Add user accounts and protect chat/history with JWT.
- **Feature flag / config**
  - `.env` – `AUTH_ENABLED`, `JWT_SECRET`, `JWT_EXPIRE_MINUTES`.
  - `app/main.py` – Auth addon branch + dependency on MongoDB.
- **Files to walk through**
  - `app/addons/auth/__init__.py` – Export surface + `/auth` router registration.
  - `app/addons/auth/models.py` – User model for persistence.
  - `app/addons/auth/user_repo.py` – User repository (register, lookup, etc.).
  - `app/addons/auth/jwt.py` – Password hashing + JWT create/verify.
  - `app/addons/auth/service.py` – Extract/verify JWT from requests.
  - `app/addons/auth/routes.py` – `/auth/register` and `/auth/login` endpoints.
  - `app/dependencies.py` – `get_optional_user` / auth dependency used by routes.
  - `app/api/routes/chat.py` – Shows how chat is optionally protected when auth is on.

## Lesson 4 – Redis Caching

- **Purpose**: Cache recent chat responses for faster repeats.
- **Feature flag / config**
  - `.env` – `REDIS_ENABLED`, `REDIS_URL`.
  - `app/main.py` – Redis addon branch and initialization.
- **Files to walk through**
  - `app/addons/redis/__init__.py` – Export surface + init function.
  - `app/addons/redis/client.py` – Redis client and basic helpers.
  - (Optionally) revisit `app/core/chat.py` – Where caching is integrated around the model call.

## Lesson 5 – Docker & Deployment

- **Purpose**: Run the whole stack (API + MongoDB + Redis) via Docker.
- **Files to walk through**
  - `Dockerfile` – Container for the FastAPI app.
  - `docker-compose.yml` – Orchestration for API, MongoDB, Redis, networks.
  - `README.md` – Section “Lesson 5 – Docker” for run instructions and Linux note.

## Cross‑Cutting: Tests and Fixtures

- **Purpose**: Use tests as documentation for behavior across lessons.
- **Files to skim**
  - `tests/conftest.py` – Shared fixtures (test client, test DB, etc.).
  - `tests/test_schemas.py` – Schema expectations and validation.
  - `tests/test_mongodb_repository.py` – MongoDB behavior (already listed in Lesson 2).
