import html, json, re, subprocess
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = r'D:\AI-Motion-Studio-V2\docs\maintenance\maintenance-04-1-1'
for name, w, h in [('mobile',390,844),('tablet',1024,768),('desktop',1440,900)]:
    url = f'http://127.0.0.1:8316/docs/maintenance/maintenance-04-1-1/overflow-probe.html?w={w}&h={h}'
    r = subprocess.run([CHROME,'--headless=new','--disable-gpu','--no-first-run','--user-data-dir=C:\\Users\\hophu\\AppData\\Local\\Temp\\m411-diag','--virtual-time-budget=9000','--dump-dom',url],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=60)
    m = re.search(r'<pre id="result">(.*?)</pre>', r.stdout or '', re.S)
    if not m:
        print(name, 'NO RESULT', (r.stderr or '')[:300]); continue
    d = json.loads(html.unescape(m.group(1)))
    with open(OUT + '\\diagnostic-' + name + '.json','w',encoding='utf-8') as f: json.dump(d,f,ensure_ascii=False,indent=2)
    print(name, d['document'], d['body'], [(x['tag'],x['cls'],x['scrollWidth']-x['clientWidth'],x['rect'],x['cssWidth'],x['minWidth']) for x in d['top'][:8]])
