import os, secrets, hashlib, hmac, json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from fastapi import FastAPI, HTTPException, Depends, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy import select, delete as sql_delete, func, inspect, text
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
def startup():
 Base.metadata.create_all(bind=engine)
 with engine.begin() as conn:
  columns={c['name'] for c in inspect(conn).get_columns('users')}
  if 'is_admin' not in columns: conn.execute(text('ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT FALSE'))
  if 'is_active' not in columns: conn.execute(text('ALTER TABLE users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT TRUE'))
 admin_email=os.getenv('ADMIN_EMAIL','').lower().strip(); admin_password=os.getenv('ADMIN_PASSWORD','')
 if admin_email and admin_password:
  s=SessionLocal(); u=s.scalar(select(User).where(User.email==admin_email))
  if not u:
   u=User(email=admin_email,name=os.getenv('ADMIN_NAME','BOLNA Admin'),password_hash=hash_pw(admin_password),created_at=now(),is_admin=True,is_active=True); s.add(u)
  else: u.is_admin=True; u.is_active=True; u.password_hash=hash_pw(admin_password)
  s.commit(); s.close()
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
 if not u or not u.is_active: raise HTTPException(401,'Session expired')
 return u
class Register(BaseModel): name:str=Field(min_length=1,max_length=80); email:EmailStr; password:str=Field(min_length=8,max_length=128)
class Login(BaseModel): email:EmailStr; password:str
class EntryIn(BaseModel): title:str=Field(default='',max_length=300); content:str=Field(min_length=1,max_length=100000)
class AdminUserUpdate(BaseModel): is_active:bool
def user_json(u): return {'id':u.id,'name':u.name,'email':u.email,'is_admin':bool(u.is_admin),'is_active':bool(u.is_active)}
def entry_json(e): return {'id':e.id,'title':e.title,'content':e.content,'created_at':e.created_at.isoformat(),'updated_at':e.updated_at.isoformat(),'analysis':json.loads(e.analysis_json) if e.analysis_json else None}
EMOTION_NAMES=['happiness','sadness','anger','anxiety','stress','loneliness','hope','uncertainty','calmness','excitement','overwhelm','self_doubt','mental_fatigue','relief']
def emotion_scores(rows):
 scores={key:0.0 for key in EMOTION_NAMES}
 if not rows: return scores
 for e in rows:
  a=json.loads(e.analysis_json) if e.analysis_json else analyze(e.content)
  for key,value in a.get('emotions',{}).items(): scores[key]=scores.get(key,0)+float(value.get('confidence',0))
 return {key:round(value/len(rows),3) for key,value in scores.items()}
def compare_period(current,previous,day_number):
 current_rank=sorted(current.items(),key=lambda item:item[1],reverse=True)
 previous_rank=sorted(previous.items(),key=lambda item:item[1],reverse=True)
 top=current_rank[0] if current_rank else ('happiness',0)
 old_top=previous_rank[0] if previous_rank else None
 changes=sorted(((key,round(value-previous.get(key,0),3)) for key,value in current.items()),key=lambda item:abs(item[1]),reverse=True)
 visible=[{'label':key.replace('_',' '),'delta':delta} for key,delta in changes if abs(delta)>=.02][:5]
 if not previous_rank:
  report=f'Day {day_number} is your baseline: {top[0].replace("_"," ")} is the strongest language signal so far.'
 elif top[0]==old_top[0]:
  report=f'{top[0].replace("_"," ").title()} is still leading the story, but the balance is changing as your journal grows.'
 else:
  report=f'The lead shifted from {old_top[0].replace("_"," ")} to {top[0].replace("_"," ")}. That is a change in language, not a diagnosis.'
 return {'top_signal':top[0].replace('_',' '),'top_score':top[1],'previous_top':old_top[0].replace('_',' ') if old_top else None,'changes':visible,'report':report}
def daily_summary(day,rows,cumulative=None,previous=None,day_number=1):
 signals={}; evidence={}; words=0; reflection=0; contrast=0
 for e in rows:
  words+=len(e.content.split()); a=json.loads(e.analysis_json) if e.analysis_json else analyze(e.content)
  reflection+=a.get('psycholinguistic',{}).get('causal',{}).get('count',0); contrast+=a.get('psycholinguistic',{}).get('contrast',{}).get('count',0)
  for key,value in a.get('emotions',{}).items():
   if value.get('confidence',0)>=.08:
    signals[key]=signals.get(key,0)+value.get('confidence',0); evidence.setdefault(key,[]).extend(value.get('evidence',[]))
 ranked=sorted(signals,key=signals.get,reverse=True)[:3]
 labels=[key.replace('_',' ') for key in ranked]
 if labels:
  headline='Okay bestie, today was '+('a lot' if any(x in labels for x in ['overwhelm','mental fatigue','self doubt']) else 'a whole little plotline')+'.'
  summary='Your writing gave '+', '.join(labels)+' energy. '
  if evidence.get(ranked[0]): summary+='The language pointed to '+', '.join(dict.fromkeys(evidence[ranked[0]][:3]))+'. '
  if reflection: summary+='You also connected experiences with their possible effects. '
  if contrast: summary+='There was a shift or contrast in the way you described the day. '
  summary+='Basically, your brain was doing the most, but you still showed up. This is a reflection of your words, not a diagnosis or a certainty about how you feel.'
  if any(x in labels for x in ['overwhelm','mental fatigue','self doubt']): suggestions=['Tiny reset, bestie: pick one next thing—not the whole life plan.','If your thoughts are loud, text someone you trust: “Can I vent for a sec?”']
  elif any(x in labels for x in ['sadness','loneliness']): suggestions=['Do one soft thing for yourself tonight, even if it is very small.','You do not have to disappear—send one low-effort message to someone safe.']
  elif any(x in labels for x in ['hope','relief']): suggestions=['Protect this little win. Keep the momentum gentle, not perfect.','Save one sentence about what helped today so future-you can find it.']
  else: suggestions=['Keep writing like this—one honest sentence is already a check-in.','No pressure to fix everything tonight. Just notice what you need next.']
 else:
  headline='First page unlocked ✦'; summary='Okay bestie, this is the beginning of your personal little archive. Keep writing in your own words and BOLNA will start noticing your patterns over time.'; suggestions=['Start messy. You do not need a perfect opening line.','Try writing what you would normally leave unsent.']
 daily_scores=emotion_scores(rows); cumulative_scores=emotion_scores(cumulative or rows)
 return {'date':day.isoformat(),'day_number':day_number,'headline':headline,'summary':summary,'suggestions':suggestions,'signals':labels,'signal_scores':daily_scores,'entry_count':len(rows),'words':words,'running_report':compare_period(cumulative_scores,previous or {},day_number),'cumulative_scores':cumulative_scores}
def streak_count(dates):
 dates=sorted(set(dates)); best=current=0; previous=None
 for day in dates:
  if previous and day==previous+timedelta(days=1): current+=1
  else: current=1
  best=max(best,current); previous=day
 return best
def stamp_shelf(rows):
 dates=[e.created_at.date() for e in rows]; happy_dates=[]
 for e in rows:
  a=json.loads(e.analysis_json) if e.analysis_json else analyze(e.content); emos=a.get('emotions',{})
  if any(emos.get(k,{}).get('confidence',0)>=.08 for k in ['happiness','hope','relief']): happy_dates.append(e.created_at.date())
 best=streak_count(dates); happy=streak_count(happy_dates)
 return [
  {'id':'first-page','label':'First page','caption':'you began','unlocked':bool(rows)},
  {'id':'three-day','label':'3-day streak','caption':'little constellation','unlocked':best>=3,'progress':min(best,3)},
  {'id':'seven-day','label':'7-day streak','caption':'a whole week of showing up','unlocked':best>=7,'progress':min(best,7)},
  {'id':'happy-streak','label':'Happy streak','caption':'bright language days','unlocked':happy>=3,'progress':min(happy,3)},
 ]
def current_admin(u=Depends(current_user)):
 if not u.is_admin: raise HTTPException(403,'Admin access required')
 return u

@app.get('/api/health')
def health(s=Depends(db)):
 try: s.execute(select(func.count()).select_from(User)).scalar(); return {'status':'ok','app':'BOLNA','database':'connected'}
 except Exception: raise HTTPException(503,'Database unavailable')
@app.post('/api/auth/register')
def register(x:Register,response:Response,s=Depends(db)):
 u=User(email=str(x.email).lower().strip(),name=x.name.strip(),password_hash=hash_pw(x.password),created_at=now(),is_admin=False,is_active=True); s.add(u)
 try: s.commit(); s.refresh(u)
 except IntegrityError: s.rollback(); raise HTTPException(409,'An account with this email already exists')
 set_session(response,s,u.id); return {'user':user_json(u)}
@app.post('/api/auth/login')
def login(x:Login,response:Response,s=Depends(db)):
 u=s.scalar(select(User).where(User.email==str(x.email).lower().strip()))
 if not u or not u.is_active or not verify(x.password,u.password_hash): raise HTTPException(401,'Incorrect email or password')
 set_session(response,s,u.id); return {'user':user_json(u)}
@app.post('/api/admin/login')
def admin_login(x:Login,response:Response,s=Depends(db)):
 u=s.scalar(select(User).where(User.email==str(x.email).lower().strip()))
 if not u or not u.is_admin or not u.is_active or not verify(x.password,u.password_hash): raise HTTPException(401,'Incorrect admin email or password')
 set_session(response,s,u.id); return {'user':user_json(u)}
@app.post('/api/auth/logout')
def logout(request:Request,response:Response,s=Depends(db)):
 raw=request.cookies.get(COOKIE)
 if raw: s.execute(sql_delete(Session).where(Session.token_hash==token_hash(raw))); s.commit()
 response.delete_cookie(COOKIE,path='/',secure=COOKIE_SECURE,samesite=COOKIE_SAMESITE); return {'ok':True}
@app.get('/api/me')
def me(u=Depends(current_user)): return user_json(u)
@app.get('/api/admin/stats')
def admin_stats(_:User=Depends(current_admin),s=Depends(db)):
 cutoff=now()-timedelta(days=7)
 return {
  'user_count':s.scalar(select(func.count()).select_from(User)),
  'active_users':s.scalar(select(func.count()).select_from(User).where(User.is_active==True)),
  'entry_count':s.scalar(select(func.count()).select_from(EntryModel)),
  'entries_last_7_days':s.scalar(select(func.count()).select_from(EntryModel).where(EntryModel.updated_at>=cutoff)),
  'new_users_last_7_days':s.scalar(select(func.count()).select_from(User).where(User.created_at>=cutoff)),
  'privacy':'Journal titles and content are never returned to administrators.'
 }
@app.get('/api/admin/users')
def admin_users(_:User=Depends(current_admin),s=Depends(db)):
 rows=s.execute(select(User,func.count(EntryModel.id),func.max(EntryModel.updated_at)).outerjoin(EntryModel,EntryModel.user_id==User.id).group_by(User.id).order_by(User.created_at.desc())).all()
 return [{'id':u.id,'name':u.name,'email':u.email,'created_at':u.created_at.isoformat(),'is_active':bool(u.is_active),'is_admin':bool(u.is_admin),'entry_count':count,'last_active':last.isoformat() if last else None} for u,count,last in rows]
@app.patch('/api/admin/users/{user_id}')
def update_admin_user(user_id:int,x:AdminUserUpdate,admin:User=Depends(current_admin),s=Depends(db)):
 if user_id==admin.id: raise HTTPException(400,'You cannot deactivate your own admin account')
 u=s.get(User,user_id)
 if not u: raise HTTPException(404,'User not found')
 if u.is_admin: raise HTTPException(403,'Admin accounts cannot be changed here')
 u.is_active=x.is_active; s.commit(); return {'id':u.id,'is_active':bool(u.is_active)}
@app.get('/api/summaries')
def summaries(u=Depends(current_user),s=Depends(db)):
 rows=s.scalars(select(EntryModel).where(EntryModel.user_id==u.id).order_by(EntryModel.created_at)).all(); grouped={}
 for e in rows: grouped.setdefault(e.created_at.date(),[]).append(e)
 ordered=sorted(grouped.items()); result=[]; cumulative=[]; previous={}
 for number,(day,items) in enumerate(ordered,1):
  cumulative.extend(items)
  report=daily_summary(day,items,cumulative,previous,number)
  previous=report['cumulative_scores']; result.append(report)
 return list(reversed(result))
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
 return {'entry_count':len(rows),'total_words':sum(len(e.content.split()) for e in rows),'writing_days':len(dates),'current_streak':streak,'trend':trend,'stamps':stamp_shelf(rows)}

FRONT=ROOT/'frontend'
if FRONT.exists():
 app.mount('/assets',StaticFiles(directory=FRONT),name='assets')
 @app.get('/{path:path}')
 def spa(path:str): return FileResponse(FRONT/'index.html')
