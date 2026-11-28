import os, tempfile
os.environ['DATABASE_PATH']=tempfile.mktemp(suffix='.db')
from fastapi.testclient import TestClient
from backend.main import app
from backend import database
client=TestClient(app)
def setup_function(): database.init_db()
def test_health(): assert client.get('/health').json()=={'status':'ok'}
def test_chat_persists_lead():
    r=client.post('/api/chat',json={'message':'I need a website for my store. Email me at owner@example.com'})
    assert r.status_code==200; body=r.json(); assert body['conversation_id']; assert body['lead']['email']=='owner@example.com'; assert body['lead']['requirement']
def test_unknown_lead(): assert client.get('/api/leads/999999').status_code==404
