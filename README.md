# CALLMIND AI 🤖📞

**Listen. Understand. Collect. Act.**

CALLMIND is an AI customer-intake assistant. This repository now contains an MVP backend for text conversations, basic requirement extraction, SQLite lead storage and a starter Twilio voice webhook.

## Quick start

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

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/chat` | Start or continue a text conversation |
| GET | `/api/leads` | List leads |
| GET | `/api/leads/{id}` | Read one lead |
| POST | `/voice/incoming` | Twilio incoming-call webhook |
| POST | `/voice/process` | Process recognized caller speech |

## Project structure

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
- [ ] Authentication and role-based access
- [ ] Admin dashboard and human handoff
- [ ] Streaming speech-to-text and text-to-speech
- [ ] Outbound calling and production deployment

## Privacy and security

Do not commit API keys, Twilio credentials or customer data. Before using CALLMIND with real callers, disclose AI use, obtain appropriate consent, secure lead endpoints, define retention/deletion procedures and comply with applicable privacy and telecom laws. Lead endpoints are unauthenticated in this development MVP.
