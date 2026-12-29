"""Redraws the image text in English. All files keep their size and place on the disc.
  python tools/gfx.py          write previews to work/ui/gfx/*.png
build.py calls files() and gets {table offset: new bytes}.
"""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import font, tm22
from paths import ROOT
FONTS = 'C:/Windows/Fonts/'
T = None
class File:
    def __init__(s, o, b=None):
        global T
        T = T or tm22.table(); s.o = o; s.b = bytearray(b or tm22.read(*T[o])); s.C, s.pal, s.P, _ = tm22.parse(bytes(s.b)); s.dirty = {}
        if s.b[2:4] == b'20': s.pal = struct.unpack_from('<2048H', s.b, 2048)      # TM20: palettes start at the second sector
    def page(s, i, bpp=4):
        if i not in s.dirty:
            x, y, n, d, q = s.P[i]; a = np.frombuffer(d, np.uint8)
            if bpp == 4: a = np.stack([a & 15, a >> 4], 1).reshape(-1)
            s.dirty[i] = (a.reshape(n*16, -1).copy(), bpp)
        return s.dirty[i][0]
    def clut(s, c):
        y, x, p = (c >> 6)-480, c & 63, 0
        for r in s.C:
            if r[1] == y and r[0] <= x < r[0]+r[2]: k = p+16*(x-r[0]); return s.pal[k:k+16]
            p += 16*r[2]
    def out(s):
        for i, (a, bpp) in s.dirty.items():
            if bpp == 4: a = a.reshape(-1, 2); a = a[:, 0] | a[:, 1] << 4
            d = a.astype(np.uint8).tobytes(); q = s.P[i][4]; assert len(d) == len(s.P[i][3]); s.b[q:q+len(d)] = d
        return bytes(s.b)
def rgb(v): return np.array([(v & 31)*8, (v >> 5 & 31)*8, (v >> 10 & 31)*8])
def game(t, w=None):
    """text in the game's own proportional font, 11 rows; drops the letter gap when it must fit w"""
    gap = 0 if w is None or font.width(t)-1 <= w else 1
    if gap and font.width(t)-1-(len(t)-1) > w: print('TOO WIDE', t, font.width(t), w)
    m = np.zeros((11, font.width(t)+8), bool); x = 0
    for c in t:
        k = ord(c)-32
        for y in range(11):
            for j in range(8):
                if font.G[11*k+y] >> (7-j) & 1: m[y, x+j] = 1
        x += font.WIDTHS[k]-(gap if c != ' ' else 0)
    return m[:, :max(1, x-1+gap)]
def tight(t, w):
    """like game(), for button labels: letters move closer until the text fits w, but never touch"""
    g = []; x = 0; X = []
    for c in t:
        if c != ' ': g.append(game(c)); X.append(x)
        x += font.width(c)
    def width(): return X[-1]+g[-1].shape[1]
    def clash(k, d):                                      # letters k-1 and k, d pixels closer: keep one empty pixel between them
        a, b = g[k-1], g[k]; W = np.zeros((13, 40), bool); W[1:12, 1:1+a.shape[1]] = a
        near = W.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): near |= np.roll(np.roll(W, dy, 0), dx, 1)
        o = X[k]-X[k-1]-d+1; return o < 2 or (near[1:12, o:o+b.shape[1]] & b).any()
    n = 0
    while width() > w and n < 3:
        n += 1
        for k in range(1, len(g)):
            if width() > w and not clash(k, 1): X[k:] = [v-1 for v in X[k:]]
    if width() > w: print('label wider than', w, t, width())
    m = np.zeros((11, width()), bool)
    for v, a in zip(X, g): m[:, v:v+a.shape[1]] |= a
    return m
def ttf(t, f, size, w=None, grey=False, scale=1.0):
    """text in a system font; shrinks to fit w. Returns coverage 0..255"""
    while 1:
        F = ImageFont.truetype(FONTS+f, size); b = F.getbbox(t); W = int((b[2]-b[0])*scale)
        if w is None or W <= w: break
        size -= 1
    im = Image.new('L', (b[2]-b[0]+2, sum(F.getmetrics())), 0); d = ImageDraw.Draw(im)
    if not grey: d.fontmode = '1'
    d.text((-b[0], 0), t, font=F, fill=255)
    if scale != 1: im = im.resize((int(im.width*scale), im.height), Image.LANCZOS)
    a = np.array(im); return a if grey else a > 127
def crop(m):
    y = np.where(m.any(1))[0]; x = np.where(m.any(0))[0]; return m[y[0]:y[-1]+1, x[0]:x[-1]+1]
def put(p, x, y, m, v, clip=None):
    h, w = m.shape; x0, y0, x1, y1 = clip or (0, 0, p.shape[1], p.shape[0])
    for j in range(h):
        for i in range(w):
            if m[j, i] and x0 <= x+i < x1 and y0 <= y+j < y1: p[y+j, x+i] = v[j] if isinstance(v, (list, tuple)) else v
def label(p, r, t, main=15, shade=3, bg=0, center=True, dy=None):
    x, y, w, h = r; p[y:y+h, x:x+w] = bg
    if not t: return
    m = tight(t, 42) if w == 48 else game(t, w-1); X = x+(w-1-m.shape[1])//2 if center else x; Y = y+((h-10)//2-1 if dy is None else dy); c = (x, y, x+w, y+h)
    put(p, X+1, Y+1, m, shade, c); put(p, X+1, Y, m, shade, c); put(p, X, Y, m, main, c)
def slant(p, r, t, f='arialbi.ttf', size=14, main=1, shade=15, center=True):
    x, y, w, h = r; p[y:y+h, x:x+w] = 0; m = crop(ttf(t, f, size, w-3)); X = x+(w-2-m.shape[1])//2 if center else x+1; Y = y+(h-1-m.shape[0])//2; c = (x, y, x+w, y+h)
    for d in ((1, 0), (0, 1), (1, 1), (2, 1)): put(p, X+d[0], Y+d[1], m, shade, c)
    put(p, X, Y, m, main, c)
# --- command sheet
CMD = '''Move|Info|Lands|Status|Orders|Roster|Equip|Back|Repair|Develop|Build|Produce|Scrap|Buy|Attack|Wait|Special|Split|Combine|Morph|Retreat|Evade|Defend|Melee|Shoot|Special|S. Rifle|A. Rifle|A. Vulcan|Cannon|Flei Bomb|Breath|Ship Gun|M. Lnchr|Missile|Gash|A. Lnchr|A. Shot|Bozon|Vulcan|Save|Load|Duel|Orders|Knights|Units|Items|Scout|Supply|Counter|Switch|Unit|Forward|Reverse|Options'''.split('|')
def rects(b, B, a, n): return [struct.unpack_from('<8H', b, a-B+16*i) for i in range(n)]
def commands():
    import script
    f = File(0x715e8); R = rects(script.exe(), 0x8000f800, 0x80066aac, 160); A, B = f.page(2), f.page(3)
    # 1: main sheet 0x1d (page 2), 2: sheet 0x1e (page 3)
    for i, t in enumerate(CMD): label(A, R[i][2:6], t)
    for i, t in ((56, 'Machine'), (57, 'Sound'), (95, 'Yes'), (96, 'No')): label(A, R[i][2:6], t)
    label(B, R[55][2:6], 'Lexicon')
    slant(A, R[128][2:6], 'Level Up!', size=16, main=15, shade=3)
    for i, t in ((131, 'Victory!'), (132, 'Defeat')): slant(B, R[i][2:6], t, 'arialbi.ttf', 22)
    for i, t in ((135, 'Attack Points'), (136, 'Bonus Points'), (134, 'Ships'), (133, 'Kills'), (137, 'Funds'), (139, 'Bonus EXP')): slant(B, R[i][2:6], t, center=False)
    G = [1, 1, 1, 10, 11, 12, 13, 14, 15, 15, 15]
    for p, i, t in ((B, 123, 'Critical'), (B, 125, 'Barrier'), (B, 127, 'Guard'), (A, 124, 'Miss')):
        x, y, w, h = R[i][2:6]; p[y:y+h, x:x+w] = 0; put(p, x, y, game(t, w), G)
    x, y, w, h = R[126][2:6]; A[y:y+h, x:x+w] = 0; put(A, x, y-1, game('Hit', w)[:9], G, (x, y, x+w, y+h))
    return f
def tabs():
    f = File(0x71a78); p = f.page(0)
    p[64:, :] = 0
    for x, y, t in ((0, 64, 'Units'), (112, 64, 'Swords'), (0, 96, 'Guns'), (112, 96, 'Items')):
        m = crop(ttf(t, 'georgiab.ttf', 22, 104)); X = x+(112-m.shape[1])//2; Y = y+(32-m.shape[0])//2; c = (x, y, x+112, y+32)
        for d in ((1, 1), (2, 1), (1, 2), (2, 2)): put(p, X+d[0], Y+d[1], m, 1, c)
        put(p, X, Y, m, 15, c)
    return f
# --- credits: sprite rectangles are repacked, see credit_table()
ROLE = '''Shunji Izawa|Fina Estina|Sho Zama|Marvel Frozen|Nie Givun|Burne Bannings|Garalia Nyamhee|Todd Guinness|Musy Poe|Jeryll Coochibie|Fei Chenka|Narration|Executive/Producers|Chief/Producer|Producers|Planning|Programming|Graphics|Sound|Rec. Director|Mixer|Assistant Mixer|Recording Studio|Music &/Arrangement|Lyrics|Music|Arranger|Vocals|Opening Theme|Ending Theme|Scenario &/Structure|Scenario Support|Index|Original/Aura Battler Design|Original/Character Design|Bust-up/Character Art|Color Design &/Digital Coloring|Backgrounds|Key Visual/Design|Publicity/Production|PR Producer|Publicity|Cooperation|Production'''.split('|')
NAME = '''-CAST-|-STAFF-|-GAME STAFF-|-SOUND STAFF-|-MUSIC STAFF-|Yuji Ueda|Yu Sugimoto|Shigeru Nakahara|Mika Doi|Makoto Ataka|Show Hayami|Kazue Ikura|Kenyu Horiuchi|Mari Yokoo|Tomoko Otsuka|Koichi Hashimoto|Norio Wakamoto|Shin Unozawa|Tomoaki Imanishi|Hirofumi Inagaki|Hiroyuki Yagi|Masayuki Aoki|Toshiaki Tsugane|Hideki Tsuji|Yosuke Shiono|Satoshi Nakamura|Akihisa Watabiki|Yugen Katagiri|K.X|Takeyoshi Suzuki|Fujimi Onishi|Keisuke Nitta|Hiroyuki Goto|Minoru Nihei|Koji Ogata|Tsutomu Nakazawa|Akiko Maruyama|Kenji Kobayashi|Hiroaki Yagishita|Katsuyoshi Kobayashi|Hisanori Oshiro|Fumitoshi Sakuma|APU Studio|Hirohisa Hayakawa|Koichiro Kameyama|Rin Iogi|Kazuya Amikura|Tatsumi Yano|MIO|Tomohiro Chiba|Takashi Okusa|Koichiro Tsuro|Naoya Kimura|Yutaka Izubuchi|Masanori Shino|Shinichiro Minami|Buyu|Studio Easter|Cosmotech|Shuichi Ito|Hirotaka Watanabe|Katsunori Kubo|Sunrise|Rights Division|Katsumi Mochizuki|Bones|Studio Orphee|Bandai|"Dunbine Flies"|"Can You See It,|Byston Well?"|(HAYAKAWA-YA)|Masahiro Wada|Masami Komine'''.split('|')
_cr = None
def credits():
    """returns (file, new sprite records). Sprites keep their centre line through the draw offset."""
    global _cr
    if _cr: return _cr
    from uitext import ovl
    f = File(0x72300); O = rects(ovl('movie'), 0x80154200, 0x80170a98, 118); P = {8: f.page(0), 9: f.page(1), 10: f.page(2)}
    for p in P.values(): p[:] = 0
    N = [None]*118; free = [(k, 0, 0) for k in P]; pos = {k: [0, 0] for k in P}
    S = []
    for i, t in enumerate(ROLE+NAME):
        L = [game(x) for x in t.split('/')]; w = (max(m.shape[1] for m in L)+2+7)//8*8; S.append((16*len(L), w, i, L))
    for h, w, i, L in sorted(S, key=lambda s: (-s[0], -s[1])):
        for k in P:
            x, y = pos[k]; H = P[k].shape[0]
            sh = [s for s in shelves.setdefault(k, []) if s[1] == h and s[2]+w <= 256]
            if sh: s = sh[0]; break
            Y = sum(s[1] for s in shelves[k])
            if Y+h <= H: s = [Y, h, 0]; shelves[k].append(s); break
        else: raise SystemExit('credits do not fit')
        y, _, x = s; s[2] += w; role = i < len(ROLE); p = P[k]
        if role: p[y:y+h, x:x+w] = 4
        for j, m in enumerate(L):
            X = x if role else x+(w-m.shape[1])//2; Y = y+16*j+2
            if role: put(p, X+1, Y+1, m, 0); put(p, X, Y, m, 3)
            else: put(p, X+1, Y+1, m, 6); put(p, X+1, Y, m, 6); put(p, X, Y, m, 2)
        r = O[i]; clut = 0x78c0 if role else r[1]; dx = 0 if role else (r[4]-w)//2
        N[i] = struct.pack('<6H2h', r[0] & ~31 | k, clut, x, y, w, h, dx, r[7])
    _cr = f, N; return _cr
shelves = {}
# --- battle objectives
def objectives():
    f = File(0x78870); p = f.page(0); p[:] = 0
    for i, t in enumerate(('Destroy the', 'enemy force!', 'Hold out until', 'time runs out!', 'Defeat the', 'enemy commander!', 'Beat the enemy', 'before time is up!')):
        a = crop(ttf(t, 'arialbi.ttf', 17, 141, True)); h, w = a.shape; x = (144-w)//2; y = 32*i+(12 if i % 2 == 0 else 4)
        p[y:y+h, x:x+w] = np.rint(a/17).astype(np.uint8)
    return f
# --- chapter cards
CHAP = {0x78880: (1, 'Machines Stir'), 0x788a0: (2, 'Holy Warriors'), 0x788a8: (3, 'Heaven and Earth'), 0x788b0: (3, 'Siege of Castle Kiron'), 0x788b8: (4, 'Over Tokyo'), 0x788c0: (4, 'Storming Castle Elf'), 0x788c8: (5, 'Queen of the Red Storm'), 0x788d0: (5, 'United Front'), 0x788d8: (6, 'Surfacing'), 0x78888: (7, 'Machines Unleashed'), 0x78890: (8, 'Crossfight'), 0x78898: (8, 'Apocalypse War')}
def whole(f): return np.concatenate([f.page(len(f.P)-3+i, 8) for i in range(3)], 1)[:, :320]
def chapter(o):
    f = File(o); n, t = CHAP[o]; g = File(0x78990 if n > 6 else 0x78988); pal = np.array([rgb(v) for v in f.pal[:256]]); gp = np.array([rgb(v) for v in g.pal[:256]])
    a = whole(f); clean = gp[whole(g)].astype(float); img = pal[a].astype(float); new = clean.copy(); mask = np.zeros(a.shape, bool); mask[30:78, 14:112] = 1; mask[96:160, 4:316] = 1
    for m, x, y in ((ttf(f'Chapter {n}', 'georgiab.ttf', 21, 150, True), 24, 40), (ttf(t, 'georgiab.ttf', 32, 296, True), None, 104)):
        m = crop(m)/255; h, w = m.shape; x = (320-w)//2 if x is None else x; mask[y-1:y+h+3, x-1:x+w+3] = 1
        for dx, dy, c in ((2, 2, 10), (1, 1, 10), (0, 0, 246)): s = new[y+dy:y+dy+h, x+dx:x+dx+w]; s += (c-s)*m[..., None]
    ok = np.array([v != 0 for v in f.pal[:256]]); pal[~ok] = 9999
    d = ((new[mask][:, None]-pal[None])**2).sum(2); r = a.copy(); r[mask] = d.argmin(1)
    for i in range(3): p = f.page(len(f.P)-3+i, 8); w = min(128, 320-128*i); p[:, :w] = r[:, 128*i:128*i+w]
    return f
# --- chapter narration
NARR = {
0x788e0: 'In the campaign to root out the Garou Ran, a fireball loosed by an unknown hand dealt a mortal wound to Ghord Trurl, King of Ri.//Knowing that death was upon him, King Ghord entrusted the peace of his land to the holy warrior and passed into eternal sleep.//And now Ri was about to face a menace greater still than the Garou Ran.',
0x788e8: 'Byston Well...//It is called the land where souls find rest, yet here, as in Upper Earth, strife can arise between people.//Drake Luft, a provincial lord in the Land of A, struck down his own liege with the machines known as Aura Machines and set out to make himself king.//That man\'s ambition was about to stir a maelstrom of war in the once gentle flow of time in Byston Well.',
0x788f0: 'Aura Machines... New weapons of war, created by Shott Weapon, a man of Upper Earth.//The old wars, where knights crossed swords and pride, vanished from Byston Well. In the hands of Drake Luft, these mechanical dolls of overwhelming power began to rage across the battlefield.//Byston Well, the world to which human souls return. But it was no longer a land of peaceful rest...',
0x788f8: 'The holy warriors... Warriors of salvation, told of in Byston Well since ancient times.//Marvel Frozen. Sho Zama. Todd Guinness. Tokamak Robsky.//And the holy warrior of legend, who appeared in Ri in a burst of light.//Now the legend of the holy warriors was reborn, ready to turn its power on those who would harm the world.',
0x78900: 'Upper Earth and Byston Well: two worlds that by rights are joined only through birth and death.//But as the times fell into disorder, that law too began to warp.//The Ferario\'s summoning of holy warriors. And the Aura Road, made manifest by the influence of the Aura Machines...//What these things meant, no one had yet come to realize.',
0x78908: 'As the clamor of the Aura Machines spread through Byston Well, it was only natural that the world itself should act to cast them out.//Perhaps, in Byston Well, those who pilot the Aura Machines are the wicked ones...',
0x78910: 'Perhaps machines have a way of shaking the human heart.//Aura Machines: fearsome things that grant people both power and death.//When they began to rage unchecked, Byston Well denied their existence and cast them out.//The machines... and the wicked ones who pilot them.',
0x78918: 'Not only Aura Power, but all things are made of two sides.//Light and darkness... Man and woman... Destruction and creation... Love and hatred...//And... good beings and evil ones.//The evil auras and the good, now gathered here, sought to deny each other and were about to begin their final battle in this world of Upper Earth...'}
def narration(o):
    f = File(o); F = ImageFont.truetype(FONTS+'palab.ttf', 14); W, X, L = 288, 16, []
    for para in NARR[o].split('//'):
        l = ''
        for w in para.split(' '):
            n = (l+' '+w).strip()
            if F.getlength(n) > W: L.append(l); l = w
            else: l = n
        L.append(l)
    im = Image.new('L', (320, 240), 0); d = ImageDraw.Draw(im); step = min(17, 212//len(L))
    for i, l in enumerate(L): d.text((X, 14+i*step), l, font=F, fill=255)
    if len(L)*step > 214: print('narration too long', hex(o), len(L))
    a = np.array(im)/255; s = np.zeros_like(a); s[1:, 1:] = a[:-1, :-1]; al = np.maximum(a, s); lum = np.where(al > 0, a/np.maximum(al, .01), 0)
    v = np.where(al > .3, 1+np.rint((1-np.minimum(a*1.15, 1))*14), 0).astype(np.uint8)
    p, q = f.page(0), f.page(1); p[:] = 0; q[:] = 0; p[:240, :240] = v[:p.shape[0], :240]; q[:240, :80] = v[:, 240:]   # the game draws the right half at x = 240
    return f
# --- land names on the world map
def lands():
    f = File(0x789f0); p = f.page(1); S = [(80*i, 128+24*j) for j in (0, 1) for i in (0, 1, 2)]
    pl = np.stack([p[y:y+24, x:x+80] for x, y in S]).astype(int); pal = np.array([rgb(v) for v in f.pal[:16]])
    # clean plate: rows 6-19 under the text are blended from the rows above and below
    c = np.median(pl, 0); k = c.copy()
    for y in range(6, 20): c[y, 13:67] = k[5, 13:67]+(k[20, 13:67]-k[5, 13:67])*(y-5)/15
    c = c.round().astype(np.uint8)
    for (x, y), t in zip(S, ('Land of A', 'Land of Ri', 'Land of Mi', 'Land of Rau', 'Land of Na', 'Land of Ku')):
        p[y:y+24, x:x+80] = c; m = game(t, 56); X = x+(80-m.shape[1])//2; put(p, X+1, y+8, m, 9 if pal[9].sum() < pal[15].sum() else 1); put(p, X, y+7, m, 15)
    return f
# --- title screen: subtitle, copyright line, two 'movie' labels of the option screen
def title():
    f = File(0x77f80)
    def pal(c): return np.array([rgb(v) for k in range(16) for v in f.clut(c+k)]).astype(float)
    def near(img, pl, used): u = np.array(sorted(used)); return u[((img[:, :, None]-pl[u][None, None])**2).sum(3).argmin(2)]
    def band(pages, y0, y1): return np.concatenate([f.page(k, 8)[y0:y1] for k in pages], 1)
    def back(a, pages, y0):
        a = a[:, :320]                                     # columns 320-383 belong to the option screen's background
        for j, k in enumerate(pages): v = a[:, 128*j:128*j+128]; f.page(k, 8)[y0:y0+a.shape[0], :v.shape[1]] = v
    # the logo (pages 3-5) is subtracted from the sky, the glow behind it (pages 6-8) is added
    y0, y1 = 108, 146; a = band((3, 4, 5), y0, y1); pl = pal(0x7980); V, n = np.unique(a, return_counts=True); bg = V[n.argmax()]; use = set(V.tolist())-{bg}
    m = crop(ttf('Legend of the Holy Warriors', 'georgiab.ttf', 18, 216, True))/255; h, w = m.shape; Y, X = (y1-y0-h)//2-2, 160-w//2
    img = np.zeros(a.shape+(3,)); on = np.zeros(a.shape, bool); shape = np.zeros((240, 384)); top, low = np.array([48, 56, 136]), np.array([24, 32, 88])
    for y in range(h):
        c = top+(low-top)*y/h; on[Y+y, X:X+w] = m[y] > .45; shape[y0+Y+y, X:X+w] = m[y] > .2; img[Y+y, X:X+w] = c
    back(np.where(on, near(img, pl, use), bg), (3, 4, 5), y0)
    y0, y1 = 100, 172; g = band((6, 7, 8), y0, y1); pl = pal(0x79c0); V = np.unique(g); V = V[np.argsort(pl[V].sum(1))]; Lv = pl[V].sum(1)/pl[V].sum(1).max()
    from PIL import ImageFilter
    k = Image.fromarray((shape*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4)); new = np.array(k)[y0:y1]/255
    old = pl[g].sum(2)/pl[V].sum(1).max(); old[14:, 58:] = 0; old[10:14, 58:] *= np.linspace(.8, .2, 4)[:, None]
    lv = np.maximum(old, new); q = g.copy(); q[:, :] = V[np.abs(lv[..., None]-Lv).argmin(2)]
    back(q, (6, 7, 8), y0)
    f = File(0x77f80, f.out()); p = f.page(3)              # page 3 also holds 4-bit sprites below the logo
    label(p, (12, 172, 172, 16), 'Sotsu Agency, Sunrise', main=1, shade=15, center=False, dy=0)
    for x, y in ((144, 220), (192, 236)):                 # size and spacing of the labels SOUND, BGM next to them
        p[y:y+16, x:x+64] = 0; X = x+1; L = [crop(ttf(c, 'arialbd.ttf', 16)) for c in 'MOVIE']; g = (62-sum(m.shape[1] for m in L))//4
        for m in L:
            for d in ((1, 0), (0, 1), (1, 1)): put(p, X+d[0], y+2+d[1], m, 15, (x, y, x+64, y+16))
            put(p, X, y+2, m, 1, (x, y, x+64, y+16)); X += m.shape[1]+g
    return f
def files():
    L = [title(), commands(), tabs(), credits()[0], objectives(), lands()]+[chapter(o) for o in CHAP]+[narration(o) for o in NARR]
    return {f.o: f.out() for f in L}
def view(f, i, clut=None, bpp=4):
    a = f.dirty[i][0]; pal = f.clut(clut) if clut else f.pal[:16 if bpp == 4 else 256]
    return Image.fromarray(np.array([rgb(v) for v in pal]+[[0]*3]*256, np.uint8)[a])
if __name__ == '__main__':
    D = os.path.join(ROOT, 'work/ui/gfx'); os.makedirs(D, exist_ok=True); s = lambda im, n: im.save(os.path.join(D, n+'.png'))
    f = commands(); s(view(f, 2, 0x7811), 'commands_a'); s(view(f, 3, 0x788b), 'commands_b')
    s(view(tabs(), 0), 'tabs'); f = credits()[0]
    for i in range(3): s(view(f, i, 0x7900), f'credits{i}')
    s(view(title(), 3, 0x7903), 'title_small')
    s(view(objectives(), 0), 'objectives'); s(view(lands(), 1), 'lands')
    for o in CHAP: f = chapter(o); a = whole(f); s(Image.fromarray(np.array([rgb(v) for v in f.pal[:256]], np.uint8)[a]), f'chapter_{o:x}')
    for o in NARR: f = narration(o); s(Image.fromarray(np.concatenate([np.array(view(f, 0))[:, :240], np.array(view(f, 1))[:, :80]], 1)), f'narration_{o:x}')
