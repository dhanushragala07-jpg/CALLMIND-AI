# Twilio voice setup

1. Install dependencies and run `uvicorn backend.main:app --reload`.
2. Expose the server through an HTTPS tunnel or deploy it.
3. In your Twilio phone number Voice configuration, set the incoming-call webhook to `https://YOUR_PUBLIC_HOST/voice/incoming` using HTTP POST.
4. Set `TWILIO_AUTH_TOKEN` and `PUBLIC_BASE_URL` in your environment. Signature validation is enabled when the auth token is present.
5. Call the Twilio number and speak after the greeting. Leads are available at `/api/leads`.

You need your own Twilio account, configured phone number and credentials. Never commit credentials or `.env` files.
