"""Translator markup <-> script records, with measuring and word wrap for the proportional font.

Markup: «1a|term» encyclopedia link (hex id), {N}/{F} player's short/full name, {#0} opaque control group kept in
place, " // " forced page break, "|" forced line break. "..." and "--" become the font's ellipsis and em dash.
Controls before the first and after the last character are not shown; they are put back from the source record.
"""
import re, struct
import script
from font import WIDTHS
LINE_PX, PAGE = 228, 4
NAME_PX = {'N': 50, 'F': 90}
def units(n): return struct.pack('<H', n)

def split(data):
    """record -> dict(lead, tail, body, opaque, cols, choices). lead/tail/opaque are control-token lists."""
    T = script.tokens(data); assert T[-1] == ('0',); T = T[:-1]
    ch = next((i for i, t in enumerate(T) if t[0] == 'c' and t[1] == 12), None); choices = None
    if ch is not None:
        L = [[]]
        for t in T[ch+1:]:
            if t[0] == 'n': L.append([])
            else: L[-1].append(t)
        choices = [x for x in L if any(t[0] == 't' for t in x) or any(t[0] == 'c' for t in x)]
        cc = T[ch]; T = T[:ch]
    lead = []; tail = []
    islink = lambda i: i+1 < len(T) and T[i][:2] == ('c', 0) and T[i+1][:2] == ('c', 6)
    i = 0
    while i < len(T) and T[i][0] == 'c' and T[i][1] not in (13, 14) and not islink(i): lead.append(T[i]); i += 1
    T = T[i:]
    while T and (T[-1][0] == 'n' or (T[-1][0] == 'c' and T[-1][1] not in (13, 14) and T[-1] != ('c', 0, (0,)))):
        t = T.pop()
        if t[0] == 'c': tail.insert(0, t)
    out = []; opaque = []; cols = []; i = 0; lines = [[]]
    while i < len(T):
        t = T[i]
        if islink(i):
            j = i+2; s = ''
            while j < len(T) and T[j] != ('c', 0, (0,)): s += T[j][1] if T[j][0] == 't' else ''; j += 1
            cols.append(T[i][2][0]); lines[-1].append('«%x|%s»' % (T[i+1][2][0], s)); i = j+1; continue
        if t[0] == 'n': lines.append([])
        elif t[0] == 't': lines[-1].append(t[1])
        elif t[1] == 13 and t[2] == (0x4e,): lines[-1].append('{N}')
        elif t[1] == 14 and t[2] == (0x4e,): lines[-1].append('{F}')
        else:
            if i and T[i-1][0] == 'c' and lines[-1] and lines[-1][-1].startswith('{#'): opaque[-1].append(t)
            else: lines[-1].append('{#%d}' % len(opaque)); opaque.append([t])
        i += 1
    lines = [''.join(l).rstrip('\u3000') for l in lines]
    pages = [lines[k:k+PAGE] for k in range(0, len(lines), PAGE)]
    r = dict(lead=lead, tail=tail, opaque=opaque, cols=cols, lines=lines, pages=pages)
    if choices is not None: r['choices'] = choices; r['cc'] = cc
    return r

def fix(s):
    s = s.replace('…', '^').replace('...', '^').replace('—', '_').replace('--', '_').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    s = re.sub(r'\^+', '^', s); return re.sub('_+', '_', s)
def px(s):
    """pixel width of a markup fragment"""
    n = 0; s = re.sub(r'«[^|]*\|([^»]*)»', r'\1', s)
    for k in NAME_PX: n += s.count('{%s}' % k)*NAME_PX[k]
    s = re.sub(r'\{[^}]*\}', '', s)
    for c in s: n += WIDTHS[ord(c)-32] if ord(c) < 127 else 13
    return n
TOK = re.compile(r'«[^»]*»|\{[^}]*\}|[^«{]')
def words(s):
    """split at spaces outside links; a break is also allowed after a dash"""
    out = ['']
    for t in TOK.findall(s):
        if t == ' ': out.append('')
        else: out[-1] += t
    return [w for w in out if w]
def wrap(s, width=LINE_PX):
    L = []
    for part in s.split('\n'):
        cur = ''
        for w in words(part):
            t = cur+' '+w if cur else w
            if px(t) > width and cur: L.append(cur); cur = w
            else: cur = t
        L.append(cur)
    return L
def slots(b):
    """ASCII/SJIS bytes -> u16 slots"""
    out = []; i = 0
    while i < len(b):
        if b[i] >= 0x80: out.append(b[i] << 8 | b[i+1]); i += 2
        elif i+1 < len(b) and b[i+1] < 0x80: out.append(b[i] << 8 | b[i+1]); i += 2
        else: out.append(b[i] << 8 | 1); i += 1
    return out
def line(s, info, state):
    """one markup line -> u16 list"""
    w = []; buf = ''
    def flush():
        nonlocal buf; w.extend(slots(buf.encode('cp932'))); buf = ''
    for t in TOK.findall(s):
        if t[0] == '«':
            flush(); i, term = t[1:-1].split('|'); i = int(i, 16)
            w.extend([0xff00, info['colour'].get(i, 1), 0xff06, i]); w.extend(slots(term.encode('cp932'))); w.extend([0xff00, 0])
        elif t[0] == '{':
            flush()
            if t in ('{N}', '{F}'): w.extend([0xff0d if t == '{N}' else 0xff0e, 0x4e])
            else:
                k = int(t[2:-1]); state.add(k)
                for c in info['opaque'][k]: w.extend([0xff00+c[1], *c[2]])
        else: buf += t
    flush(); return w
def ctl(L): return [x for c in L for x in (0xff00+c[1], *c[2])]
def lines_of(en, width=LINE_PX):
    """markup -> list of pages (lists of lines)"""
    P = []
    for page in fix(en).split('//'):
        L = wrap(page.strip().replace('|', '\n') if '«' not in page else re.sub(r'\|(?![^«]*»)', '\n', page.strip()), width)
        P += [L[i:i+PAGE] for i in range(0, len(L), PAGE)] or [[]]
    return P
def encode(src, en, choices=None, width=LINE_PX):
    """source record bytes + English markup -> record bytes"""
    d = split(src); d['colour'] = {}; c = iter(d['cols'])
    for l in d['lines']:
        for m in re.finditer(r'«([0-9a-f]+)\|', l): d['colour'][int(m[1], 16)] = next(c)
    w = ctl(d['lead']); used = set(); P = lines_of(en, width) if en else []
    for k, page in enumerate(P):
        page = list(page)
        if k < len(P)-1: page += ['']*(PAGE-len(page))
        for l in page: w += line(l, d, used) or [0x2020]; w.append(10)
    assert used == set(range(len(d['opaque']))), 'opaque codes %s of %d' % (used, len(d['opaque']))
    w += ctl(d['tail'])
    if 'choices' in d:
        w += [0xff0c, d['cc'][2][0]]; assert len(choices) == len(d['choices'])
        for src_l, t in zip(d['choices'], choices):
            j = next((i for i, x in enumerate(src_l) if x[:2] == ('c', 1)), None)
            if j is not None: src_l = src_l[:j+1]+[x for x in src_l[j+1:] if x[0] != 't']      # developer notes after the jump
            a = next(i for i, x in enumerate(src_l) if x[0] == 't'); b = max(i for i, x in enumerate(src_l) if x[0] == 't')
            w += ctl(src_l[:a])+slots(fix(t).encode('cp932'))+ctl(src_l[b+1:])+[10]
    w.append(0); return struct.pack('<%dH' % len(w), *w)
