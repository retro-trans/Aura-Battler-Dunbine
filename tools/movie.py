"""PS1 STR (MDEC version 2) video: decode frames, change some blocks, encode again in the same sectors.
Only blocks under the text are re-quantised; every other block keeps its original coefficients.
  python tools/movie.py check [N]     bit-exact round trip of N frames of each edited movie
  python tools/movie.py preview       frames of the edited movies as PNG (work/ui/gfx/movie_*.png)
"""
import os, struct, sys, numpy as np
from paths import ROOT
PROLOGUE, OPENING = (2292, 11441), (11444, 25242)      # first and last sector
W, H = 320, 224
_L = '''3,2 4,4 5,5 6,7 26,8 21,8 a,10 1d,12 18,12 13,12 10,12 1a,13 19,13 18,13 17,13 1f,14 1e,14 1d,14 1c,14 1b,14 1a,14 19,14 18,14 17,14 16,14 15,14 14,14 13,14 12,14 11,14 10,14 18,15 17,15 16,15 15,15 14,15 13,15 12,15 11,15 10,15
3,3 6,6 25,8 c,10 1b,12 16,13 15,13 1f,15 1e,15 1d,15 1c,15 1b,15 1a,15 19,15 13,16 12,16 11,16 10,16
5,4 4,7 b,10 14,12 14,13|7,5 24,8 1c,12 13,13|6,5 f,10 12,12|7,6 9,10 12,13|5,6 1e,12 14,16|4,6 15,12|7,7 11,12|5,7 11,13|27,8 10,13|23,8 1a,16|22,8 19,16|20,8 18,16|e,10 17,16|d,10 16,16|8,10 15,16
1f,12|1a,12|19,12|17,12|16,12|1f,13|1e,13|1d,13|1c,13|1b,13|1f,16|1e,16|1d,16|1c,16|1b,16'''
ENC = {}
for run, row in enumerate(_L.replace('\n', '|').split('|')):
    for lv, c in enumerate(row.split(), 1):
        v, n = c.split(','); ENC[run, lv] = (int(v, 16) << 1, int(n)+1); ENC[run, -lv] = (int(v, 16) << 1 | 1, int(n)+1)
DEC = [None]*(1 << 17)
for k, (v, n) in ENC.items():
    a = v << (17-n)
    for i in range(a, a+(1 << 17-n)): assert DEC[i] is None; DEC[i] = (n, k)
ZZ = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63]
QT = np.array([2, 16, 19, 22, 26, 27, 29, 34, 16, 16, 22, 24, 27, 29, 34, 37, 19, 22, 26, 27, 29, 34, 34, 38, 22, 22, 26, 27, 29, 34, 37, 40, 22, 26, 27, 29, 32, 35, 40, 48, 26, 27, 29, 32, 35, 40, 48, 58, 26, 27, 29, 34, 38, 46, 56, 69, 27, 29, 35, 38, 46, 56, 69, 83], float)
def vlc_decode(data):
    """returns qscale, list of blocks (dc, [(run, level)...]), end position in bits"""
    codes, magic, q, ver = struct.unpack_from('<4H', data); assert magic == 0x3800 and ver == 2, (hex(magic), ver)
    w = np.frombuffer(data[8:len(data)//2*2], '<u2').astype('>u2').tobytes(); big = int.from_bytes(w, 'big'); N = len(w)*8
    pos = 0; B = []; chunk = lambda p, n: (int.from_bytes(w[p >> 3:(p >> 3)+4], 'big') >> (32-(p & 7)-n)) & ((1 << n)-1)
    for _ in range(W//16*(H//16)*6):
        dc = chunk(pos, 10); pos += 10; dc -= (dc & 512) << 1; ac = []
        while True:
            v = chunk(pos, 17)
            if v >> 15 == 2: pos += 2; break
            if v >> 11 == 1:
                v = chunk(pos+6, 16); lv = v & 1023; ac.append((v >> 10, lv-((lv & 512) << 1))); pos += 22
            else: n, k = DEC[v]; ac.append(k); pos += n
        B.append((dc, ac))
    return q, B, pos
def vlc_encode(q, B):
    out = []; codes = 0
    for dc, ac in B:
        out.append(format(dc & 1023, '010b')); codes += len(ac)+2
        for k in ac:
            if k in ENC: v, n = ENC[k]; out.append(format(v, '0%db' % n))
            else: out.append('000001'+format(k[0], '06b')+format(k[1] & 1023, '010b'))
        out.append('10')
    out.append('0111111111'); s = ''.join(out); s += '0'*(-len(s) % 16)
    b = np.frombuffer(int(s, 2).to_bytes(len(s)//8, 'big'), '>u2').astype('<u2').tobytes()
    return struct.pack('<4H', (codes+63)//64*32, 0x3800, q, 2)+b
class Movie:
    """raw = bytearray of whole 2352-byte sectors of the stream"""
    def __init__(self, raw):
        self.raw = raw; self.fr = {}
        for i in range(0, len(raw), 2352):
            if raw[i+24:i+28] == b'\x60\x01\x01\x80': self.fr.setdefault(struct.unpack_from('<I', raw, i+32)[0], []).append(i)
    def get(self, n):
        S = self.fr[n]; assert [struct.unpack_from('<H', self.raw, i+28)[0] for i in S] == list(range(len(S)))
        return b''.join(bytes(self.raw[i+56:i+2072]) for i in S), struct.unpack_from('<I', self.raw, S[0]+36)[0]
    def put(self, n, data):
        import psxdisc
        S = self.fr[n]; assert len(data) <= 2016*len(S), 'frame too big'; d = data.ljust(2016*len(S), b'\0'); z = (len(data)+3) & ~3
        for k, i in enumerate(S):
            self.raw[i+36:i+40] = struct.pack('<I', z); self.raw[i+44:i+52] = data[:8]; self.raw[i+56:i+2072] = d[2016*k:2016*k+2016]
            self.raw[i:i+2352] = psxdisc.seal(bytes(self.raw[i:i+2352]))
def load(span):
    import psxdisc
    from paths import original
    f = open(original('.bin'), 'rb'); f.seek(span[0]*2352); return bytearray(f.read((span[1]-span[0]+1)*2352))
# --- pixels
_c = np.array([[(np.sqrt(.125) if u == 0 else .5)*np.cos((2*x+1)*u*np.pi/16) for x in range(8)] for u in range(8)])
MBX = [(x, y) for x in range(0, W, 16) for y in range(0, H, 16)]        # macroblocks run down the columns: Cr Cb Y1 Y2 Y3 Y4
def coefs(q, B):
    c = np.zeros((len(B), 64))
    for i, (dc, ac) in enumerate(B):
        c[i, 0] = dc*2; k = 0
        for r, l in ac: k += r+1; c[i, ZZ[k]] = l*QT[ZZ[k]]*q/8
    return c.reshape(-1, 8, 8)
def planes(c):
    p = _c.T @ c @ _c; Y = np.zeros((H, W)); U = np.zeros((H//2, W//2)); V = U.copy()
    for m, (x, y) in enumerate(MBX):
        i = 6*m; V[y//2:y//2+8, x//2:x//2+8] = p[i]; U[y//2:y//2+8, x//2:x//2+8] = p[i+1]
        for j in range(4): X, Z = x+8*(j & 1), y+8*(j >> 1); Y[Z:Z+8, X:X+8] = p[i+2+j]
    return Y, U, V
def blocks(Y, U, V):
    out = []
    for x, y in MBX:
        out += [V[y//2:y//2+8, x//2:x//2+8], U[y//2:y//2+8, x//2:x//2+8]]+[Y[y+8*(j >> 1):y+8*(j >> 1)+8, x+8*(j & 1):x+8*(j & 1)+8] for j in range(4)]
    return _c @ np.array(out) @ _c.T
def quant(c, q, dead):
    """one block -> (dc, ac); coefficients below `dead` steps are dropped"""
    f = c.reshape(64); v = f/(QT*q/8); r = np.where(np.abs(v) < dead, 0, np.rint(v)).clip(-511, 511).astype(int); ac = []; last = 0
    for k in range(1, 64):
        l = int(r[ZZ[k]])
        if l: ac.append((k-last-1, l)); last = k
    return int(np.rint(f[0]/2).clip(-511, 510)), ac
def blur(a, s):
    k = np.exp(-np.arange(-3*s, 3*s+1)**2/(2*s*s)); k /= k.sum(); r = 3*s
    for ax in (0, 1):
        z = np.pad(a, [(r, r) if i == ax else (0, 0) for i in (0, 1)], 'edge'); a = np.apply_along_axis(lambda t: np.convolve(t, k, 'valid'), ax, z)
    return a
def grow(m, n=1):
    for _ in range(n): z = np.pad(m, 1); m = z[1:-1, 1:-1] | z[:-2, 1:-1] | z[2:, 1:-1] | z[1:-1, :-2] | z[1:-1, 2:]
    return m
def fill(a, m):
    """replace the masked pixels by the surroundings"""
    w = (~m).astype(float); r = a.copy(); todo = m.copy()
    for s in (1, 2, 4, 8):
        d = blur(w, s); ok = todo & (d > .15); r[ok] = blur(a*w, s)[ok]/d[ok]; todo &= ~ok
        if not todo.any(): break
    return r
def half(a): return a.reshape(H//2, 2, W//2, 2).mean((1, 3))
def words(L, font, size, spots):
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype('C:/Windows/Fonts/'+font, size*4); im = Image.new('L', (W*4, H*4)); d = ImageDraw.Draw(im)
    for t, (x, y) in zip(L, spots): d.text((x*4, y*4), t, font=F, fill=255, anchor='mm')
    return np.array(im.resize((W, H), Image.LANCZOS))/255
def edit(m, n, d, new_planes, touched):
    """put changed planes back into frame n; touched = pixel mask"""
    q, B, _ = d; c = blocks(*new_planes); ids = []
    for i, (x, y) in enumerate(MBX):
        if touched[y:y+16, x:x+16].any(): ids += [6*i, 6*i+1]
        ids += [6*i+2+j for j in range(4) if touched[y+8*(j >> 1):y+8*(j >> 1)+8, x+8*(j & 1):x+8*(j & 1)+8].any()]
    for dead in (.5, .6, .7, .8, .9, 1, 1.2, 1.5, 2, 3):
        N = list(B)
        for i in ids: N[i] = quant(c[i], q, dead)
        e = vlc_encode(q, N)
        if len(e) <= 2016*len(m.fr[n]) and struct.unpack_from('<H', e)[0] <= m.top: break
    else: raise SystemExit(f'movie frame {n} does not fit')
    m.put(n, e); return dead
def over(P, alpha, level):
    Y, U, V = P; h = half(alpha); return Y+(level-Y)*alpha, U*(1-h), V*(1-h)
TEXT = ['Happy are those who remember', 'the tale of Byston Well.', 'We are born onto this earth', 'marked with that memory,', 'and yet it is our nature', 'to be unable to recall it...', 'And so I shall tell the next tale,', 'as told by a Mi Ferario...']
def prologue(log=None):
    m = Movie(load(PROLOGUE)); m.top = max(struct.unpack_from('<H', m.get(n)[0])[0] for n in m.fr); D = {}; YY = {}
    for n in range(50, 560): d = vlc_decode(m.get(n)[0]); D[n] = d; YY[n] = planes(coefs(d[0], d[1]))
    core = np.min([YY[n][0] for n in range(120, 480)], 0)        # the text never moves, the background always does
    solid = core > 60; mask = grow(core > -40, 2); mask[:20] = 0; mask[200:] = 0
    new = words(TEXT, 'palab.ttf', 15, [(160, 36+20.7*i) for i in range(8)]); shade = np.clip(blur(new, 1)*1.6, 0, 1); used = []
    for n in range(50, 560):
        Y, U, V = YY[n]; F = fill(Y, mask); t = float(np.mean(Y[solid]-F[solid])/np.mean(112-F[solid]))
        if log: log(n, t)
        if t < .02: continue
        t = min(1, t*1.04); hm = half(mask.astype(float)) > .2; P = (F, fill(U, hm), fill(V, hm))
        P = over(P, shade*.55*t, -110); P = over(P, new*t, 118); tm = mask | (shade > .02); used.append((n, edit(m, n, D[n], P, tm)))
    return m, used
def opening(log=None):
    m = Movie(load(OPENING)); m.top = max(struct.unpack_from('<H', m.get(n)[0])[0] for n in m.fr); D = {}; YY = {}
    for n in range(90, 190): d = vlc_decode(m.get(n)[0]); D[n] = d; YY[n] = planes(coefs(d[0], d[1]))
    ref = np.mean([YY[n][0] for n in range(140, 160)], 0); box = np.zeros((H, W), bool); box[134:160, 54:264] = 1
    solid = box & (ref > 50); mask = grow(solid, 3) & box; full = float(np.mean(ref[solid]-fill(ref, mask)[solid]))
    new = words(['Legend of the Holy Warriors'], 'georgiab.ttf', 16, [(160, 147)]); shade = np.clip(np.roll(blur(new, 1), (1, 1), (0, 1))*1.6, 0, 1); used = []
    plate = np.mean(ref[136:158, 270:290])
    for n in range(90, 190):
        Y, U, V = YY[n]; F = fill(Y, mask); t = float(np.mean(Y[solid]-F[solid]))/full; same = np.corrcoef(Y[box], ref[box])[0, 1]
        if log: log(n, t, same)
        if t < .02 or same < .6: continue
        hm = half(mask.astype(float)) > .2; P = (F, fill(U, hm), fill(V, hm)); P = over(P, shade*.7*min(1, t), -100); P = over(P, new, 118)
        used.append((n, edit(m, n, D[n], P, mask | (shade > .02))))
    return m, used
def files():
    """[(first sector, raw sectors)]; cached in work/build, keyed by this file"""
    import hashlib
    out = []
    for name, span, f in (('prologue', PROLOGUE, prologue), ('opening', OPENING, opening)):
        c = os.path.join(ROOT, 'work', 'build', f'movie_{name}_'+hashlib.sha1(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:10]+'.raw')
        if not os.path.exists(c): m, used = f(); open(c, 'wb').write(m.raw)
        out.append((span[0], open(c, 'rb').read()))
    return out
if __name__ == '__main__':
    if sys.argv[1] == 'check':
        for sp in (PROLOGUE, OPENING):
            m = Movie(load(sp)); K = sorted(m.fr); step = max(1, len(K)//int(sys.argv[2] if len(sys.argv) > 2 else 20)); bad = 0; mx = 0; tail = set()
            for n in K[::step]:
                d, z = m.get(n); q, B, pos = vlc_decode(d); e = vlc_encode(q, B); same = e == d[:len(e)]; mx = max(mx, struct.unpack_from('<H', d)[0])
                if not same:
                    bad += 1
                    if bad < 4: print(n, 'q', q, 'len', len(e), z, 'hdr', d[:8].hex(), e[:8].hex(), 'body', e[8:] == d[8:len(e)], 'end', d[len(e)-6:len(e)+8].hex(), e[-6:].hex())
                tail.add(z-len(e))
            print(sp, 'frames', len(K), 'tested', len(K[::step]), 'different', bad, 'largest code count', mx, 'size field minus length', sorted(tail)[:6])
    if sys.argv[1] == 'preview':
        from PIL import Image
        for name, f, K in (('prologue', prologue, (62, 75, 120, 200, 300, 400, 500, 520)), ('opening', opening, (98, 104, 112, 120, 135, 150, 165, 175))):
            log = []; m, used = f(lambda *x: log.append(x)); print(name, 'frames changed', used[0][0], used[-1][0], len(used), 'thresholds', {d: sum(x[1] == d for x in used) for d in {x[1] for x in used}})
            print(' '.join('%d:%s' % (x[0], '/'.join('%.2f' % v for v in x[1:])) for x in log if x[0] < 125 or x[0] > 500 or name == 'opening' and x[0] > 165)); im = Image.new('RGB', (1280, 448))
            for i, n in enumerate(K):
                d = vlc_decode(m.get(n)[0]); Y, U, V = planes(coefs(d[0], d[1])); U, V = [a.repeat(2, 0).repeat(2, 1) for a in (U, V)]
                im.paste(Image.fromarray((np.stack([Y+1.402*V, Y-.3437*U-.7143*V, Y+1.772*U], 2)+128).clip(0, 255).astype(np.uint8)), (320*(i % 4), 224*(i//4)))
            im.save(os.path.join(ROOT, 'work', 'ui', 'gfx', f'movie_{name}.png'))
