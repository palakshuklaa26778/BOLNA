import os, secrets, hashlib, hmac, json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from fastapi import FastAPI, HTTPException, Depends, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy import select, delete as sql_delete, func
from sqlalchemy.exc import IntegrityError
from .db import Base, engine, SessionLocal, User, Session, Entry as EntryModel
from .nlp.analyzer import analyze

ROOT=Path(__file__).resolve().parents[1]
ENV=os.getenv('ENVIRONMENT','development')
ORIGINS=[x.strip().rstrip('/') for x in os.getenv('CORS_ORIGINS','http://localhost:8000,http://localhost:5173').split(',') if x.strip()]
COOKIE_SECURE=os.getenv('COOKIE_SECURE','false').lower()=='true'
COOKIE_SAMESITE=os.getenv('COOKIE_SAMESITE','lax').lower()
SESSION_DAYS=int(os.getenv('SESSION_DAYS','14'))
COOKIE='bolna_session'
app=FastAPI(title='BOLNA API',version='2.0.0',docs_url='/api/docs' if ENV!='production' else None,redoc_url=None)
app.add_middleware(CORSMiddleware,allow_origins=ORIGINS,allow_credentials=True,allow_methods=['GET','POST','PUT','DELETE','OPTIONS'],allow_headers=['Content-Type'])

@app.on_event('startup')
def startup(): Base.metadata.create_all(bind=engine)
def db():
 s=SessionLocal()
 try: yield s
 finally: s.close()
def now(): return datetime.now(timezone.utc)
def hash_pw(p,s=None):
 s=s or secrets.token_hex(16); d=hashlib.pbkdf2_hmac('sha256',p.encode(),s.encode(),310000); return s+'$'+d.hex()
def verify(p,stored):
 try: s,h=stored.split('$',1); return hmac.compare_digest(hash_pw(p,s).split('$',1)[1],h)
 except Exception: return False
def token_hash(t): return hashlib.sha256(t.encode()).hexdigest()
def set_session(response:Response,s,user_id:int):
 raw=secrets.token_urlsafe(48); exp=now()+timedelta(days=SESSION_DAYS); s.add(Session(token_hash=token_hash(raw),user_id=user_id,expires_at=exp)); s.commit()
 response.set_cookie(COOKIE,raw,max_age=SESSION_DAYS*86400,httponly=True,secure=COOKIE_SECURE,samesite=COOKIE_SAMESITE,path='/')
def current_user(request:Request,s=Depends(db)):
 raw=request.cookies.get(COOKIE)
 if not raw: raise HTTPException(401,'Please log in')
 sess=s.get(Session,token_hash(raw))
 if not sess or sess.expires_at.replace(tzinfo=timezone.utc) <= now(): raise HTTPException(401,'Session expired')
 u=s.get(User,sess.user_id)
 if not u: raise HTTPException(401,'Session expired')
 return u
class Register(BaseModel): name:str=Field(min_length=1,max_length=80); email:EmailStr; password:str=Field(min_length=8,max_length=128)
class Login(BaseModel): email:EmailStr; password:str
class EntryIn(BaseModel): title:str=Field(default='',max_length=300); content:str=Field(min_length=1,max_length=100000)
def user_json(u): return {'id':u.id,'name':u.name,'email':u.email}
def entry_json(e): return {'id':e.id,'title':e.title,'content':e.content,'created_at':e.created_at.isoformat(),'updated_at':e.updated_at.isoformat(),'analysis':json.loads(e.analysis_json) if e.analysis_json else None}

@app.get('/api/health')
def health(s=Depends(db)):
 try: s.execute(select(func.count()).select_from(User)).scalar(); return {'status':'ok','app':'BOLNA','database':'connected'}
 except Exception: raise HTTPException(503,'Database unavailable')
@app.post('/api/auth/register')
def register(x:Register,response:Response,s=Depends(db)):
 u=User(email=str(x.email).lower().strip(),name=x.name.strip(),password_hash=hash_pw(x.password),created_at=now()); s.add(u)
 try: s.commit(); s.refresh(u)
 except IntegrityError: s.rollback(); raise HTTPException(409,'An account with this email already exists')
 set_session(response,s,u.id); return {'user':user_json(u)}
@app.post('/api/auth/login')
def login(x:Login,response:Response,s=Depends(db)):
 u=s.scalar(select(User).where(User.email==str(x.email).lower().strip()))
 if not u or not verify(x.password,u.password_hash): raise HTTPException(401,'Incorrect email or password')
 set_session(response,s,u.id); return {'user':user_json(u)}
@app.post('/api/auth/logout')
def logout(request:Request,response:Response,s=Depends(db)):
 raw=request.cookies.get(COOKIE)
 if raw: s.execute(sql_delete(Session).where(Session.token_hash==token_hash(raw))); s.commit()
 response.delete_cookie(COOKIE,path='/',secure=COOKIE_SECURE,samesite=COOKIE_SAMESITE); return {'ok':True}
@app.get('/api/me')
def me(u=Depends(current_user)): return user_json(u)
@app.get('/api/entries')
def entries(q:str='',u=Depends(current_user),s=Depends(db)):
 stmt=select(EntryModel).where(EntryModel.user_id==u.id)
 if q: stmt=stmt.where(EntryModel.content.ilike(f'%{q}%'))
 return [entry_json(e) for e in s.scalars(stmt.order_by(EntryModel.updated_at.desc())).all()]
@app.post('/api/entries')
def create(x:EntryIn,u=Depends(current_user),s=Depends(db)):
 t=now(); e=EntryModel(user_id=u.id,title=x.title,content=x.content,created_at=t,updated_at=t,analysis_json=json.dumps(analyze(x.content))); s.add(e); s.commit(); s.refresh(e); return entry_json(e)
@app.put('/api/entries/{eid}')
def update(eid:int,x:EntryIn,u=Depends(current_user),s=Depends(db)):
 e=s.scalar(select(EntryModel).where(EntryModel.id==eid,EntryModel.user_id==u.id))
 if not e: raise HTTPException(404,'Entry not found')
 e.title=x.title;e.content=x.content;e.updated_at=now();e.analysis_json=json.dumps(analyze(x.content));s.commit();return entry_json(e)
@app.delete('/api/entries/{eid}')
def delete(eid:int,u=Depends(current_user),s=Depends(db)):
 e=s.scalar(select(EntryModel).where(EntryModel.id==eid,EntryModel.user_id==u.id))
 if not e: raise HTTPException(404,'Entry not found')
 s.delete(e);s.commit();return {'ok':True}
@app.get('/api/dashboard')
def dashboard(u=Depends(current_user),s=Depends(db)):
 rows=s.scalars(select(EntryModel).where(EntryModel.user_id==u.id).order_by(EntryModel.created_at)).all()
 trend=[]
 for e in rows:
  a=json.loads(e.analysis_json) if e.analysis_json else analyze(e.content); trend.append({'date':e.created_at.date().isoformat(),'words':a['lexical']['total_words'],'diversity':a['lexical']['vocabulary_diversity']})
 dates=sorted({e.created_at.date() for e in rows},reverse=True); streak=0; cursor=now().date()
 if cursor not in dates: cursor-=timedelta(days=1)
 for day in dates:
  if day==cursor: streak+=1; cursor-=timedelta(days=1)
  elif day<cursor: break
 return {'entry_count':len(rows),'total_words':sum(len(e.content.split()) for e in rows),'writing_days':len(dates),'current_streak':streak,'trend':trend}

FRONT=ROOT/'frontend'
if FRONT.exists():
 app.mount('/assets',StaticFiles(directory=FRONT),name='assets')
 @app.get('/{path:path}')
 def spa(path:str): return FileResponse(FRONT/'index.html')
