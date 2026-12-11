import os, sys
GOC = r'D:\AI-Motion-Studio-V2'
sys.path.insert(0, os.path.join(GOC,'tools'))
sys.path.insert(0, GOC)
_real=os.makedirs
def safe(p, exist_ok=False):
    if os.path.exists(p): return _real(p, exist_ok=True)
    print('BLOCKED_MKDIR:'+os.path.abspath(p))
    return None
os.makedirs=safe
sys.argv=['tools/serve.py','8392']
os.chdir(GOC)
with open(os.path.join(GOC,'tools','serve.py'),encoding='utf-8') as f: code=f.read()
exec(compile(code, os.path.join(GOC,'tools','serve.py'),'exec'), {'__name__':'__main__','__file__':os.path.join(GOC,'tools','serve.py')})
