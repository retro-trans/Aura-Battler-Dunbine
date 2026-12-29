"""Apply logged corrections to the English batches.
  python tools/fix.py work/translation/en/fixes.tsv [--write]
Lines:  ROW<TAB>old<TAB>new      (old must occur in the row; empty old = replace the whole row)
        *<TAB>regex<TAB>new      (whole corpus)
Without --write only shows what would change. Applied lines are skipped on the next run.
"""
import glob, os, re, sys
from paths import ROOT
sys.stdout.reconfigure(encoding='utf-8')
F = {p: open(p, encoding='utf-8').read().split('\n') for p in glob.glob(os.path.join(ROOT, 'work/translation/en/b[0-9]*.txt'))}
W = {l.split('\t')[0]: (p, i) for p, L in F.items() for i, l in enumerate(L) if '\t' in l}
n = 0
for l in open(sys.argv[1], encoding='utf-8'):
    l = l.rstrip('\n')
    if not l or l[0] == '#': continue
    k, a, b = (l.split('\t')+[''])[:3]
    if k == '*':
        c = 0
        for p, L in F.items():
            for i, x in enumerate(L):
                if '\t' not in x: continue
                r, v = x.split('\t', 1); y = re.sub(a, b, v)
                if y != v:
                    c += 1; L[i] = r+'\t'+y
                    if c <= 4: print('  ', r, y[:110])
        print('*', a, '->', b, c); n += c; continue
    if k not in W: print('no row', k); continue
    p, i = W[k]; v = F[p][i].split('\t', 1)[1]
    if a and (a not in v or (a in b and b in v)):
        if b not in v: print('NOT FOUND', k, a, '|', v[:120])
        continue
    y = v.replace(a, b, 1) if a else b
    if y != v: F[p][i] = k+'\t'+y; n += 1
print('changes', n)
if '--write' in sys.argv:
    for p, L in F.items(): open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
