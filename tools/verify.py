"""Check a built image on its own: python tools/verify.py IMAGE.bin
Re-extracts every script file from the image, compares it with the translation, and compares all sectors with the original."""
import re, struct, sys, numpy as np
import build, script, tl, ui, gfx, movie
from collections import Counter
from paths import original
from psxdisc import Disc, seal
from uitext import OV, ovl
JP = re.compile('[\u3041-\u30fa\u3400-\u9fff]')
def codes(data):
    """control codes that drive the game: all except layout; page breaks may change in number"""
    return Counter((t[1], t[2]) for t in script.tokens(data) if t[0] == 'c')
def main(path):
    D = Disc(path); exe = D.data(build.LBA_EXE, (len(script.exe())+2047)//2048)[:len(script.exe())]; bad = 0; st = Counter(); left = []; diff = Counter(); ex = {}
    want = build.files({}); used = []
    for n in range(script.NFILES):
        s, z = struct.unpack_from('<II', exe, script.T0+8*n); b = D.data(build.LBA_DATA+s, (z+2047)//2048)[:z]; used.append((s, (z+2047)//2048)); R = script.parse(b); O = script.parse(script.load(n)); E = want.get(n, O)
        if len(R) != len(O): print('record count', n); bad += 1; continue
        for i, (r, o, e) in enumerate(zip(R, O, E)):
            if (r.spk, r.kind, r.extra) != (o.spk, o.kind, o.extra) or r.data != e.data: print('record differs', n, i); bad += 1
            if not o.data: continue
            st['records'] += 1; a, c = codes(r.data), codes(o.data)
            t = b''.join(x[1].encode('cp932') for x in script.tokens(r.data) if x[0] == 't').decode('cp932', 'replace') if r.data else ''
            oj = JP.search(script.raw(script.tokens(o.data)))
            if oj: st['records with Japanese in the original'] += 1
            if JP.search(t): left.append((n, i, ''.join(JP.findall(t))[:10]))
            F = lambda d: [(x[1], x[2]) for x in script.tokens(d) if x[0] == 'c' and x[1] not in (0, 6, 13)]
            if F(r.data) != F(o.data): print('control codes or their order changed', n, i); st['order'] += 1
            for k in (a-c) | (c-a): diff[k[0]] += 1; ex.setdefault(k[0], (n, i))
    print(dict(st), 'Japanese left', len(left), left[:20]); print('control codes whose count differs (code: records, example)', {k: (v, ex[k]) for k, v in diff.items()})
    # sectors
    f, g = open(path, 'rb'), open(original(), 'rb'); import os
    assert os.path.getsize(path) == os.path.getsize(original()); area = Counter(); wrong = 0; lba = 0; X = []
    scr = [struct.unpack_from('<II', script.exe(), script.T0+8*k) for k in range(script.NFILES)]; lo = min(s for s, _ in scr); hi = max(s+(z+2047)//2048 for s, z in scr)
    regs = [('EXE', build.LBA_EXE, len(exe)), ('scripts', build.LBA_DATA+lo, (hi-lo)*2048)]
    regs += [('overlay '+k, build.LBA_DATA+struct.unpack_from('<II', exe, OV[k])[0], struct.unpack_from('<II', exe, OV[k])[1]) for k in ('battle', 'ov2', 'ov3', 'movie')]
    regs += [('image %x' % o, build.LBA_DATA+struct.unpack_from('<II', exe, o)[0], struct.unpack_from('<II', exe, o)[1]) for o in gfx.files()]
    regs += [('padding file', build.LBA_DATA+build.SPILL, 2000*2048), ('prologue', movie.PROLOGUE[0], (movie.PROLOGUE[1]-movie.PROLOGUE[0]+1)*2048), ('opening', movie.OPENING[0], (movie.OPENING[1]-movie.OPENING[0]+1)*2048)]
    while True:
        a, b = f.read(2352*4096), g.read(2352*4096)
        if not a: break
        if a != b:
            A, B = [np.frombuffer(x, np.uint8).reshape(-1, 2352) for x in (a, b)]
            for k in np.nonzero((A != B).any(1))[0]:
                l = lba+int(k); name = next((r[0] for r in regs if r[1] <= l < r[1]+(r[2]+2047)//2048), None)
                if name is None: X.append(l)
                area['images' if name and name.startswith('image') else name] += 1; s = A[k].tobytes()
                if bytes(seal(s)) != s: wrong += 1
                if s[:24] != B[k].tobytes()[:24]: print('sector header changed', l); bad += 1
        lba += 4096
    print('changed sectors', dict(area), 'outside known areas', X[:10], 'bad checksum', wrong)
    used = sorted(set(used)); ov = sum(a[0]+a[1] > b[0] for a, b in zip(used, used[1:])); print('overlapping script files', ov)
    print('RESULT', 'OK' if not (bad or st['order'] or X or wrong or ov) else 'PROBLEMS')
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1])
