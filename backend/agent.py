import re, httpx
from .config import settings
SYSTEM='You are CALLMIND, a friendly AI customer-intake assistant. Understand the customer need and collect their name, phone or email, business, requirement, budget, location and preferred date. Ask one concise question at a time. Never invent details, promise prices or claim a booking is made. Say you are an AI. Do not request passwords or payment card details.'
def extract_fields(text):
    out={}; email=re.search(r'[\\w.+-]+@[\\w-]+(?:\\.[\\w-]+)+',text); phone=re.search(r'(?<!\\w)(?:\\+?\\d[\\d ()-]{7,}\\d)(?!\\w)',text)
    if email: out['email']=email.group(0)
    if phone: out['phone']=re.sub(r'[^+\\d]','',phone.group(0))
    if any(w in text.lower() for w in ('website','app','quotation','service','product','repair','booking')): out['requirement']=text[:500]
    return out
def fallback(history,fields):
    if not fields.get('requirement'): return 'Thanks for reaching out. Could you tell me what product or service you need?'
    if not fields.get('name'): return 'Understood. May I know your name?'
    if not (fields.get('phone') or fields.get('email')): return 'Thanks. What phone number or email address can the team use to contact you?'
    return 'Thank you. I have captured the details. A team member can review your requirement and follow up.'
async def reply(history,fields):
    if not settings.openai_api_key: return fallback(history,fields)
    messages=[{'role':'system','content':SYSTEM}]+history[-12:]
    try:
        async with httpx.AsyncClient(timeout=25) as client:
            r=await client.post(settings.openai_base_url+'/chat/completions',headers={'Authorization':'Bearer '+settings.openai_api_key},json={'model':settings.openai_model,'messages':messages,'temperature':0.4}); r.raise_for_status(); return r.json()['choices'][0]['message']['content'].strip()
    except (httpx.HTTPError,KeyError,IndexError,TypeError,ValueError): return fallback(history,fields)
