import json, os, sys, time, re, subprocess, tempfile, base64, hashlib
sys.path.insert(0, r'D:\AI-Motion-Studio-V2\tools')
from chrome_run import DevTools

base='http://127.0.0.1:8392'
run=r'D:\AI-Motion-Studio-V2\docs\qa\stage-ab-path-audit\20261205-121500-supplement'
shots=os.path.join(run,'BROWSER_EVIDENCE')
chrome=r'C:\Program Files\Google\Chrome\Application\chrome.exe'
profile=tempfile.mkdtemp(prefix='qa-ab-supp-')
proc=subprocess.Popen([chrome,'--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check','--remote-debugging-port=0',f'--user-data-dir={profile}','about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
endpoint=None
started=time.time()
while time.time()-started<30:
    line=proc.stderr.readline()
    if not line and proc.poll() is not None: break
    m=re.search(r'DevTools listening on (ws://\S+)', line or '')
    if m: endpoint=m.group(1); break
assert endpoint,'no endpoint'
tools=DevTools(endpoint)
target=tools.call('Target.createTarget',{'url':'about:blank'})['targetId']
session=tools.call('Target.attachToTarget',{'targetId':target,'flatten':True})['sessionId']
call=lambda method,params=None: tools.call(method,params,session)
call('Runtime.enable'); call('Page.enable'); call('Log.enable'); call('Network.enable')

state={'console':[], 'pageErrors':[], 'requests':[], 'responses':[], 'failed':[]}

def drain():
    # also pull console messages by collecting events already queued
    while tools.events:
        ev=tools.events.pop(0)
        m=ev.get('method',''); p=ev.get('params',{})
        if m=='Runtime.exceptionThrown':
            state['pageErrors'].append(str(p.get('exceptionDetails',{}))[:800])
        elif m=='Log.entryAdded':
            e=p.get('entry',{})
            state['console'].append({'level':e.get('level'),'text':str(e.get('text',''))[:800],'source':e.get('source'),'url':str(e.get('url',''))[:300]})
        elif m=='Network.requestWillBeSent':
            r=p.get('request',{})
            state['requests'].append({'url':r.get('url','')[:500],'method':r.get('method'),'type':p.get('type')})
        elif m=='Network.responseReceived':
            r=p.get('response',{})
            state['responses'].append({'url':r.get('url','')[:500],'status':r.get('status'),'mime':r.get('mimeType','')[:80],'type':p.get('type')})
        elif m=='Network.loadingFailed':
            state['failed'].append({'errorText':p.get('errorText'),'type':p.get('type'),'blockedReason':p.get('blockedReason')})

def reset_logs():
    for k in state: state[k].clear()
    tools.events.clear()

def nav(url):
    reset_logs()
    call('Page.navigate',{'url':url})
    time.sleep(3)
    drain(); time.sleep(1); drain()

def shot(name, w=1400,h=900):
    call('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':1,'mobile':False})
    time.sleep(0.2)
    data=call('Page.captureScreenshot',{'format':'png'})
    path=os.path.join(shots,name)
    with open(path,'wb') as f: f.write(base64.b64decode(data['data']))
    h=hashlib.sha256(open(path,'rb').read()).hexdigest()
    return {'file':name,'sha256':h}

def js(expr):
    r=call('Runtime.evaluate',{'expression':expr,'returnByValue':True,'awaitPromise':True})
    if 'exceptionDetails' in r: return {'__error':str(r['exceptionDetails'].get('text',''))[:400], '__detail':str(r['exceptionDetails'])[:600]}
    return r.get('result',{}).get('value')

def wait(ms): time.sleep(ms/1000.0)

report={'pages':{}}

# ---------- LIBRARY ----------
nav(base+'/v2/library.html')
# inspect actual controls
lib_inspect = js("""(() => {
  const btns=[...document.querySelectorAll('button')].map((b,i)=>({i,text:(b.innerText||'').trim().slice(0,80),id:b.id||null,cls:(b.className||'').toString().slice(0,80),disabled:!!b.disabled,aria:b.getAttribute('aria-label')||null})).filter(b=>b.text||b.id||b.aria);
  const selects=[...document.querySelectorAll('select')].map(s=>({id:s.id,name:s.name||null,n:s.options.length,opts:[...s.options].slice(0,12).map(o=>({v:o.value,t:o.text.slice(0,50)}))}));
  const cards=[...document.querySelectorAll('.char-card,.character-card,.lib-item,[data-char-id],[data-id]')].slice(0,8).map(e=>({tag:e.tagName,id:e.id||null,cls:(e.className||'').toString().slice(0,80),dataId:e.dataset?.id||e.dataset?.charId||null,text:(e.innerText||'').trim().slice(0,60)}));
  const clickable=[...document.querySelectorAll('[onclick],[role=button],.action-btn,.action-card,.preview-action')].slice(0,20).map(e=>({tag:e.tagName,text:(e.innerText||'').trim().slice(0,50),id:e.id||null,cls:(e.className||'').toString().slice(0,80),data:e.dataset?Object.assign({},e.dataset):null}));
  return {title:document.title,url:location.href,btns:btns.slice(0,60),selects,cards,clickable};
})()""")
# pick a specific human character card by clicking one with text containing 'Default' or first
pick = js("""(() => {
  const cards=[...document.querySelectorAll('button,div,article')].filter(e=>/Default \(plain adult\)/.test((e.innerText||'')));
  // prefer a card-like button
  const card = cards.find(e=>e.tagName==='BUTTON' && (e.innerText||'').includes('default')) || cards[0];
  if(card){ card.click(); return {clicked:true, tag:card.tagName, text:(card.innerText||'').trim().slice(0,80)}; }
  return {clicked:false};
})()""")
wait(1000); drain()
# find action control actual - look for action buttons/select by text wave/nod
lib_action_scan = js("""(() => {
  const all=[...document.querySelectorAll('button,[role=button],select,input')];
  const actionBtns=all.filter(e=>/wave|nod|walk|idle|point|speak|clap|bow/i.test((e.innerText||e.value||e.getAttribute('aria-label')||''))).map(e=>({tag:e.tagName,text:(e.innerText||e.value||'').trim().slice(0,50),id:e.id||null,cls:(e.className||'').toString().slice(0,80),disabled:!!e.disabled}));
  const selects=[...document.querySelectorAll('select')].map(s=>({id:s.id,opts:[...s.options].map(o=>o.value).slice(0,30)}));
  return {actionBtns:actionBtns.slice(0,40),selects};
})()""")
# try to click wave action button
before = shot('library_before.png')
state_before = js("""(() => {
  const svg=document.querySelector('svg'); if(!svg) return {hasSvg:false};
  const g=svg.querySelector('g'); const r=g?g.getBoundingClientRect():null;
  // capture a few key element transforms
  const parts=[...svg.querySelectorAll('[id]')].slice(0,30).map(e=>({id:e.id, t:e.getAttribute('transform')||'', d: (e.getAttribute('d')||'').slice(0,40)}));
  return {hasSvg:true, gRect:r?{x:r.x,y:r.y,w:r.width,h:r.height}:null, parts:parts.slice(0,20), outerLen:svg.outerHTML.length};
})()""")
click_action = js("""(() => {
  const btns=[...document.querySelectorAll('button,[role=button]')];
  const wave = btns.find(b=>/\bwave\b/i.test((b.innerText||'').trim())) || btns.find(b=>/\bwave\b/i.test((b.getAttribute('aria-label')||'')));
  if(wave){ wave.click(); return {clicked:true, text:(wave.innerText||'').trim().slice(0,60), id:wave.id||null}; }
  // maybe action items in list
  const any = btns.find(b=>/\bnod\b/i.test((b.innerText||'').trim()));
  if(any){ any.click(); return {clicked:true, text:(any.innerText||'').trim().slice(0,60), id:any.id||null, fallback:'nod'}; }
  return {clicked:false, candidates:btns.map(b=>(b.innerText||'').trim().slice(0,30)).filter(Boolean).slice(0,40)};
})()""")
wait(500)
during = shot('library_during.png')
state_during = js("""(() => {
  const svg=document.querySelector('svg'); if(!svg) return {hasSvg:false};
  const g=svg.querySelector('g'); const r=g?g.getBoundingClientRect():null;
  const parts=[...svg.querySelectorAll('[id]')].slice(0,30).map(e=>({id:e.id, t:e.getAttribute('transform')||'', d:(e.getAttribute('d')||'').slice(0,40)}));
  return {hasSvg:true, gRect:r?{x:r.x,y:r.y,w:r.width,h:r.height}:null, parts:parts.slice(0,20), outerLen:svg.outerHTML.length};
})()""")
wait(1500)
after = shot('library_after.png')
state_after = js("""(() => {
  const svg=document.querySelector('svg'); if(!svg) return {hasSvg:false};
  const g=svg.querySelector('g'); const r=g?g.getBoundingClientRect():null;
  const parts=[...svg.querySelectorAll('[id]')].slice(0,30).map(e=>({id:e.id, t:e.getAttribute('transform')||'', d:(e.getAttribute('d')||'').slice(0,40)}));
  return {hasSvg:true, gRect:r?{x:r.x,y:r.y,w:r.width,h:r.height}:null, parts:parts.slice(0,20), outerLen:svg.outerHTML.length};
})()""")
drain()
# compare
def diff_states(a,b):
    if not isinstance(a,dict) or not isinstance(b,dict): return {'comparable':False}
    if a.get('hasSvg') and b.get('hasSvg'):
        ap={p['id']:(p.get('t'),p.get('d')) for p in a.get('parts',[]) if p.get('id')}
        bp={p['id']:(p.get('t'),p.get('d')) for p in b.get('parts',[]) if p.get('id')}
        changed=[k for k in ap.keys()&bp.keys() if ap[k]!=bp[k]]
        return {'comparable':True,'changedPartCount':len(changed),'changedIds':changed[:15],'outerLenBefore':a.get('outerLen'),'outerLenAfter':b.get('outerLen'),'rectBefore':a.get('gRect'),'rectAfter':b.get('gRect')}
    return {'comparable':False}
lib_report={
  'url':base+'/v2/library.html',
  'inspect':lib_inspect,
  'pickCharacter':pick,
  'actionScan':lib_action_scan,
  'actionClicked':click_action,
  'screenshots':{'before':before,'during':during,'after':after},
  'stateBefore':state_before,'stateDuring':state_during,'stateAfter':state_after,
  'diffBeforeDuring':diff_states(state_before,state_during),
  'diffDuringAfter':diff_states(state_during,state_after),
  'diffBeforeAfter':diff_states(state_before,state_after),
  'consoleErrors':[c for c in state['console'] if c.get('level') in ('error','warning')],
  'pageErrors':state['pageErrors'][:10],
  'failed':state['failed'][:20],
  'responses404':[r for r in state['responses'] if r.get('status')==404],
  'allResponseCount':len(state['responses'])
}
report['pages']['library']=lib_report

# ---------- BUILDER ----------
nav(base+'/v2/builder.html')
builder_inspect = js("""(() => {
  const btns=[...document.querySelectorAll('button')].map((b,i)=>({i,text:(b.innerText||'').trim().slice(0,80),id:b.id||null,disabled:!!b.disabled})).filter(b=>b.text);
  const selects=[...document.querySelectorAll('select')].map(s=>({id:s.id,n:s.options.length,opts:[...s.options].slice(0,10).map(o=>({v:o.value,t:o.text.slice(0,50)}))}));
  return {title:document.title,btns:btns.slice(0,60),selects};
})()""")
before=shot('builder_before.png')
state_before=js("""(() => { const svg=document.querySelector('svg'); if(!svg) return {hasSvg:false};
 const parts=[...svg.querySelectorAll('[id]')].slice(0,40).map(e=>({id:e.id,t:e.getAttribute('transform')||''}));
 const g=svg.querySelector('g'); const r=g?g.getBoundingClientRect():null; return {hasSvg:true,parts,outerLen:svg.outerHTML.length,gRect:r?{x:r.x,y:r.y,w:r.width,h:r.height}:null}; })()""")
click_action = js("""(() => {
  const btns=[...document.querySelectorAll('button')];
  const wave=btns.find(b=>b.innerText.trim().toLowerCase()==='wave');
  if(wave){ wave.click(); return {clicked:true,text:wave.innerText.trim(),id:wave.id||null}; }
  const nod=btns.find(b=>b.innerText.trim().toLowerCase()==='nod');
  if(nod){ nod.click(); return {clicked:true,text:nod.innerText.trim(),id:nod.id||null}; }
  return {clicked:false,candidates:btns.map(b=>b.innerText.trim()).filter(Boolean).slice(0,30)};
})()""")
wait(600)
during=shot('builder_during.png')
state_during=js("""(() => { const svg=document.querySelector('svg'); if(!svg) return {hasSvg:false};
 const parts=[...svg.querySelectorAll('[id]')].slice(0,40).map(e=>({id:e.id,t:e.getAttribute('transform')||''}));
 const g=svg.querySelector('g'); const r=g?g.getBoundingClientRect():null; return {hasSvg:true,parts,outerLen:svg.outerHTML.length,gRect:r?{x:r.x,y:r.y,w:r.width,h:r.height}:null}; })()""")
wait(1500)
after=shot('builder_after.png')
state_after=js("""(() => { const svg=document.querySelector('svg'); if(!svg) return {hasSvg:false};
 const parts=[...svg.querySelectorAll('[id]')].slice(0,40).map(e=>({id:e.id,t:e.getAttribute('transform')||''}));
 const g=svg.querySelector('g'); const r=g?g.getBoundingClientRect():null; return {hasSvg:true,parts,outerLen:svg.outerHTML.length,gRect:r?{x:r.x,y:r.y,w:r.width,h:r.height}:null}; })()""")
drain()
report['pages']['builder']={
  'url':base+'/v2/builder.html','inspect':builder_inspect,'actionClicked':click_action,
  'screenshots':{'before':before,'during':during,'after':after},
  'stateBefore':state_before,'stateDuring':state_during,'stateAfter':state_after,
  'diffBeforeDuring':diff_states(state_before,state_during),
  'diffDuringAfter':diff_states(state_during,state_after),
  'diffBeforeAfter':diff_states(state_before,state_after),
  'consoleErrors':[c for c in state['console'] if c.get('level') in ('error','warning')],
  'pageErrors':state['pageErrors'][:10],
  'responses404':[r for r in state['responses'] if r.get('status')==404],
  'allResponseCount':len(state['responses'])
}

# ---------- SCENE ----------
nav(base+'/v2/scene.html')
scene_inspect = js("""(() => {
  const btns=[...document.querySelectorAll('button')].map((b,i)=>({i,text:(b.innerText||'').trim().slice(0,80),id:b.id||null,disabled:!!b.disabled})).filter(b=>b.text);
  return {title:document.title,btns:btns.slice(0,80), hasSvg:!!document.querySelector('svg')};
})()""")
before=shot('scene_before.png')
state_before=js("""(() => { const svg=document.querySelector('svg'); if(!svg) return {hasSvg:false};
 const parts=[...svg.querySelectorAll('[id]')].slice(0,40).map(e=>({id:e.id,t:e.getAttribute('transform')||''}));
 return {hasSvg:true,parts,outerLen:svg.outerHTML.length}; })()""")
# Look for safe preview/action control. Do not click Save/Import/Validate/Dựng composition/Xuất/Export/Render.
safe_click = js("""(() => {
  const btns=[...document.querySelectorAll('button')];
  const labels = btns.map(b=>b.innerText.trim());
  // prefer an explicit action button in Actions panel if present (preview-only)
  const actionBtn = btns.find(b=>/^(wave|nod|point|cheer|idle|speak)$/i.test(b.innerText.trim()));
  if(actionBtn) { actionBtn.click(); return {clicked:true, text:actionBtn.innerText.trim(), reason:'action-button'}; }
  // else try Play/Phát preview button but only if it looks like preview (not export/render)
  const play = btns.find(b=>/^(phát|play|xem lại|preview)$/i.test(b.innerText.trim()));
  if(play) { return {clicked:false, candidate:{text:play.innerText.trim(), id:play.id||null}, reason:'play-candidate-found-but-not-clicked-without-scene-state-proof'}; }
  return {clicked:false, reason:'no-safe-preview-action-found', labels:labels.slice(0,60)};
})()""")
wait(600)
during=shot('scene_during.png')
state_during=js("""(() => { const svg=document.querySelector('svg'); if(!svg) return {hasSvg:false};
 const parts=[...svg.querySelectorAll('[id]')].slice(0,40).map(e=>({id:e.id,t:e.getAttribute('transform')||''}));
 return {hasSvg:true,parts,outerLen:svg.outerHTML.length}; })()""")
wait(1500)
after=shot('scene_after.png')
state_after=js("""(() => { const svg=document.querySelector('svg'); if(!svg) return {hasSvg:false};
 const parts=[...svg.querySelectorAll('[id]')].slice(0,40).map(e=>({id:e.id,t:e.getAttribute('transform')||''}));
 return {hasSvg:true,parts,outerLen:svg.outerHTML.length}; })()""")
drain()
report['pages']['scene']={
  'url':base+'/v2/scene.html','inspect':scene_inspect,'safeAction':safe_click,
  'screenshots':{'before':before,'during':during,'after':after},
  'stateBefore':state_before,'stateDuring':state_during,'stateAfter':state_after,
  'diffBeforeDuring':diff_states(state_before,state_during),
  'diffDuringAfter':diff_states(state_during,state_after),
  'diffBeforeAfter':diff_states(state_before,state_after),
  'consoleErrors':[c for c in state['console'] if c.get('level') in ('error','warning')],
  'pageErrors':state['pageErrors'][:10],
  'responses404':[r for r in state['responses'] if r.get('status')==404],
  'allResponseCount':len(state['responses'])
}

# save raw
open(os.path.join(run,'WEB_ACTION_VERIFICATION.json'),'w',encoding='utf-8').write(json.dumps(report,ensure_ascii=False,indent=2))
print('ok')
try: call('Browser.close')
except: pass
proc.terminate()
try: proc.wait(timeout=3)
except: pass
