import os,sys,subprocess,time,tempfile,shutil
import httpx
from playwright.sync_api import sync_playwright
from pathlib import Path
root=Path(__file__).resolve().parents[1]
env=dict(os.environ,DATABASE_URL='sqlite:///'+tempfile.mktemp(suffix='.db'),JWT_SECRET='local-test-secret-only-12345678901234567890',SEED_PASSWORD='TestPassword123!',PYTHONPATH=str(root/'backend'),HINDSIGHT_API_KEY='',HINDSIGHT_BASE_URL='',GROQ_API_KEY='')
subprocess.run([sys.executable,'seed.py'],cwd=root/'backend',env=env,check=True)
p=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8000'],cwd=root/'backend',env=env,stdout=subprocess.DEVNULL)
f=subprocess.Popen([shutil.which('npm.cmd' if os.name == 'nt' else 'npm'),'run','preview','--','--host','127.0.0.1','--port','4173','--strictPort'],cwd=root/'frontend',stdout=subprocess.DEVNULL)
try:
 for _ in range(60):
  try:
   if httpx.get('http://127.0.0.1:8000/api/health',trust_env=False).status_code==200 and httpx.get('http://127.0.0.1:4173',trust_env=False).status_code==200:break
  except Exception:pass
  time.sleep(.25)
 else:raise RuntimeError('Servers did not start')
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,args=['--no-sandbox'])
  page=browser.new_page(viewport={'width':1440,'height':900})
  errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
  def login(email):
   page.get_by_label('Email address').fill(email);page.get_by_label('Password').fill('TestPassword123!');page.get_by_role('button',name='Sign in',exact=True).click()
  def nav(label,heading):
   page.get_by_role('button',name=label,exact=True).click();page.get_by_role('heading',name=heading,exact=True).wait_for()
  page.goto('http://127.0.0.1:4173'); page.get_by_role('heading',name='Welcome back').wait_for();print('PASS login screen')
  login('admin@example.com');page.get_by_role('heading',name='Good morning, Admin').wait_for()
  page.get_by_text('Total customers',exact=True).wait_for(); page.get_by_text('10',exact=True).first.wait_for()
  assert [m.inner_text() for m in page.locator('.metric-card strong').all()] == ['6','4','10','10']
  print('PASS admin login and dashboard totals (6, 4, 10, 10)')
  assert page.evaluate("localStorage.getItem('memora_token')") is None
  cookies=page.context.cookies()
  assert any(c['name']=='memora_session' and c['httpOnly'] and c['sameSite']=='Strict' for c in cookies)
  print('PASS browser HttpOnly session; no JWT in localStorage')
  page.get_by_text('Signed in successfully.',exact=True).wait_for()
  print('PASS sign-in toast')
  # Ensure no horizontal document overflow and navigation works at representative viewports.
  for w,h in [(768,1024),(390,844)]:
   page.set_viewport_size({'width':w,'height':h})
   page.wait_for_timeout(400)
   assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 2')
   page.get_by_role('button',name='Open navigation').click()
   nav('Customers','Customers');page.get_by_text('Rahul Sharma',exact=True).wait_for()
   assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 2')
   page.get_by_role('button',name='Open navigation').click()
   nav('Overview','Good morning, Admin')
   print(f'PASS responsive navigation and layout at {w}x{h}')
  page.set_viewport_size({'width':1440,'height':900})
  page.get_by_text('Auto-refresh 15s',exact=False).wait_for()
  with page.expect_response(lambda r: '/api/admin/analytics' in r.url and r.status==200, timeout=20000):
   page.wait_for_timeout(15500)
  print('PASS automatic dashboard refresh')

  nav('Customers','Customers');page.get_by_text('Rahul Sharma',exact=True).wait_for();print('PASS customer directory')
  nav('Memory explorer','Customer memory explorer');page.get_by_text('Rahul purchased a black denim jacket.',exact=True).first.wait_for();print('PASS Rahul memory timeline and local records'); page.screenshot(path=os.path.join(tempfile.gettempdir(),'memora-memory.png'))
  nav('Tickets','Tickets');page.get_by_text('Replacement delivery delayed',exact=True).first.wait_for();print('PASS tickets')
  nav('Orders','Orders');page.get_by_text('ORD-1024',exact=True).wait_for();print('PASS orders')
  nav('Products','Products');page.get_by_role('heading',name='Black Denim Jacket').wait_for();print('PASS product catalog')
  nav('Settings','Settings');print('PASS settings')
  page.get_by_label('Search customers, tickets, and orders').fill('Rahul');page.get_by_role('button',name='Rahul Sharma customers · CUST-1024').wait_for();page.get_by_role('button',name='Rahul Sharma customers · CUST-1024').click();print('PASS search')
  page.get_by_title('Log out').click();page.get_by_role('heading',name='Welcome back').wait_for();assert not any(c['name']=='memora_session' for c in page.context.cookies());print('PASS browser logout clears session cookie');login('rahul@example.com')
  page.get_by_role('heading',name='Live conversation').wait_for();print('PASS customer login')
  assert page.get_by_role('button',name='Overview',exact=True).count()==0;print('PASS role navigation')
  complaint='My replacement is still delayed, and I am frustrated.'
  page.get_by_label('Message to customer support').fill(complaint);page.get_by_role('button',name='Send').click()
  page.get_by_text('GROQ_API_KEY is not configured',exact=False).wait_for();page.get_by_text('Hindsight memory retrieval unavailable',exact=False).wait_for();print('PASS complaint and explicit offline service status')
  page.reload();page.get_by_text(complaint,exact=True).wait_for();print('PASS saved conversation after reload')
  page.get_by_title('Log out').click();login('admin@example.com');nav('Analytics','Analytics')
  page.get_by_text('Frustrated',exact=True).wait_for();page.locator('.sentiment-detail').get_by_text('Complaint',exact=True).wait_for();page.locator('.sentiment-detail').get_by_text('Elevated',exact=True).wait_for();print('PASS video sentiment classification'); page.screenshot(path=os.path.join(tempfile.gettempdir(),'memora-analytics.png'))
  page.get_by_title('Log out').click();page.get_by_role('button',name='New here? Create an account').click();page.get_by_label('Full name').fill('New customer');page.get_by_label('Email address').fill('new@example.test');page.get_by_label('Password').fill('TestPassword123!');page.get_by_role('button',name='Create account',exact=True).click();page.get_by_role('heading',name='Live conversation').wait_for();print('PASS registration')
  assert not errors,errors;print('PASS no uncaught browser runtime errors')
  browser.close()
finally:
 p.terminate();f.terminate();p.wait();f.wait()
