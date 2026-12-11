import json, os, sys, time, re, subprocess, tempfile, base64
sys.path.insert(0, r'D:\AI-Motion-Studio-V2\tools')
from chrome_run import DevTools

base='http://127.0.0.1:8392'
out = r'D:\AI-Motion-Studio-V2\docs\qa\stage-ab-path-audit\20261205-112500'
shots = os.path.join(out,'BROWSER_EVIDENCE')
chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
profile = tempfile.mkdtemp(prefix='qa-ab-')
proc = subprocess.Popen([chrome,'--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check','--remote-debugging-port=0',f'--user-data-dir={profile}','about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
endpoint=None
started=time.time()
while time.time()-started < 30:
    line = proc.stderr.readline()
    if not line and proc.poll() is not None: break
    m=re.search(r'DevTools listening on (ws://\S+)', line or '')
    if m: endpoint=m.group(1); break
assert endpoint, 'no endpoint'
tools=DevTools(endpoint)
target = tools.call('Target.createTarget', {'url':'about:blank'})['targetId']
session = tools.call('Target.attachToTarget', {'targetId':target,'flatten':True})['sessionId']
call = lambda method, params=None: tools.call(method, params, session)
call('Runtime.enable'); call('Page.enable'); call('Log.enable')
console=[]; page_errors=[]; requests=[]; failed=[]
# capture console/page errors
def drain():
    while tools.events:
        ev = tools.events.pop(0)
        m=ev.get('method',''); p=ev.get('params',{})
        if m=='Runtime.exceptionThrown':
            page_errors.append(str(p.get('exceptionDetails',{}))[:500])
        elif m=='Log.entryAdded':
            e=p.get('entry',{}); 
            if e.get('level') in ('error','warning'): console.append({'level':e.get('level'),'text':str(e.get('text',''))[:500],'source':e.get('source')})
        elif m=='Network.requestWillBeSent':
            r=p.get('request',{}); requests.append({'url':r.get('url','')[:300],'method':r.get('method')})
        elif m=='Network.loadingFailed':
            failed.append({'url':str(p.get('errorText'))[:200],'type':p.get('type')})

call('Network.enable')

def nav(url):
    console.clear(); page_errors.clear(); requests.clear(); failed.clear(); tools.events.clear()
    call('Page.navigate', {'url':url})
    time.sleep(3)
    drain()

def shot(name, w=1400,h=900):
    call('Emulation.setDeviceMetricsOverride', {'width':w,'height':h,'deviceScaleFactor':1,'mobile':False})
    time.sleep(0.3)
    data = call('Page.captureScreenshot', {'format':'png'})
    path=os.path.join(shots,name)
    with open(path,'wb') as f: f.write(base64.b64decode(data['data']))
    return name

def eval_js(expr):
    r=call('Runtime.evaluate', {'expression':expr,'returnByValue':True,'awaitPromise':True})
    if 'exceptionDetails' in r: return {'__error': str(r['exceptionDetails'])[:300]}
    return r.get('result',{}).get('value')

results=[]
# page checks
for name,url in [('library', base+'/v2/library.html'), ('builder', base+'/v2/builder.html'), ('scene', base+'/v2/scene.html')]:
    nav(url)
    drain(); time.sleep(1); drain()
    title=eval_js('document.title')
    ready=eval_js('document.readyState')
    body=eval_js('document.body && document.body.innerText.slice(0,200)')
    shot(f'{name}_loaded.png')
    results.append({'page':name,'url':url,'title':title,'readyState':ready,'bodySnippet':body,'consoleErrors':[c for c in console if c.get('level')=='error'],'pageErrors':page_errors[:10],'failedRequests':failed[:10],'screenshot':f'{name}_loaded.png'})

# Library interaction: select first character/action and play/pause/restart if controls exist
nav(base+'/v2/library.html')
drain(); time.sleep(2); drain()
lib_info = eval_js("""(() => {
  const chars=[...document.querySelectorAll('[data-id], .char-card, .character-card, option')].map(e=>({tag:e.tagName,id:e.dataset?.id||e.value||'',text:(e.innerText||e.textContent||'').trim().slice(0,40)})).slice(0,15);
  const btns=[...document.querySelectorAll('button')].map(b=>({text:b.innerText.trim().slice(0,40),id:b.id,disabled:b.disabled,visible:getComputedStyle(b).display!=='none'})).filter(b=>b.visible).slice(0,30);
  const selects=[...document.querySelectorAll('select')].map(s=>({id:s.id,name:s.name,options:[...s.options].slice(0,10).map(o=>({v:o.value,t:o.text.slice(0,40)}))}));
  return {chars,btns,selects,url:location.href};
})()""")
shot('library_after_load.png')
# try to click a character card
click_char = eval_js("""(() => {
  const el = document.querySelector('[data-char-id], .char-card, .character-card, .lib-item');
  if(!el) return {clicked:false, reason:'no char card selector'};
  el.click(); return {clicked:true, text:(el.innerText||'').trim().slice(0,60), id:el.dataset?.charId||el.dataset?.id||el.id||''};
})()""")
time.sleep(1); drain()
# try select wave/nod action and play
action_sel = eval_js("""(() => {
  const sel = document.querySelector('#actionSelect, select[name=action], [data-role=action]');
  if(!sel) return {found:false};
  const opts=[...sel.options].map(o=>o.value);
  const pick = opts.find(v=>v==='wave') || opts.find(v=>v==='nod') || opts[1] || opts[0];
  sel.value=pick; sel.dispatchEvent(new Event('change',{bubbles:true}));
  return {found:true, picked:pick, options:opts.slice(0,15)};
})()""")
time.sleep(1); drain()
play_res = eval_js("""(() => {
  const btn=[...document.querySelectorAll('button')].find(b=>/play/i.test(b.innerText||b.textContent||'') && !/pause/i.test(b.innerText||''));
  if(btn){ btn.click(); return {clicked:true, text:btn.innerText.trim()}; }
  return {clicked:false, buttons:[...document.querySelectorAll('button')].map(b=>b.innerText.trim()).slice(0,20)};
})()""")
time.sleep(2); drain()
shot('library_play.png')
# sample motion by reading transform/position twice
motion1 = eval_js("""(() => {
  const svg = document.querySelector('svg');
  const g = svg && (svg.querySelector('#rig, g[id*=rig], g'));
  const rect = g ? g.getBoundingClientRect() : null;
  return {hasSvg:!!svg, hasG:!!g, rect: rect?{x:rect.x,y:rect.y,w:rect.width,h:rect.height}:null, svgHtmlLen: svg?svg.outerHTML.length:0};
})()""")
time.sleep(1.5)
motion2 = eval_js("""(() => {
  const svg = document.querySelector('svg');
  const g = svg && (svg.querySelector('#rig, g[id*=rig], g'));
  const rect = g ? g.getBoundingClientRect() : null;
  const moving = window.__libPreviewPlaying ?? window.__previewPlaying ?? null;
  return {rect: rect?{x:rect.x,y:rect.y,w:rect.width,h:rect.height}:null, playingFlag:moving};
})()""")
pause_res = eval_js("""(() => { const btn=[...document.querySelectorAll('button')].find(b=>/pause|stop/i.test(b.innerText||'')); if(btn){btn.click(); return {clicked:true,text:btn.innerText.trim()};} return {clicked:false}; })()""")
time.sleep(0.5)
restart_res = eval_js("""(() => { const btn=[...document.querySelectorAll('button')].find(b=>/restart|reset|replay/i.test(b.innerText||'')); if(btn){btn.click(); return {clicked:true,text:btn.innerText.trim()};} return {clicked:false}; })()""")
shot('library_after_controls.png')

lib_test = {'info':lib_info,'clickChar':click_char,'action':action_sel,'play':play_res,'motion1':motion1,'motion2':motion2,'pause':pause_res,'restart':restart_res,'consoleErrors':[c for c in console if c.get('level')=='error'],'pageErrors':page_errors[:10]}

# Builder smoke
nav(base+'/v2/builder.html'); drain(); time.sleep(2); drain()
builder_info = eval_js("""(() => {
  const btns=[...document.querySelectorAll('button')].map(b=>b.innerText.trim().slice(0,40)).filter(Boolean).slice(0,30);
  const selects=[...document.querySelectorAll('select')].map(s=>({id:s.id, n:s.options.length}));
  const svg=!!document.querySelector('svg');
  return {btns,selects,hasSvg:svg, ready:!!window.__builderReady || !!window.__m5Ready, title:document.title};
})()""")
shot('builder_loaded.png')
# try pick profile and play
builder_play = eval_js("""(() => {
  const sel = document.querySelector('select'); if(sel && sel.options.length>1){ sel.selectedIndex=1; sel.dispatchEvent(new Event('change',{bubbles:true})); }
  const btn=[...document.querySelectorAll('button')].find(b=>/^play$/i.test(b.innerText.trim())||/preview/i.test(b.innerText.trim()));
  if(btn){ btn.click(); return {clicked:true,text:btn.innerText.trim(), selected: sel?sel.value:null}; }
  return {clicked:false, buttons:[...document.querySelectorAll('button')].map(b=>b.innerText.trim()).slice(0,20)};
})()""")
time.sleep(2); drain(); shot('builder_play.png')
builder_motion1 = eval_js("(() => { const g=document.querySelector('svg g'); const r=g?g.getBoundingClientRect():null; return r?{x:r.x,y:r.y,w:r.width,h:r.height}:null; })()")
time.sleep(1.5)
builder_motion2 = eval_js("(() => { const g=document.querySelector('svg g'); const r=g?g.getBoundingClientRect():null; return r?{x:r.x,y:r.y,w:r.width,h:r.height}:null; })()")
builder_pause = eval_js("(() => { const b=[...document.querySelectorAll('button')].find(x=>/pause|stop/i.test(x.innerText)); if(b){b.click(); return {clicked:true,text:b.innerText.trim()};} return {clicked:false}; })()")
builder_test = {'info':builder_info,'play':builder_play,'motion1':builder_motion1,'motion2':builder_motion2,'pause':builder_pause,'consoleErrors':[c for c in console if c.get('level')=='error'],'pageErrors':page_errors[:10]}

# Scene smoke
nav(base+'/v2/scene.html'); drain(); time.sleep(2); drain()
scene_info = eval_js("""(() => {
  const btns=[...document.querySelectorAll('button')].map(b=>b.innerText.trim().slice(0,40)).filter(Boolean).slice(0,40);
  const selects=[...document.querySelectorAll('select')].map(s=>({id:s.id,name:s.name,n:s.options.length}));
  return {btns,selects,hasSvg:!!document.querySelector('svg'),title:document.title,ready:document.readyState};
})()""")
shot('scene_loaded.png')
scene_play = eval_js("""(() => {
  const btn=[...document.querySelectorAll('button')].find(b=>/play/i.test(b.innerText)&&!/pause/i.test(b.innerText));
  if(btn){ btn.click(); return {clicked:true,text:btn.innerText.trim()}; }
  return {clicked:false, buttons:[...document.querySelectorAll('button')].map(b=>b.innerText.trim()).slice(0,25)};
})()""")
time.sleep(2); drain(); shot('scene_play.png')
scene_motion1 = eval_js("(() => { const g=document.querySelector('svg g'); const r=g?g.getBoundingClientRect():null; return r?{x:r.x,y:r.y,w:r.width,h:r.height}:null; })()")
time.sleep(1.5)
scene_motion2 = eval_js("(() => { const g=document.querySelector('svg g'); const r=g?g.getBoundingClientRect():null; return r?{x:r.x,y:r.y,w:r.width,h:r.height}:null; })()")
scene_pause = eval_js("(() => { const b=[...document.querySelectorAll('button')].find(x=>/pause|stop/i.test(x.innerText)); if(b){b.click(); return {clicked:true,text:b.innerText.trim()};} return {clicked:false}; })()")
scene_restart = eval_js("(() => { const b=[...document.querySelectorAll('button')].find(x=>/restart|reset/i.test(x.innerText)); if(b){b.click(); return {clicked:true,text:b.innerText.trim()};} return {clicked:false}; })()")
scene_test = {'info':scene_info,'play':scene_play,'motion1':scene_motion1,'motion2':scene_motion2,'pause':scene_pause,'restart':scene_restart,'consoleErrors':[c for c in console if c.get('level')=='error'],'pageErrors':page_errors[:10]}

out_obj = {'base':base,'pages':results,'library':lib_test,'builder':builder_test,'scene':scene_test,'note':'Network domain was enabled but this script only captured request/failed event lists opportunistically; not a full HAR. Console errors captured from Runtime/Log domains.'}
with open(os.path.join(out,'WEB_SMOKE_TEST.json'),'w',encoding='utf-8') as f: json.dump(out_obj,f,ensure_ascii=False,indent=2)
print('ok')
# cleanup
try: call('Browser.close')
except: pass
proc.terminate()
try: proc.wait(timeout=3)
except: pass
