"""TM22 texture files. Header sector: 'TM22', u32 palette bytes, u32 palette rects, u32 texture rects,
rects (4 bytes each: x/64, y/256 or CLUT row, n, 0), palettes. Then raw texture pages: rect n = n blocks of 64 words x 16 lines.
  python tools/tm22.py list                 all files, grouped by identical content
  python tools/tm22.py png OFF [BPP] [PAL]  pages to work/source/tex/OFF_BPP.png (4 or 8 bpp, PAL = palette index or -1 grey)
"""
import hashlib, os, struct, sys
from paths import ROOT, original
from psxdisc import Disc
import script
LBA = 674
_d = None
def disc():
    global _d
    if _d is None: _d = Disc(original())
    return _d
def table():
    e = script.exe(); r = {}
    for o in range(0x71398, 0x79d40, 8):
        s, n = struct.unpack_from('<II', e, o)
        if 0 < s < 194000 and 16 < n < 3000000: r[o] = (s, n)
    return r
def read(s, n): return b''.join(disc().data(LBA+s+i) for i in range((n+2047)//2048))[:n]
def files():
    for o, (s, n) in table().items():
        if disc().data(LBA+s)[:4] in (b'TM22', b'TM20'): yield o, s, n
def parse(b):
    pb, nc, nt = struct.unpack_from('<III', b, 4); R = [b[16+4*i:20+4*i] for i in range(nc+nt)]
    p = 16+4*(nc+nt); pal = struct.unpack_from('<%dH' % (pb//2), b, p); q = len(b)-2048*sum(r[2] for r in R[nc:]); P = []   # header is 1 sector (TM22) or 3 (TM20)
    for x, y, n, z in R[nc:]: P.append((x, y, n, b[q:q+n*2048], q)); q += n*2048
    return R[:nc], pal, P, q
def page(d, n, bpp, pal=None):
    import numpy as np
    from PIL import Image
    a = np.frombuffer(d, np.uint8)
    if bpp == 4: a = np.stack([a & 15, a >> 4], 1).reshape(-1)
    a = a.reshape(n*16, -1)
    if pal is None: return Image.fromarray(a*(17 if bpp == 4 else 1))
    c = np.array([[(v & 31)*8, (v >> 5 & 31)*8, (v >> 10 & 31)*8] for v in pal]+[[0]*3]*256, np.uint8)
    return Image.fromarray(c[a])
if __name__ == '__main__':
    if sys.argv[1] == 'list':
        g = {}
        for o, s, n in files(): g.setdefault(hashlib.md5(read(s, n)).hexdigest(), []).append((o, s, n))
        print(len(g), 'different files')
        for v in g.values(): b = read(*v[0][1:]); C, pal, P, q = parse(b); print(hex(v[0][0]), len(v), v[0][2], q, [x.hex() for x in C], [p[:3] for p in P])
    else:
        o = int(sys.argv[2], 0); bpp = int(sys.argv[3]) if len(sys.argv) > 3 else 4; pi = int(sys.argv[4]) if len(sys.argv) > 4 else -1
        C, pal, P, q = parse(read(*table()[o])); from PIL import Image
        W = Image.new('RGB', (sum(260 if bpp == 4 else 132 for _ in P), 256)); x = 0
        k = 16 if bpp == 4 else 256
        for p in P: im = page(p[3], p[2], bpp, pal[pi*k:pi*k+k] if pi >= 0 else None); W.paste(im, (x, 0)); x += im.width+4
        os.makedirs(os.path.join(ROOT, 'work/source/tex'), exist_ok=True); f = os.path.join(ROOT, 'work/source/tex', f'{o:x}_{bpp}.png'); W.save(f); print(f, W.size)
