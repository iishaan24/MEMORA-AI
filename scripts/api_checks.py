import os,tempfile, time
from types import SimpleNamespace
from unittest.mock import patch
os.environ['DATABASE_URL']='sqlite:///'+tempfile.mktemp(suffix='.db')
os.environ['JWT_SECRET']='local-test-secret-012345678901234567890123'
os.environ.pop('HINDSIGHT_API_KEY',None); os.environ.pop('HINDSIGHT_BASE_URL',None); os.environ.pop('GROQ_API_KEY',None)
from app.main import app
from app.db import Session,Customer,Order,Stock,Ticket,Message,Action
from app import memory,agent,tools
from fastapi.testclient import TestClient
import bcrypt,jwt
c=TestClient(app,raise_server_exceptions=False)
pw='TestPassword123!'
hashed=bcrypt.hashpw(pw.encode(),bcrypt.gensalt()).decode()
with Session() as s:
 for id,role in [('A','customer'),('B','customer'),('ADMIN','admin')]:
  s.add(Customer(id=id,name=id,email=id.lower()+'@example.test',password_hash=hashed,role=role,bank_id='bank_'+id))
 s.add_all([Order(id=1,customer_id='A',product='Jacket',size='L',status='delivered'),Order(id=2,customer_id='B',product='Dress',size='M',status='shipped'),Stock(product='Jacket',size='XL',quantity=2),Stock(product='Jacket',size='M',quantity=2),Ticket(id=1,customer_id='A',issue='Size'),Ticket(id=2,customer_id='B',issue='Shipping')]);s.commit()
counts={'PASS':0,'FAIL':0}
def check(name,condition,details=''):
 k='PASS' if condition else 'FAIL'; counts[k]+=1; print(k,name,details,flush=True)
def login(email,pw=pw):return c.post('/api/auth/login',json={'email':email,'password':pw})
a=login('a@example.test'); b=login('b@example.test'); admin=login('admin@example.test')
check('API login valid (all 3 roles/accounts)',all(r.status_code==200 and 'token' in r.json() for r in (a,b,admin)))
ha,hb,hm=[{'Authorization':'Bearer '+r.json()['token']} for r in (a,b,admin)]
check('Login invalid password',login('a@example.test','wrong').status_code==401)
check('Auth me',c.get('/api/auth/me',headers=ha).json()=={'id':'A','name':'A','role':'customer'})
check('Unauthenticated protected API',c.get('/api/orders').status_code in (401,403))
check('Invalid JWT',c.get('/api/orders',headers={'Authorization':'Bearer invalid'}).status_code==401)
expired=jwt.encode({'sub':'A','exp':int(time.time())-10},os.environ['JWT_SECRET'],algorithm='HS256')
check('Expired JWT',c.get('/api/orders',headers={'Authorization':'Bearer '+expired}).status_code==401)
check('Customer order isolation', [x['id'] for x in c.get('/api/orders',headers=ha).json()]==['1'] and [x['id'] for x in c.get('/api/orders',headers=hb).json()]==['2'])
check('Customer ticket isolation', [x['id'] for x in c.get('/api/tickets',headers=ha).json()]==['1'])
check('Admin overview authorized',c.get('/api/admin/overview',headers=hm).status_code==200)
check('Admin overview customer forbidden',c.get('/api/admin/overview',headers=ha).status_code==403)
check('Cross-customer memory forbidden',c.get('/api/customers/B/memory',headers=ha).status_code==403)
check('Invalid chat payload',c.post('/api/chat',headers=ha,json={'message':''}).status_code==422)
with patch.object(memory,'create_bank') as cb:
 r=c.post('/api/auth/register',json={'email':'new@example.test','name':'New','password':pw})
 check('Register with mocked Hindsight',r.status_code==201 and cb.call_count==1)
 check('Duplicate registration',c.post('/api/auth/register',json={'email':'new@example.test','name':'New','password':pw}).status_code==409)
with Session() as s:
 t=tools.create_ticket(s,'A','exchange',1); check('Ticket creation',t['customer_id']=='A')
 check('Ticket escalation',tools.escalate(s,'A',int(t['id']))['status']=='Escalated')
 ex=tools.request_exchange(s,'A',1,'XL');check('Exchange stock eligibility & pending',ex['eligible'] and ex['status']=='awaiting_confirmation')
 check('Undelivered order exchange denied',not tools.request_exchange(s,'B',2,'XL')['eligible'])
 try: tools.create_ticket(s,'B','invalid',1); rejected=False
 except ValueError: rejected=True
 check('Cross-customer ticket creation denied',rejected)
 try:tools.escalate(s,'B',int(t['id'])); rejected=False
 except ValueError:rejected=True
 check('Cross-customer escalation denied',rejected)
aid=ex['action_id']
with patch.object(memory,'retain') as retain:
 check('Cross-customer confirmation denied',c.post(f'/api/actions/{aid}/confirm',headers=hb).status_code==404)
 check('Confirm exchange (mock memory)',c.post(f'/api/actions/{aid}/confirm',headers=ha).json().get('status')=='exchange_requested' and retain.call_count==1)
 check('Duplicate confirmation denied',c.post(f'/api/actions/{aid}/confirm',headers=ha).status_code==404)
with patch.object(memory,'recall',return_value=['Prefers XL']) as recall,patch.object(memory,'reflect',return_value='Summary') as reflect:
 r=c.get('/api/customers/A/memory',headers=hm)
 check('Admin memory lookup (mock provider)',r.json()=={'memories':['Prefers XL'],'summary':'Summary'} and recall.call_args.args[0]=='bank_A')
with patch.object(memory,'recall',return_value=['Prefers XL']),patch.object(memory,'retain') as retain,patch.object(agent,'_llm',side_effect=[SimpleNamespace(tool_calls=None,content='Hello'),SimpleNamespace(content='{"sentiment":"Neutral"}')]):
 r=c.post('/api/chat',headers=ha,json={'message':'Hello'})
 check('Chat and mood (mock providers)',r.status_code==200 and r.json().get('reply')=='Hello' and r.json().get('sentiment')=='Neutral' and retain.call_count==1)
 check('Chat history persisted',len(c.get('/api/messages',headers=ha).json())==2 and len(c.get('/api/messages',headers=hb).json())==0)
 check('Frontend chat fields',{'answer','memory_retrieved','conversation_id'}.issubset(r.json()),'actual='+str(list(r.json())))
# current API vs frontend contract 
check('Frontend login fields',{'access_token','customer'}.issubset(a.json()),'actual='+str(list(a.json())))
for path in ['/api/admin/analytics','/api/customers','/api/products','/api/admin/sentiment','/api/search?q=A','/api/customers/A/timeline']:
 r=c.get(path,headers=hm);check('Frontend route '+path,r.status_code==200,'HTTP '+str(r.status_code))
r=c.get('/api/orders',headers=ha);check('Frontend order fields',all('order_total' in row and 'external_id' in row for row in r.json()),'actual='+str(list(r.json()[0])))
r=c.get('/api/tickets',headers=ha);check('Frontend ticket fields',all('updated_at' in row and 'subject' in row for row in r.json()),'actual='+str(list(r.json()[0])))
r=c.options('/api/auth/login',headers={'Origin':'http://localhost:5173','Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'content-type'})
check('Browser CORS preflight',r.status_code in (200,204) and r.headers.get('access-control-allow-origin') in ('*','http://localhost:5173'),'HTTP '+str(r.status_code))
r=c.post('/api/auth/register',json={'email':'nomemory@example.test','name':'No memory','password':pw});check('Registration without cloud credentials handles gracefully',r.status_code<500,'HTTP '+str(r.status_code))
r=c.post('/api/chat',headers=ha,json={'message':'Help'});check('Chat without cloud credentials handles gracefully',r.status_code<500,'HTTP '+str(r.status_code))
r=c.get('/api/customers/A/memory',headers=ha);check('Memory without cloud credentials handles gracefully',r.status_code<500,'HTTP '+str(r.status_code))
# verify failed memory write after exchange confirmation commits state
# Use a distinct size: the previously confirmed XL exchange is now deduplicated.
with Session() as s: pending=tools.request_exchange(s,'A',1,'M')['action_id']
r=c.post(f'/api/actions/{pending}/confirm',headers=ha)
check('Exchange confirmation without cloud credentials consistent',r.status_code<500,'HTTP '+str(r.status_code)+'; persisted '+str([x['status'] for x in c.get('/api/actions',headers=ha).json() if x['id']==str(pending)]))
print('TOTALS',counts); raise SystemExit(bool(counts['FAIL']))
