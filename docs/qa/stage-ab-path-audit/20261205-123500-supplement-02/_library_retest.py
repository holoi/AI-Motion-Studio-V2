import json, os, sys, time, re, subprocess, tempfile, base64, hashlib
sys.path.insert(0, r'D:\AI-Motion-Studio-V2\tools')
from chrome_run import DevTools

base='http://127.0.0.1:8392'
run=r'D:\AI-Motion-Studio-V2\docs\qa\stage-ab-path-audit\20261205-123500-supplement-02'
shots=os.path.join(run,'BROWSER_EVIDENCE')
chrome=r'C:\Program Files\Google\Chrome\Application\chrome.exe'
profile=tempfile.mkdtemp(prefix='qa-ab-supp2-')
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
state={'console':[],'pageErrors':[],'requests':[],'responses':[],'failed':[]}

def drain():
    while tools.events:
        ev=tools.events.pop(0)
        m=ev.get('method',''); p=ev.get('params',{})
        if m=='Runtime.exceptionThrown': state['pageErrors'].append(str(p.get('exceptionDetails',{}))[:800])
        elif m=='Log.entryAdded':
            e=p.get('entry',{}); state['console'].append({'level':e.get('level'),'text':str(e.get('text',''))[:800],'url':str(e.get('url',''))[:300]})
        elif m=='Network.requestWillBeSent':
            r=p.get('request',{}); state['requests'].append({'url':r.get('url','')[:500],'method':r.get('method'),'type':p.get('type')})
        elif m=='Network.responseReceived':
            r=p.get('response',{}); state['responses'].append({'url':r.get('url','')[:500],'status':r.get('status'),'mime':r.get('mimeType','')[:80],'type':p.get('type')})
        elif m=='Network.loadingFailed': state['failed'].append({'errorText':p.get('errorText'),'type':p.get('type')})

def reset_logs():
    for k in state: state[k].clear()
    tools.events.clear()

def nav(url):
    reset_logs(); call('Page.navigate',{'url':url}); time.sleep(3); drain(); time.sleep(1); drain()

def shot(name, w=1400,h=900):
    call('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':1,'mobile':False})
    time.sleep(0.2)
    data=call('Page.captureScreenshot',{'format':'png'})
    path=os.path.join(shots,name)
    open(path,'wb').write(base64.b64decode(data['data']))
    h=hashlib.sha256(open(path,'rb').read()).hexdigest()
    return {'file':name,'sha256':h,'size':os.path.getsize(path)}

def js(expr):
    r=call('Runtime.evaluate',{'expression':expr,'returnByValue':True,'awaitPromise':True})
    if 'exceptionDetails' in r: return {'__error':str(r['exceptionDetails'].get('text',''))[:400]}
    return r.get('result',{}).get('value')
def wait(ms): time.sleep(ms/1000.0)

report={}
nav(base+'/v2/library.html')
# pick default human card
pick = js("""(() => {
  const cards=[...document.querySelectorAll('button')].filter(e=> (e.innerText||'').includes('Default (plain adult)'));
  const card = cards[0];
  if(card){ card.click(); return {clicked:true, text:(card.innerText||'').trim().slice(0,90)}; }
  return {clicked:false};
})()""")
wait(1000); drain()
scan = js("""(() => {
  const btns=[...document.querySelectorAll('button')].map(b=>({text:(b.innerText||'').trim(), id:b.id||null, disabled:!!b.disabled}));
  const actionBtns = btns.filter(b=>['idle','wave','nod','speak','point','cheer','walk','sit','lieDown'].includes(b.text.toLowerCase()));
  return {actionBtns, allCount:btns.length};
})()""")

def capture_state():
    return js("""(() => {
      const svg=document.querySelector('svg'); if(!svg) return {hasSvg:false};
      const parts=[...svg.querySelectorAll('[id]')].slice(0,40).map(e=>({id:e.id,t:e.getAttribute('transform')||'',d:(e.getAttribute('d')||'').slice(0,60)}));
      return {hasSvg:true, outerLen:svg.outerHTML.length, parts};
    })()""")

def diff(a,b):
    if not isinstance(a,dict) or not isinstance(b,dict) or not a.get('hasSvg') or not b.get('hasSvg'): return {'comparable':False}
    ap={p['id']:(p.get('t'),p.get('d')) for p in a.get('parts',[]) if p.get('id')}
    bp={p['id']:(p.get('t'),p.get('d')) for p in b.get('parts',[]) if p.get('id')}
    changed=[k for k in ap.keys()&bp.keys() if ap[k]!=bp[k]]
    return {'comparable':True,'changedPartCount':len(changed),'changedIds':changed[:20],'outerLenBefore':a.get('outerLen'),'outerLenAfter':b.get('outerLen')}

# ensure starting from idle
js("""(() => { const b=[...document.querySelectorAll('button')].find(x=>x.innerText.trim().toLowerCase()==='idle'); if(b) b.click(); return !!b; })()""")
wait(800)

actions={}
for action in ['wave','nod']:
    before_shot=shot(f'library_{action}_before.png')
    before=capture_state()
    clicked = js("""(() => {
      const btn=[...document.querySelectorAll('button')].find(x=>x.innerText.trim().toLowerCase()==='""" + action + """');
      if(btn){ btn.click(); return {clicked:true, text:btn.innerText.trim(), id:btn.id||null}; }
      return {clicked:false};
    })()""")
    wait(600)
    during_shot=shot(f'library_{action}_during.png')
    during=capture_state()
    wait(1800)
    after_shot=shot(f'library_{action}_after.png')
    after=capture_state()
    actions[action]={
      'clicked':clicked,
      'screenshots':{'before':before_shot,'during':during_shot,'after':after_shot},
      'diffBeforeDuring':diff(before,during),
      'diffDuringAfter':diff(during,after),
      'diffBeforeAfter':diff(before,after),
      'stateBefore':before,'stateDuring':during,'stateAfter':after
    }
    # reset to idle
    js("""(() => { const b=[...document.querySelectorAll('button')].find(x=>x.innerText.trim().toLowerCase()==='idle'); if(b) b.click(); return !!b; })()""")
    wait(500)

drain()
report={
  'url':base+'/v2/library.html',
  'pickCharacter':pick,
  'actionButtonsFound':scan,
  'actions':actions,
  'consoleErrors':[c for c in state['console'] if c.get('level') in ('error','warning')],
  'pageErrors':state['pageErrors'][:10],
  'responses404':[r for r in state['responses'] if r.get('status')==404],
  'allResponseCount':len(state['responses']),
  'note':'No Save/Delete/Import/Compile/Render API triggered intentionally. Only page load + in-page button clicks.'
}
open(os.path.join(run,'LIBRARY_ACTION_RETEST.json'),'w',encoding='utf-8').write(json.dumps(report,ensure_ascii=False,indent=2))
print('ok')
try: call('Browser.close')
except: pass
proc.terminate()
try: proc.wait(timeout=3)
except: pass
