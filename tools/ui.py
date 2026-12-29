"""Apply work/translation/en/ui.en.txt and glossary names to the EXE and overlays (strings stay in place).
  python tools/ui.py       report untranslated strings and strings that do not fit
"""
import json, os, re, struct, sys
from paths import ROOT
import script, text
from uitext import OV, ovl, strings, refs
BASE = dict(exe=0x8000f800, battle=0x80154200, ov2=0x80154200, ov3=0x80154200, movie=0x80154200)
# ranges with text and their record layout: (start, end, stride, phase bytes, usable bytes) ; stride 0 = 4-byte aligned C strings
T = {'exe': [(0x9f0, 0x2110, 0, 0), (0x581e4, 0x59120, 60, 0), (0x5911c, 0x5b00c, 80, 0), (0x5bc94, 0x5c054, 20, 0), (0x5b138, 0x5b38c, 36, 0), (0x7989c, 0x79d40, 34, 0)],
     'battle': [(0x80, 0x12d0, 0, 0)], 'ov2': [(0x60c, 0x678, 0, 0), (0x478, 0x490, 0, 0)],
     'ov3': [(0x28, 0x2f, 0, 0), (0x9f4, 0x12d8, 0, 0), (0x12ec, 0x12fb, 0, 0), (0x12fc, 0x152c, 0, 0), (0x1c090, 0x206c0, 36, 1), (0x2071e, 0x236d0, 42, 0)], 'movie': [(0xd0, 0x118, 0, 0)]}
KEEP = {0x1494, 0x14d8, 0x151c}          # memory card title, shown by the console's own card manager: must stay Shift-JIS
def table():
    D = {}; sec = ''
    for l in open(os.path.join(ROOT, 'work', 'translation', 'en', 'ui.en.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l[0] == '#': continue
        if l[0] == '@': sec = l[1:]; continue
        k, v = l.split('=', 1) if not l.startswith('=') else (l, ''); D[(sec, k)] = v; D.setdefault(k, v)
    G = {}
    g = json.load(open(os.path.join(ROOT, 'work', 'glossary', 'glossary.json'), encoding='utf-8'))
    for t in g['terms']:
        for j in t['jp']: G.setdefault(j, re.sub(r'\s*(\(| / | -> ).*', '', t['en']))
    for c in g['characters']: G[c['jp']] = c['en']
    return D, G
def off_dup(o): return (o-0x5911c)//80 == 0x2b
def shorts():
    g = json.load(open(os.path.join(ROOT, 'work', 'glossary', 'glossary.json'), encoding='utf-8')); return {c['id']: c['short'].replace('{N}', '????') for c in g['characters']}
def clean(s):
    try: return bool(re.fullmatch(r'[\x20-\x7e\n\u3000-\u30ff\u4e00-\u9fff\uff00-\uff5e\u2015\u2026\u203b\u2212\u00d7\u25cb\uff0d]+', s.decode('cp932')))
    except UnicodeDecodeError: return False
def items(name, b):
    """yield offset, capacity (bytes without terminator), Japanese"""
    R = refs(b, BASE[name])
    for lo, hi, st, mode in T[name]:
        if st and not mode:
            for o in range(lo, hi, st):
                if st == 80: yield o, 15, b[o:o+16].split(b'\0')[0], 'short'; yield o+16, 35, b[o+16:o+52].split(b'\0')[0], 'full'; continue
                s = b[o:o+(12 if st == 36 else 20 if st == 60 else st)].split(b'\0')[0]
                yield o, {20: 19, 34: 31, 42: 39, 36: 11, 60: 11}[st], s, 'half' if st in (36, 60) else ''
        else:
            o = lo
            while o < hi:
                if b[o] == 0: o += 1; continue
                e = b.index(0, o); a = [x for x in range(o, e) if BASE[name]+x in R]
                c = [x for x in a if clean(b[x:e])]
                if c: o = c[0]                                # bytes of a jump table in front of the string
                elif a and a[0] != o: o = a[0]
                if not a and mode == 0:                       # same, for a string whose reference was not found
                    for x in range((o+3)//4*4, e, 4):
                        if x != o and re.fullmatch(rb'(%s(\x82[\x9f-\xf1])+|(\x81\x7c){6}|\x90\xed\x93\xac.{16})', b[x:e], re.S): o = x; break
                s = b[o:e]
                if mode:                                      # text lines at a fixed stride inside message records
                    nx = e
                    while nx < o+36 and b[nx] == 0: nx += 1
                    yield o, min(35, nx-o-1), s, 'msg'
                else: yield o, (e-o)//4*4+3+(-(o) % 4 and 0), s, 'str'
                o = e
def en(name, jp, kind, D, G, off):
    k = '%s#%x' % (jp, off)                                   # one occurrence only: a line whose wording depends on its neighbours
    if (name, k) in D: return D[(name, k)]
    if (name, jp) in D: return D[(name, jp)]
    if jp in D: return D[jp]
    if jp in G: return G[jp]
    m = re.match(r'(.*?)\u3000その(.)$', jp)
    if m: v = en(name, m[1], kind, D, G, off); return v and v+' '+str('０１２３４５６７８９'.index(m[2]))
    return None
def title(v):
    """encyclopedia list entries: capitalised like the article titles, no leading article"""
    return ' '.join(w if w in ('of', 'the') else w[0].upper()+w[1:] for w in re.sub('^the ', '', v).split(' '))
def apply(name, b, report=None):
    b = bytearray(b); D, G = table(); S = shorts(); n = 0; pool = []
    for o, cap, s, kind in list(items(name, bytes(b))):
        if name == 'ov3' and o in KEEP: continue
        try: jp = s.decode('cp932')
        except UnicodeDecodeError: continue
        if not re.search(r'[^\x00-\x7f]', jp): continue
        if kind == 'short': v = S.get((o-0x5911c)//80)
        else: v = en(name, jp, kind, D, G, o)
        if v and name == 'ov3' and o >= 0x2071e: v = title(v)
        if v is None and kind == 'short' and off_dup(o): v = 'Jacoba'
        if v is None:
            if report is not None: report.append(('untranslated', name, hex(o), kind, jp))
            continue
        e = v.encode('cp932')
        if name == 'battle' and len(e) % 2 and jp[-1] in '。！？、…―': e += b'\x01'   # combat quotes are typed out two bytes at a time: without the zero-width filler an odd last letter never shows
        if kind == 'str': pool.append((o, len(s), e)); continue
        if len(e) > cap:
            if report is not None: report.append(('too long %d>%d' % (len(e), cap), name, hex(o), jp, v))
            continue
        end = max(len(s), len(e)+1); b[o:o+end] = e.ljust(end, b'\0'); n += 1
    n += place(name, b, pool, report); return bytes(b), n
def place(name, b, pool, report):
    """C strings: free the old ones that have known references, then put the English anywhere in that space and repoint"""
    R = refs(bytes(b), BASE[name]); n = 0; free = []; move = []
    for o, l, e in pool:
        r = R.get(BASE[name]+o); end = o+(l//4+1)*4
        if r and o % 4 == 0 and not any(b[o+l:end]): free.append([o, end]); move.append((o, e, r)); b[o:end] = bytes(end-o)
        elif len(e) <= l: b[o:o+l] = e.ljust(l, b'\0'); n += 1
        elif report is not None: report.append(('no reference, too long', name, hex(o), e.decode()))
    free.sort(); F = []
    for a, z in free:
        if F and F[-1][1] == a: F[-1][1] = z
        else: F.append([a, z])
    for o, e, r in sorted(move, key=lambda x: -len(x[1])):
        k = (len(e)//4+1)*4; f = min((f for f in F if f[1]-f[0] >= k), key=lambda f: f[1]-f[0], default=None)
        if f is None:
            if report is not None: report.append(('no space', name, hex(o), e.decode()))
            continue
        a = f[0]; f[0] += k; b[a:a+len(e)] = e; v = BASE[name]+a; n += 1; assert (v+0x8000) >> 16 == (BASE[name]+o+0x8000) >> 16
        for x in r:
            if x[0] == 'p': struct.pack_into('<I', b, x[1], v)
            else: struct.pack_into('<H', b, x[2], v & 0xffff)
    if report is not None: report.append(('free bytes left', name, str(sum(z-a for a, z in F))))
    return n
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for name in BASE:
        r = []; b, n = apply(name, script.exe() if name == 'exe' else ovl(name), r); print('==', name, n, 'replaced'); [print(' '.join(x)) for x in r]
