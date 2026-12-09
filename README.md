# CALLMIND AI 🤖📞

**Listen. Understand. Collect. Act.**

CALLMIND is evolving into a configurable, multi-business AI receptionist platform. Business administrators will be able to select a predefined business category or create a custom configuration, then tailor the receptionist's questions, services, required information and workflow.

> **Current development status:** The repository contains an early FastAPI MVP for text conversations, basic requirement extraction, SQLite lead storage and a starter Twilio voice webhook. The local development prototype now also runs Qwen 2.5 3B through Ollama. The local Ollama prototype and the existing repository backend have not yet been merged into one implementation.

## Product architecture

See [Product Architecture v1](docs/PRODUCT_ARCHITECTURE.md) for:
- Predefined categories plus administrator-defined custom businesses.
- Shared AI engine with per-business configuration.
- Tenant isolation for business data.
- Structured customer intake and server-side validation.
- Backend-controlled tools and honest action confirmation.
- Planned MySQL, admin dashboard, voice and telephony phases.

## Current MVP quick start

Python 3.10+ is required.

```bash
git clone https://github.com/dhanushragala07-jpg/CALLMIND-AI.git
cd CALLMIND-AI
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env`. Add `OPENAI_API_KEY` for model-powered conversations. Without it, a deterministic fallback is used.

Run `uvicorn backend.main:app --reload` and open http://127.0.0.1:8000/docs.

## Try it

POST `/api/chat` with JSON such as:

```json
{"message":"I need a website for my clothing store. Email me at owner@example.com"}
```

Pass the returned `conversation_id` in later requests to continue the conversation. View saved leads at GET `/api/leads`.

## Voice calling

See [Twilio setup](docs/TWILIO_SETUP.md). Configure the Twilio incoming-call webhook as `https://YOUR_PUBLIC_HOST/voice/incoming` with HTTP POST. The starter flow uses Twilio speech gathering and spoken responses; it is not streaming audio and does not place outbound calls.

## Tests

Run `pytest`.

## Existing MVP API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/chat` | Start or continue a text conversation |
| GET | `/api/leads` | List leads |
| GET | `/api/leads/{id}` | Read one lead |
| POST | `/voice/incoming` | Twilio incoming-call webhook |
| POST | `/voice/process` | Process recognized caller speech |

## Existing project structure

- `backend/main.py` — FastAPI routes and Twilio webhooks
- `backend/agent.py` — conversation logic and field extraction
- `backend/database.py` — SQLite persistence
- `backend/config.py` — environment configuration
- `tests/` — starter API tests
- `docs/` — architecture and voice setup

## Roadmap

- [x] API backend, text conversation, basic extraction and SQLite leads
- [x] Twilio voice webhook foundation
- [x] Documentation and starter tests
- [ ] Local Ollama provider integrated into the FastAPI backend
- [ ] Structured, administrator-configurable intake workflows
- [ ] MySQL persistence and tenant isolation
- [ ] Authentication, business membership and role-based access
- [ ] Admin dashboard and human handoff
- [ ] Streaming speech-to-text and text-to-speech
- [ ] Outbound calling and production deployment

## Privacy and security

Do not commit API keys, Twilio credentials, `.env` files or customer data. Before using CALLMIND with real callers, disclose AI use, obtain appropriate consent, secure lead endpoints, define retention/deletion procedures and comply with applicable privacy and telecom laws. Lead endpoints in the current development MVP are unauthenticated and must not be exposed as a production service.
