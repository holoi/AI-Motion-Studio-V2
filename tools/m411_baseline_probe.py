import html
import re
import subprocess

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
URL = 'http://127.0.0.1:8316/docs/maintenance/maintenance-04-1-1/overflow-probe.html?w=390&h=844'
r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                    '--user-data-dir=C:\\Users\\hophu\\AppData\\Local\\Temp\\m411-base-probe',
                    '--virtual-time-budget=9000', '--dump-dom', URL],
                   capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
m = re.search(r'<pre id="result">(.*?)</pre>', r.stdout or '', re.S)
print(html.unescape(m.group(1))[:600] if m else 'NO RESULT')
