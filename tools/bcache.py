"""Persistent cache for slow, pure build steps. Keys hash all inputs plus the source of the tools involved, so an edit to either is a miss.
Files: work/build/cache_NAME.pkl (safe to delete). build.py --fresh ignores the cache.
"""
import hashlib, os, pickle
from paths import ROOT, original
FRESH = False
def code(*names):
    h = hashlib.sha1()
    for n in names: h.update(open(os.path.join(ROOT, 'tools', n+'.py'), 'rb').read())
    s = os.stat(original()); h.update(repr((s.st_size, s.st_mtime_ns)).encode()); return h.digest()
class Cache:
    def __init__(s, name, *tools):
        s.p = os.path.join(ROOT, 'work', 'build', f'cache_{name}.pkl'); s.c = code('bcache', *tools); s.new = {}; s.D = {}
        if not FRESH and os.path.exists(s.p):
            try: s.D = pickle.load(open(s.p, 'rb'))
            except Exception: s.D = {}
    def get(s, key, make):
        k = hashlib.sha1(s.c+(key if isinstance(key, bytes) else repr(key).encode())).digest()
        v = s.D[k] if k in s.D else make(); s.new[k] = v; return v
    def save(s):
        t = s.p+'.tmp%d' % os.getpid(); pickle.dump(s.new, open(t, 'wb')); os.replace(t, s.p)
