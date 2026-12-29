"""Translation workspace.
  python tools/tl.py export          source batches -> work/source/tl/bNNN.txt (Japanese, local only) and index.json
  python tools/tl.py check bNNN...   validate work/translation/en/bNNN.txt against the source
  python tools/tl.py status          coverage by batch
Row:  FILE:REC [Speaker] text     links <id|term>, {N}/{F} player's name, {#0} opaque code, " // " page break
Output row:  FILE:REC<TAB>English      choices: FILE:REC?1<TAB>English
"""
import glob, hashlib, json, os, re, sys
from paths import ROOT
import script, text
SRC = os.path.join(ROOT, 'work', 'source', 'tl'); OUT = os.path.join(ROOT, 'work', 'translation', 'en')
ENC = range(231, 241)
def join(d, kind):
    """Japanese body of a split record as one line"""
    L = d['lines']
    if kind != 'scene': return L[0].strip('\u3000')+' = '+re.sub('\u3000+$', '', ''.join(('|' if not l.strip('\u3000') else l.replace('\u3000', '', 1)) for l in L[1:]).lstrip('|'))
    P = []
    for i, p in enumerate(d['pages']):
        while p and not p[-1].strip('\u3000'): p = p[:-1]
        t = ''.join(x.lstrip('\u3000') if k and i >= 0 else x.lstrip('\u3000') for k, x in enumerate(p) if x)
        if P and len(d['pages'][i-1]) == 4 and d['pages'][i-1][-1].strip('\u3000'): P[-1] += t
        else: P.append(t)
    return ' // '.join(x for x in P if x)
def clean(s): return s.replace('«', '<').replace('»', '>').replace('\u3000', ' ')
def kind(n): return 'enc' if n in ENC else 'mech' if n == 556 else 'scene'
def rows():
    """yield file, rec index, record, split, id of first occurrence"""
    first = {}
    order = [n for n in range(script.NFILES) if n not in ENC and n != 556]+[237]+[n for n in ENC if n != 237]+[556]
    for n in order:
        for i, r in enumerate(script.parse(script.load(n))):
            if r.data:
                k = (r.data, kind(n)); first.setdefault(k, f'{n}:{i}'); yield n, i, r, text.split(r.data), first[k]
def speakers():
    g = json.load(open(os.path.join(ROOT, 'work', 'glossary', 'glossary.json'), encoding='utf-8')); return {c['id']: c['short'].replace('{N}', 'PLAYER') for c in g['characters']}
def ctext(o): return ''.join(t[1] for t in o if t[0] == 't')
def export(size=400):
    os.makedirs(SRC, exist_ok=True); sp = speakers(); files = {}; idx = {}
    for n, i, r, d, f in rows():
        me = f'{n}:{i}'; body = clean(join(d, kind(n))); ch = [clean(ctext(o)) for o in d.get('choices', [])]
        F = files.setdefault(n, [[], 0]); who = sp.get(r.spk % 100 if r.spk != 0 else 0, '') or ('narration' if r.spk % 100 == 0 else '?%d' % r.spk)
        if not body and not ch: continue
        if f != me:
            F[0].append(f'({me} [{who}] same as {f}: {body[:24]})'); continue
        F[0].append(f'{me} [{who}] {body}') if body else None; F[0] += [f'{me}?{k+1} [choice] {c}' for k, c in enumerate(ch)]; F[1] += bool(body)+len(ch)
        idx[me] = dict(sha=hashlib.sha1(r.data).hexdigest()[:12], jp=body, ch=ch, kind=kind(n), n=n, i=i)
    b = []; cur = []; cnt = 0; batches = []
    for n, (L, c) in files.items():
        if c == 0: continue
        if cnt and (cnt+c > size*1.12 or (kind(n) != 'scene') != (kind(cur[0]) != 'scene')): batches.append(cur); cur = []; cnt = 0
        cur.append(n); cnt += c
    batches.append(cur)
    for k, B in enumerate(batches):
        name = 'b%03d' % k
        with open(os.path.join(SRC, name+'.txt'), 'w', encoding='utf-8') as f:
            for n in B: f.write(f'=== file {n}\n'+'\n'.join(files[n][0])+'\n')
            for e in idx.values():
                if e['n'] in B: e['b'] = name
    json.dump(idx, open(os.path.join(SRC, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(batches), 'batches', len(idx), 'records', sum(bool(e['jp'])+len(e['ch']) for e in idx.values()), 'rows', [sum(files[n][1] for n in B) for B in batches])
def index(): return json.load(open(os.path.join(SRC, 'index.json'), encoding='utf-8'))
def read(path):
    D = {}
    for ln, l in enumerate(open(path, encoding='utf-8-sig'), 1):
        l = l.rstrip('\n')
        if not l.strip() or l[0] == '#': continue
        k, t, v = l.partition('\t'); D[k.strip()] = v.strip() if t else None
    return D
LK = re.compile(r'<([0-9a-f]+)\|([^>]*)>')
def markup(s): return LK.sub(r'«\1|\2»', s)
CHOICE_PX = 228
def problems(k, e, D):
    P = []; g = lambda s: s and s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('—', '--').replace('…', '...')
    if e['jp']:
        v = g(D.get(k))
        if not v: return ['missing']
        for nm, rx in (('links', r'<([0-9a-f]+)\|'), ('names', r'\{[NF]\}'), ('codes', r'\{#\d+\}')):
            a, b = sorted(re.findall(rx, e['jp'])), sorted(re.findall(rx, v))
            if a != b: P.append(f'{nm} differ: source {a} got {b}') if nm != 'names' or len(b) == 0 or abs(len(a)-len(b)) > 1 else None
        x = LK.sub(r'\2', re.sub(r'\{[^}]*\}', '', v))
        if re.search(r'[^\x20-\x7e]', x): P.append('character not in font: '+''.join(set(re.findall(r'[^\x20-\x7e]', x))))
        elif '<' in x or '>' in x: P.append('broken link markup')
        elif e['kind'] == 'scene':
            pg = text.lines_of(markup(v)); 
            jp = max(1, -(-len(re.sub(r'<[0-9a-f]+\||[{>][^}]*\}?', '', e['jp']))//60)+e['jp'].count('//'))
            if len(pg) > jp+1: P.append(f'{len(pg)} pages, Japanese about {jp}')
            for l in sum(pg, []):
                if text.px(l) > text.LINE_PX: P.append('word too long')
        elif ' = ' not in v and ' = ' in e['jp']: P.append('needs "Title = text"')
    for i, _ in enumerate(e['ch']):
        v = g(D.get(f'{k}?{i+1}'))
        if not v: P.append(f'choice {i+1} missing')
        elif text.px(text.fix(v)) > CHOICE_PX: P.append(f'choice {i+1} too wide ({text.px(text.fix(v))} of {CHOICE_PX} px)')
        elif re.search(r'[^\x20-\x7e]', v): P.append(f'choice {i+1} character not in font')
    return P
def check(names):
    I = index(); bad = 0
    for b in names:
        p = os.path.join(OUT, b+'.txt'); D = read(p) if os.path.exists(p) else {}; n = 0; E = {k: e for k, e in I.items() if e['b'] == b}
        for k, e in E.items():
            for x in problems(k, e, D): print(k, x); bad += 1
        ok = set(E) | {f'{k}?{i+1}' for k, e in E.items() for i in range(len(e['ch']))}
        for k in D:
            if k not in ok: print(k, 'unknown row id'); bad += 1
        print(b, 'rows expected', sum(bool(e['jp'])+len(e['ch']) for e in E.values()), 'present', len(set(D) & ok))
    print('problems', bad)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1] == 'export': export()
    elif sys.argv[1] == 'check': check(sys.argv[2:])
    else:
        I = index(); T = {}
        for b in sorted({e['b'] for e in I.values()}):
            p = os.path.join(OUT, b+'.txt'); D = read(p) if os.path.exists(p) else {}; E = [(k, e) for k, e in I.items() if e['b'] == b]
            T[b] = (sum(1 for k, e in E if (D.get(k) or not e['jp']) and all(D.get(f'{k}?{i+1}') for i in range(len(e['ch'])))), len(E))
        print(' '.join(f'{b}:{a}/{n}' for b, (a, n) in T.items())); print('total', sum(a for a, _ in T.values()), 'of', sum(n for _, n in T.values()))
