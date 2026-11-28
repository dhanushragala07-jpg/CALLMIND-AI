import uuid
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
from twilio.request_validator import RequestValidator
from twilio.twiml.voice_response import VoiceResponse, Gather
from . import database
from .agent import extract_fields, reply
from .config import settings
from pydantic import BaseModel, Field

app=FastAPI(title=settings.app_name,version='0.1.0',description='AI customer requirement collection API')
class ChatInput(BaseModel):
    message: str=Field(min_length=1,max_length=4000)
    conversation_id: str|None=None
@app.on_event('startup')
def startup(): database.init_db()
def validate_twilio(request,form):
    if settings.twilio_auth_token:
        base=settings.public_base_url or str(request.base_url).rstrip('/'); url=base+request.url.path
        if not RequestValidator(settings.twilio_auth_token).validate(url,form,request.headers.get('X-Twilio-Signature','')): raise HTTPException(403,'Invalid Twilio signature')
def twiml(prompt):
    v=VoiceResponse(); v.say(prompt,voice='alice'); g=Gather(input='speech',action='/voice/process',method='POST',speech_timeout='auto',timeout=5); g.say('Please tell me a little more.',voice='alice'); v.append(g); v.say('I did not hear a response. Goodbye.'); v.hangup(); return str(v)
@app.get('/')
def root(): return {'name':settings.app_name,'status':'running','docs':'/docs'}
@app.get('/health')
def health(): return {'status':'ok'}
@app.post('/api/chat')
async def chat(data:ChatInput):
    cid=data.conversation_id or str(uuid.uuid4()); database.ensure_conversation(cid); database.add_message(cid,'user',data.message)
    history=database.get_messages(cid); fields={}
    for m in history:
        if m['role']=='user': fields.update(extract_fields(m['content']))
    answer=await reply(history,fields); database.add_message(cid,'assistant',answer); lead=database.upsert_lead(cid,fields)
    return {'conversation_id':cid,'reply':answer,'lead':lead}
@app.get('/api/leads')
def leads(limit:int=100): return database.list_leads(max(1,min(limit,500)))
@app.get('/api/leads/{lead_id}')
def lead(lead_id:int):
    item=database.get_lead(lead_id)
    if not item: raise HTTPException(404,'Lead not found')
    return item
@app.post('/voice/incoming')
async def voice_incoming(request:Request):
    form=await request.form(); validate_twilio(request,form); cid=str(form.get('CallSid') or uuid.uuid4()); database.ensure_conversation(cid,'voice')
    return Response(twiml('Hello, you have reached CALLMIND, an AI assistant. How can I help you today?'),media_type='application/xml')
@app.post('/voice/process')
async def voice_process(request:Request):
    form=await request.form(); validate_twilio(request,form); cid=str(form.get('CallSid') or uuid.uuid4()); speech=str(form.get('SpeechResult') or '').strip(); database.ensure_conversation(cid,'voice')
    if not speech: return Response(twiml('I could not catch that. What are you looking for?'),media_type='application/xml')
    database.add_message(cid,'user',speech); history=database.get_messages(cid); fields={}
    for m in history:
        if m['role']=='user': fields.update(extract_fields(m['content']))
    answer=await reply(history,fields); database.add_message(cid,'assistant',answer); database.upsert_lead(cid,fields)
    return Response(twiml(answer),media_type='application/xml')
