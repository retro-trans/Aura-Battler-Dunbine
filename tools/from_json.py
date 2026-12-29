"""Rebuild the working text files from the committed *.en.json copies, with the help of the original disc:
  python tools/from_json.py [--force]
Needs work/source/disc (tools/psxdisc.py x). The interface strings are stored under a hash of the Japanese source line,
so the lines are read from the disc and matched. Existing files are kept unless --force is given.
"""
import glob, hashlib, json, os, struct, sys
from paths import ROOT
import script, ui
from uitext import ovl
D = os.path.join(ROOT, 'work', 'translation', 'en')
def write(name, text):
    p = os.path.join(D, name)
    if os.path.exists(p) and '--force' not in sys.argv: print('kept', name); return
    open(p, 'w', encoding='utf-8', newline='\n').write(text)
def sources():
    """every Japanese line of the program that can carry a translation"""
    for n in ui.T:
        for o, _, s, _ in ui.items(n, ovl(n) if n != 'exe' else script.exe()):
            try: t = s.decode('cp932')
            except UnicodeDecodeError: continue
            yield t; yield '%s#%x' % (t, o); yield t.split('\u3000その')[0]
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for p in sorted(glob.glob(os.path.join(D, 'b*.en.json')))+[os.path.join(D, 'occurrence.en.json')]:
        write(os.path.basename(p)[:-8]+'.txt', ''.join(f'{k}\t{v}\n' for k, v in json.load(open(p, encoding='utf-8')).items()))
    H = {hashlib.sha1(k.encode()).hexdigest()[:12]: k for k in sources()}; out = []; sec = ''; lost = []
    for k, v in json.load(open(os.path.join(D, 'ui.en.json'), encoding='utf-8')).items():
        s, _, h = k.rpartition(':')
        if h not in H: lost.append((k, v)); continue
        if s != sec: sec = s; out.append('@'+s)
        out.append(H[h]+'='+v)
    write('ui.en.txt', '\n'.join(out)+'\n'); print('interface strings', len(out), 'not found on the disc', len(lost)); [print(' ', *x) for x in lost]
