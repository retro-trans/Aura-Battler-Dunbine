"""Find Shift-JIS strings in the EXE and overlays with the code/pointer references to each.
  python tools/uitext.py list      write work/source/ui_strings.json and a readable .txt
"""
import json, os, re, struct, sys
from paths import ROOT
import script
OV = {'battle': 0x722d0, 'ov2': 0x722d8, 'ov3': 0x722e0, 'movie': 0x722e8, 'viewer': 0x722f0}
def ovl(name):
    e = script.exe(); s, z = struct.unpack_from('<II', e, OV[name]); script.load(0); f = script._dat; f.seek(s*2048); return f.read(z)
SJ = re.compile(rb'(?:[\x20-\x7e\n]|[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])+')
def strings(b):
    i = 0
    for m in SJ.finditer(b):
        if m.end() < len(b) and b[m.end()] == 0 and (m.start() == 0 or b[m.start()-1] in (0,)):
            s = m[0]
            if not re.search(rb'[\x81-\x9f\xe0-\xea]', s): continue
            try: t = s.decode('cp932')
            except UnicodeDecodeError: continue
            yield m.start(), len(s), t
def refs(b, base):
    """address -> [file offsets of pointers and lui/addiu pairs]"""
    R = {}; W = struct.unpack('<%dI' % (len(b)//4), b[:len(b)//4*4]); hi = {}
    for i, w in enumerate(W):
        if 0x80010000 <= w < 0x80200000: R.setdefault(w, []).append(('p', i*4))
        op = w >> 26
        if op == 15: hi[w >> 16 & 31] = (i, w & 0xffff)
        elif op == 9:
            rs = w >> 21 & 31
            if rs in hi and i-hi[rs][0] < 400:
                lo = w & 0xffff; a = (hi[rs][1] << 16)+(lo-65536 if lo > 32767 else lo)
                R.setdefault(a & 0xffffffff, []).append(('c', hi[rs][0]*4, i*4))
    return R
def bases():
    """overlay load addresses: the base under which most strings are referenced"""
    out = {}
    for n in OV:
        b = ovl(n); S = [o for o, _, _ in strings(b)]; best = (0, 0); R = set(refs(b, 0))
        from collections import Counter
        c = Counter((r-o) for r in R for o in S if (r-o) % 2048 in (0, 0x200, 0x310) or (r-o) % 16 == 0); out[n] = c.most_common(3)
    return out
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); print(bases())
