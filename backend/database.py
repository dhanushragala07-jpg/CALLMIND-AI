import os, sqlite3, json
from contextlib import contextmanager
from datetime import datetime, timezone
from .config import settings

def now(): return datetime.now(timezone.utc).isoformat()
@contextmanager
def connection():
    folder=os.path.dirname(settings.database_path)
    if folder: os.makedirs(folder, exist_ok=True)
    db=sqlite3.connect(settings.database_path); db.row_factory=sqlite3.Row
    try:
        yield db; db.commit()
    finally: db.close()
def init_db():
    with connection() as db:
        db.executescript('''CREATE TABLE IF NOT EXISTS conversations(id TEXT PRIMARY KEY, channel TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT NOT NULL, role TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT NOT NULL UNIQUE, name TEXT, phone TEXT, email TEXT, business TEXT, requirement TEXT, budget TEXT, location TEXT, preferred_date TEXT, status TEXT NOT NULL DEFAULT 'new', summary TEXT, raw_data TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL, updated_at TEXT NOT NULL);''')
def ensure_conversation(cid, channel='chat'):
    stamp=now()
    with connection() as db:
        db.execute('INSERT OR IGNORE INTO conversations VALUES(?,?,?,?)',(cid,channel,stamp,stamp))
        db.execute('UPDATE conversations SET updated_at=? WHERE id=?',(stamp,cid))
def add_message(cid,role,content):
    with connection() as db: db.execute('INSERT INTO messages(conversation_id,role,content,created_at) VALUES(?,?,?,?)',(cid,role,content,now()))
def get_messages(cid,limit=20):
    with connection() as db: rows=db.execute('SELECT role,content FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT ?',(cid,limit)).fetchall()
    return [dict(x) for x in reversed(rows)]
def get_lead(lead_id):
    with connection() as db: row=db.execute('SELECT * FROM leads WHERE id=?',(lead_id,)).fetchone()
    return dict(row) if row else None
def upsert_lead(cid,fields):
    keys=('name','phone','email','business','requirement','budget','location','preferred_date'); stamp=now()
    with connection() as db:
        old=db.execute('SELECT * FROM leads WHERE conversation_id=?',(cid,)).fetchone()
        vals={k:(fields.get(k) or (old[k] if old else None)) for k in keys}
        if old:
            db.execute('UPDATE leads SET name=?,phone=?,email=?,business=?,requirement=?,budget=?,location=?,preferred_date=?,raw_data=?,updated_at=? WHERE conversation_id=?',(*[vals[k] for k in keys],json.dumps(vals),stamp,cid)); lid=old['id']
        else:
            cur=db.execute('INSERT INTO leads(conversation_id,name,phone,email,business,requirement,budget,location,preferred_date,raw_data,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(cid,*[vals[k] for k in keys],json.dumps(vals),stamp,stamp)); lid=cur.lastrowid
    return get_lead(lid)
def list_leads(limit=100):
    with connection() as db: rows=db.execute('SELECT * FROM leads ORDER BY updated_at DESC LIMIT ?',(limit,)).fetchall()
    return [dict(x) for x in rows]
