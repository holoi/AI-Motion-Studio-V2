import http.server, os, sys, functools
# patch makedirs to be no-op for known startup dirs (safety)
_real = os.makedirs
blocked = set()
def _safe(path, exist_ok=False):
    # allow only if already exists; block creation of missing prod dirs
    if os.path.exists(path):
        return _real(path, exist_ok=True)
    blocked.add(os.path.abspath(path))
    print('BLOCKED_MKDIR:' + os.path.abspath(path))
    return None
os.makedirs = _safe
# now run serve
sys.argv = ['serve.py','8392']
os.chdir(r'D:\AI-Motion-Studio-V2')
exec(open(r'D:\AI-Motion-Studio-V2\tools\serve.py', encoding='utf-8').read().replace("if __name__ == '__main__':", "if True:"), {'__name__':'__main__','__file__':r'D:\AI-Motion-Studio-V2\tools\serve.py'})
