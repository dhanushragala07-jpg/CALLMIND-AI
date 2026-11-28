import uuid
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field
from twilio.request_validator import RequestValidator
from twilio.twiml.voice_response import VoiceResponse, Gather
from . import database
from .agent import collect_fields, reply
from .config import settings

app = FastAPI(title=settings.app_name, version="0.1.0", description="AI customer requirement collection API")

class ChatInput(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: str | None = None

@app.on_event("startup")
def startup():
    database.init_db()

def validate_twilio(request, form):
    if settings.twilio_auth_token:
        base = settings.public_base_url or str(request.base_url).rstrip("/")
        url = base + request.url.path
        valid = RequestValidator(settings.twilio_auth_token).validate(
            url, form, request.headers.get("X-Twilio-Signature", "")
        )
        if not valid:
            raise HTTPException(403, "Invalid Twilio signature")

def twiml(prompt):
    voice = VoiceResponse()
    voice.say(prompt, voice="alice")
    action_url = (settings.public_base_url + "/voice/process") if settings.public_base_url else "/voice/process"
    gather = Gather(input="speech", action=action_url, method="POST", speech_timeout="auto", timeout=5)
    gather.say("Please tell me a little more.", voice="alice")
    voice.append(gather)
    voice.say("I did not hear a response. Goodbye.")
    voice.hangup()
    return str(voice)

@app.get("/")
def root():
    return {"name": settings.app_name, "status": "running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/chat")
async def chat(data: ChatInput):
    conversation_id = data.conversation_id or str(uuid.uuid4())
    database.ensure_conversation(conversation_id)
    database.add_message(conversation_id, "user", data.message)
    history = database.get_messages(conversation_id)
    fields = collect_fields(history)
    answer = await reply(history, fields)
    database.add_message(conversation_id, "assistant", answer)
    lead = database.upsert_lead(conversation_id, fields)
    return {"conversation_id": conversation_id, "reply": answer, "lead": lead}

@app.get("/api/leads")
def leads(limit: int = 100):
    return database.list_leads(max(1, min(limit, 500)))

@app.get("/api/leads/{lead_id}")
def lead(lead_id: int):
    item = database.get_lead(lead_id)
    if not item:
        raise HTTPException(404, "Lead not found")
    return item

@app.post("/voice/incoming")
async def voice_incoming(request: Request):
    form = await request.form()
    validate_twilio(request, form)
    call_id = str(form.get("CallSid") or uuid.uuid4())
    database.ensure_conversation(call_id, "voice")
    return Response(twiml("Hello, you have reached CALLMIND, an AI assistant. How can I help you today?"), media_type="application/xml")

@app.post("/voice/process")
async def voice_process(request: Request):
    form = await request.form()
    validate_twilio(request, form)
    call_id = str(form.get("CallSid") or uuid.uuid4())
    speech = str(form.get("SpeechResult") or "").strip()
    database.ensure_conversation(call_id, "voice")
    if not speech:
        return Response(twiml("I could not catch that. What are you looking for?"), media_type="application/xml")
    database.add_message(call_id, "user", speech)
    history = database.get_messages(call_id)
    fields = collect_fields(history)
    answer = await reply(history, fields)
    database.add_message(call_id, "assistant", answer)
    database.upsert_lead(call_id, fields)
    return Response(twiml(answer), media_type="application/xml")
