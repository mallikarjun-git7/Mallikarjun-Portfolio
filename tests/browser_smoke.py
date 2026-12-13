"""Browser checks using a local server; --bridge for restricted browser networking.
Run: python tests/browser_smoke.py --bridge (requires Python Playwright and Chromium).
Bridge forwards app API fetches to real local HTTP; GitHub and successful email are mocked.
"""
import json, sys, urllib.request, urllib.error, os, subprocess, time
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:4187'
server=subprocess.Popen(['node','server/index.js'],cwd=ROOT,env={**os.environ,'PORT':'4187','GEMINI_API_KEY':'','RESEND_API_KEY':'','SITE_URL':''},stdout=subprocess.DEVNULL)
count=0
def check(name):
 global count; count+=1; print('PASS',name,flush=True)
def request(path,body=None,method=None,headers=None):
 req=urllib.request.Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,method=method,headers={'Content-Type':'application/json',**(headers or {})})
 try: r=urllib.request.urlopen(req,timeout=5)
 except urllib.error.HTTPError as e: r=e
 with r: return r.status,r.read(),r.headers
try:
 for i in range(30):
  try: request('/'); break
  except OSError: time.sleep(.1)
 for path in ['/','/favicon.svg','/privacy.html','/robots.txt','/Mallikarjun_Resume.pdf']:
  code,body,headers=request(path); assert code==200 and body
  if path.endswith('.pdf'): assert body.startswith(b'%PDF') and headers['Content-Type']=='application/pdf' and body==(ROOT/'public/Mallikarjun_Resume.pdf').read_bytes()
 check('Five local asset URLs including actual PDF')
 assert request('/api/contact',method='GET')[0]==405
 assert request('/api/contact',{'name':'x'})[0]==400
 assert request('/api/contact',{'name':'Test','email':'test@example.com','subject':'Interview','message':'Please contact me.'})[0]==503
 assert request('/api/assistant',{'question':'FlowRelay'})[0]==200
 assert request('/api/assistant',{'question':'Skills'},headers={'Origin':'https://untrusted.example'})[0]==403
 check('Actual HTTP API methods, validation, fallback, origin protection')
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
  page=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce')
  errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
  state={'github_fail':True,'email_success':False}
  def bridge(source,url,opts):
   if url.startswith('https://api.github.com/'):
    if state['github_fail']: return {'status':503,'data':{}}
    return {'status':200,'data':[{'stargazers_count':2,'language':'Java'}] if '/repos?' in url else {'public_repos':4}}
   if url=='/api/contact' and state['email_success']: return {'status':200,'data':{'ok':True}}
   code,body,_=request(url,json.loads(opts.get('body','{}'))); return {'status':code,'data':json.loads(body)}
  def route(r):
   url=r.request.url
   if url.startswith('https://api.github.com/') or url.endswith('/api/contact') and state['email_success']:
    result=bridge(None,url if 'github.com' in url else '/api/contact',{})
    r.fulfill(status=result['status'],json=result['data'])
   else:r.continue_()
  def load(pg):
   if '--bridge' in sys.argv:
    pg.expose_binding('testFetch',bridge)
    html=(ROOT/'dist/index.html').read_text(); html=html.replace('<head>','<head><script>window.fetch=async (url,opts={})=>{const r=await window.testFetch(url,{body:opts.body||"{}"});return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>r.data};};</script>',1)
    pg.set_content(html,wait_until='domcontentloaded')
   else:
    pg.route('**/*',route); pg.goto(BASE)
  load(page)
  expect(page.locator('h1')).to_contain_text('Engineering'); check('Desktop React render')
  # All fragment targets and external hrefs, no placeholders.
  for a in page.locator('a').all():
   href=a.get_attribute('href'); assert href and href!='#',href
   if href.startswith('#'): assert page.locator(href).count()==1,href
   if href.startswith('https:'): assert a.get_attribute('target')=='_blank' and 'noopener' in a.get_attribute('rel')
  check('All initial internal anchor targets and external link attributes')
  page.get_by_role('link',name='Explore my work').click(); expect(page.locator('#work')).to_be_visible(); check('Hero navigation')
  for name,n in [('Backend',1),('Full stack',2),('AI',2),('All projects',4)]:
   page.get_by_role('button',name=name,exact=True).click(); expect(page.locator('.project')).to_have_count(n)
  check('All four project filters')
  for i in range(4):
   page.get_by_role('button',name='Case study').nth(i).click(); expect(page.locator('dialog')).to_be_visible()
   if i%2: page.keyboard.press('Escape')
   else: page.get_by_role('button',name='Close case study').click()
   expect(page.locator('dialog')).to_have_count(0)
  check('All four project dialogs and close mechanisms')
  page.get_by_role('button',name='Switch to dark theme').click(); expect(page.locator('html')).to_have_attribute('data-theme','dark'); page.get_by_role('button',name='Switch to light theme').click(); check('Theme switch both directions')
  page.get_by_role('button',name='Recruiter mode').click(); expect(page.locator('.app')).to_have_class('app recruiter'); expect(page.locator('#activity')).to_have_count(0); page.get_by_role('button',name='Full portfolio').click(); expect(page.locator('#activity')).to_have_count(1); check('Recruiter mode and restoration')
  for cmd in ['help','skills','projects']:
   page.locator('.terminal-shortcuts').get_by_role('button',name=cmd,exact=True).click()
  page.get_by_role('textbox',name='Terminal command').fill('unknown'); page.get_by_role('button',name='Run terminal command').click(); expect(page.locator('.terminal-output')).to_contain_text('Unknown command'); page.get_by_role('textbox',name='Terminal command').fill('contact'); page.get_by_role('textbox',name='Terminal command').press('Enter'); expect(page.locator('.terminal-output')).to_contain_text('LinkedIn:'); page.locator('.terminal-shortcuts').get_by_role('button',name='clear').click(); expect(page.locator('.terminal-output')).to_have_text(''); check('Terminal shortcuts, custom commands, Enter and clear')
  page.get_by_role('button',name='Load activity').click(); expect(page.locator('.activity')).to_contain_text('GitHub is unavailable'); expect(page.get_by_role('link',name='Open GitHub profile')).to_be_visible(); state['github_fail']=False; page.get_by_role('button',name='Load activity').click(); expect(page.locator('.activity')).to_contain_text('Live data'); page.get_by_role('button',name='Refresh activity').click(); expect(page.locator('.activity')).to_contain_text('Live data'); check('GitHub error, retry, refresh (mock provider)')
  page.get_by_role('button',name='Ask about my work').click(); page.locator('.prompts').get_by_role('button',name='FlowRelay').click(); expect(page.locator('.messages')).to_contain_text('Durable background'); page.get_by_role('textbox',name='Question').fill('education'); page.get_by_role('button',name='Send question').click(); expect(page.locator('.messages')).to_contain_text('MVJ College'); page.get_by_role('button',name='Close assistant',exact=True).first.click(); expect(page.locator('#assistant-panel')).to_have_count(0); check('Assistant prompts, question submission, FAQ and close')
  f=page.locator('.contact-form'); f.get_by_role('button',name='Send message').click(); assert not f.evaluate('(e)=>e.checkValidity()');
  for field,value in [('Your name','Recruiter'),('Email','r@example.com'),('Subject','Interview'),('Message','Please share your availability.')]: f.get_by_label(field,exact=True).fill(value)
  f.get_by_role('button',name='Send message').click(); expect(f).to_contain_text('Email delivery is not configured'); expect(f.get_by_role('button',name='Copy message')).to_be_visible(); expect(f.get_by_role('link',name='Open LinkedIn')).to_be_visible(); assert f.get_by_label('Message',exact=True).input_value()=='Please share your availability.'
  page.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.copied=t}}})"); f.get_by_role('button',name='Copy message').click(); expect(f).to_contain_text('Message copied'); assert 'Please share' in page.evaluate('window.copied'); state['email_success']=True; f.get_by_role('button',name='Send message').click(); expect(f).to_contain_text('Message accepted'); expect(f.get_by_label('Message',exact=True)).to_have_value(''); check('Contact validation, real unconfigured API, retained fields, copy fallback, mocked success')
  assert page.get_by_role('link',name='Download resume').get_attribute('download').endswith('.pdf'); assert page.get_by_role('link',name='View resume').get_attribute('target')=='_blank'; check('Resume view, download and HTTP PDF checked')
  page.screenshot(path=str(ROOT/'desktop-test.png'))
  mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce'); mobile.on('pageerror',lambda e:errors.append(str(e))); load(mobile); mobile.get_by_role('button',name='Toggle menu').click(); expect(mobile.get_by_role('navigation',name='Primary')).to_be_visible(); mobile.get_by_role('navigation',name='Primary').get_by_role('link',name='Skills').click(); expect(mobile.get_by_role('button',name='Toggle menu')).to_have_attribute('aria-expanded','false'); assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth+1'); mobile.screenshot(path=str(ROOT/'mobile-test.png')); check('Mobile navigation and width')
  assert not errors,errors; check('No uncaught browser JavaScript errors'); browser.close()
 print(f'{count} check groups passed.')
finally:
 server.terminate(); server.wait(timeout=5)
