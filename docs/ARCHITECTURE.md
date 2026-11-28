# CALLMIND architecture

FastAPI exposes chat, lead-management, health and Twilio webhook routes. The agent uses an OpenAI-compatible Chat Completions API when an API key is configured; a deterministic fallback keeps local development usable without a key. SQLite stores conversations, messages and structured leads. Twilio speech gathering and TwiML provide a basic phone-call flow.

## Flow
1. A chat or phone conversation creates a conversation record.
2. User messages are stored.
3. Basic contact and requirement fields are extracted.
4. The agent asks a follow-up or confirms that a human team can follow up.
5. The lead is saved in SQLite.

## MVP limitations
This is not a production call-center platform. It does not include streaming audio, outbound calls, a human dashboard, authentication on lead endpoints, or production-grade retention controls. Add authentication, rate limiting, consent handling, monitoring and a data-retention policy before real customer use.
