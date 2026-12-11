import json, os, sys, time, re, subprocess, tempfile, base64, hashlib
sys.path.insert(0, r'D:\AI-Motion-Studio-V2\tools')
from chrome_run import DevTools

base='http://127.0.0.1:8392'
run=r'D:\AI-Motion-Studio-V2\docs\qa\stage-ab-path-audit\20261205-123500-supplement-02'
shots=os.path.join(run,'BROWSER_EVIDENCE')
chrome=r'C:\Program Files\Google\Chrome\Application\chrome.exe'
profile=tempfile.mkdtemp(prefix='qa-ab-supp2-scene-')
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
        ev=tools.events.pop(0); m=ev.get('method',''); p=ev.get('params',{})
        if m=='Runtime.exceptionThrown': state['pageErrors'].append(str(p.get('exceptionDetails',{}))[:800])
        elif m=='Log.entryAdded':
            e=p.get('entry',{}); state['console'].append({'level':e.get('level'),'text':str(e.get('text',''))[:800],'url':str(e.get('url',''))[:300]})
        elif m=='Network.requestWillBeSent':
            r=p.get('request',{}); state['requests'].append({'url':r.get('url','')[:500],'method':r.get('method'),'type':p.get('type')})
        elif m=='Network.responseReceived':
            r=p.get('response',{}); state['responses'].append({'url':r.get('url','')[:500],'status':r.get('status'),'type':p.get('type')})
        elif m=='Network.loadingFailed': state['failed'].append({'errorText':p.get('errorText'),'type':p.get('type')})
def shot(name,w=1400,h=900):
    call('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':1,'mobile':False}); time.sleep(0.2)
    data=call('Page.captureScreenshot',{'format':'png'}); path=os.path.join(shots,name)
    open(path,'wb').write(base64.b64decode(data['data']))
    return {'file':name,'sha256':hashlib.sha256(open(path,'rb').read()).hexdigest(),'size':os.path.getsize(path)}
def js(expr):
    r=call('Runtime.evaluate',{'expression':expr,'returnByValue':True,'awaitPromise':True})
    if 'exceptionDetails' in r: return {'__error':str(r['exceptionDetails'].get('text',''))[:400]}
    return r.get('result',{}).get('value')
def wait(ms): time.sleep(ms/1000.0)

call('Page.navigate',{'url':base+'/v2/scene.html'}); time.sleep(5); drain(); time.sleep(2); drain()

info=js("""(() => {
  const f=document.getElementById('previewFrame');
  let doc=null, tl=null, keys=[], src=f?f.getAttribute('src'):null;
  try { doc=f&&f.contentDocument; } catch(e) {}
  try { tl=doc&&doc.defaultView&&doc.defaultView.__timelines||null; keys=tl?Object.keys(tl):[]; } catch(e) {}
  return {title:document.title, scenePicker:document.getElementById('scenePicker')?.value||null,
    previewSrc:src, timelineKeys:keys,
    playBtn:!!document.getElementById('playBtn'), pauseBtn:!!document.getElementById('pauseBtn'), stopBtn:!!document.getElementById('stopBtn'),
    playText:document.getElementById('playBtn')?.innerText||null,
    duration:(window.__m3&&window.__m3.durationInfo)?window.__m3.durationInfo():null,
    hasM3:!!window.__m3};
})()""")

def capture():
    return js("""(() => {
      const f=document.getElementById('previewFrame');
      let doc=null; try { doc=f&&f.contentDocument; } catch(e) {}
      const out={playhead:window.__m3?window.__m3.state.playhead:null, playing:window.__m3?window.__m3.state.playing:null,
        seekValue:document.getElementById('seek')?.value||null, seekMax:document.getElementById('seek')?.max||null,
        timelineInfo:document.getElementById('timelineInfo')?.textContent||null,
        iframeReady:!!doc};
      if(doc){
        let tl=null; try { tl=(doc.defaultView.__timelines||{})[window.__m3.state.project.id]; } catch(e) {}
        out.tlTime=tl?Number(tl.time().toFixed(4)):null; out.tlDuration=tl?Number(tl.duration().toFixed(4)):null;
        const svg=doc.querySelector('svg'); out.hasSvg=!!svg;
        if(svg){
          const parts=[...svg.querySelectorAll('[id]')].slice(0,50).map(e=>({id:e.id,t:e.getAttribute('transform')||'',d:(e.getAttribute('d')||'').slice(0,40)}));
          out.parts=parts;
          out.svgOuterLen=svg.outerHTML.length;
          const g=svg.querySelector('g'); if(g){const r=g.getBoundingClientRect(); out.gRect={x:r.x,y:r.y,w:r.width,h:r.height};}
        }
      }
      return out;
    })()""")

def diff(a,b):
    if not isinstance(a,dict) or not isinstance(b,dict) or not a.get('hasSvg') or not b.get('hasSvg'): return {'comparable':False}
    ap={p['id']:(p.get('t'),p.get('d')) for p in a.get('parts',[]) if p.get('id')}
    bp={p['id']:(p.get('t'),p.get('d')) for p in b.get('parts',[]) if p.get('id')}
    changed=[k for k in ap.keys()&bp.keys() if ap[k]!=bp[k]]
    return {'comparable':True,'changedPartCount':len(changed),'changedIds':changed[:20]}

before_shot=shot('scene_play_before.png'); before=capture()
clicked=js("document.getElementById('playBtn').click(); ({clicked:true})")
wait(500); mid1_shot=shot('scene_play_during_0500ms.png'); mid1=capture()
wait(700); mid2_shot=shot('scene_play_during_1200ms.png'); mid2=capture()
wait(1800); after_shot=shot('scene_play_after.png'); after=capture()
stopped=js("(()=>{const b=document.getElementById('stopBtn'); if(b){b.click(); return {stopped:true};} return {stopped:false};})()")
wait(400); stopped_state=capture(); stopped_shot=shot('scene_play_stopped.png')
drain()

write_methods=[r for r in state['requests'] if (r.get('method') or '').upper() in ('POST','PUT','PATCH','DELETE')]
report={
 'url':base+'/v2/scene.html',
 'pageInfo':info,
 'clickedPlay':clicked,
 'screenshots':{'before':before_shot,'during_0500ms':mid1_shot,'during_1200ms':mid2_shot,'after':after_shot,'stopped':stopped_shot},
 'timeline':{'before':{'playhead':before.get('playhead'),'tlTime':before.get('tlTime'),'tlDuration':before.get('tlDuration'),'playing':before.get('playing'),'seek':before.get('seekValue')},
             'during_0500ms':{'playhead':mid1.get('playhead'),'tlTime':mid1.get('tlTime'),'playing':mid1.get('playing'),'seek':mid1.get('seekValue')},
             'during_1200ms':{'playhead':mid2.get('playhead'),'tlTime':mid2.get('tlTime'),'playing':mid2.get('playing'),'seek':mid2.get('seekValue')},
             'after':{'playhead':after.get('playhead'),'tlTime':after.get('tlTime'),'playing':after.get('playing'),'seek':after.get('seekValue')},
             'stopped':{'playhead':stopped_state.get('playhead'),'tlTime':stopped_state.get('tlTime'),'playing':stopped_state.get('playing'),'seek':stopped_state.get('seekValue')}},
 'diffBeforeDuring':diff(before,mid1),'diffDuring1200':diff(mid2,after),'diffBeforeAfter':diff(before,after),
 'svgOuterLen':{'before':before.get('svgOuterLen'),'during':mid1.get('svgOuterLen'),'after':after.get('svgOuterLen')},
 'gRect':{'before':before.get('gRect'),'during':mid1.get('gRect')},
 'requestCount':len(state['requests']),'responseCount':len(state['responses']),
 'writeMethodRequests':write_methods,
 'allRequests':state['requests'],
 'responses':state['responses'],
 'consoleErrors':[c for c in state['console'] if c.get('level') in ('error','warning')],
 'pageErrors':state['pageErrors'][:10],'failed':state['failed'][:20],
 'responses404':[r for r in state['responses'] if r.get('status')==404]
}
open(os.path.join(run,'SCENE_PLAYBACK_SAFETY.json'),'w',encoding='utf-8').write(json.dumps(report,ensure_ascii=False,indent=2))
print('ok', json.dumps({'title':info.get('title'),'scene':info.get('scenePicker'),'keys':info.get('timelineKeys'),'clicked':clicked,'tlBefore':before.get('tlTime'),'tlMid1':mid1.get('tlTime'),'tlMid2':mid2.get('tlTime'),'tlAfter':after.get('tlTime'),'writeReqs':len(write_methods),'reqCount':len(state['requests']),'diff':diff(before,mid1).get('changedPartCount')},ensure_ascii=True))
try: call('Browser.close')
except: pass
proc.terminate()
try: proc.wait(timeout=3)
except: pass
