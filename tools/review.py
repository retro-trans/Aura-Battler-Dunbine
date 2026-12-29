"""Check or apply reviewers' change files (work/translation/en/review/<pass>_bNNN.tsv).
  python tools/review.py PASS bNNN [bNNN ...] [--write]
Row ids must exist; links and codes must match the row being replaced. --write updates bNNN.txt and logs old and new text in review/log.tsv
"""
import os, re, sys
from paths import ROOT
EN = os.path.join(ROOT, 'work', 'translation', 'en'); RV = os.path.join(EN, 'review')
def codes(s): return sorted(re.findall(r'<([0-9a-f]+)\|', s))+sorted(re.findall(r'\{#\d+\}', s)), {c for c in ('{N}', '{F}') if c in s}
def main(ps, bs, write):
    bad = 0
    for b in bs:
        p = os.path.join(EN, b+'.txt'); L = open(p, encoding='utf-8').read().split('\n'); at = {l.split('\t', 1)[0]: i for i, l in enumerate(L) if '\t' in l and l[0] != '#'}
        log = []; seen = set()
        for l in open(os.path.join(RV, f'{ps}_{b}.tsv'), encoding='utf-8-sig'):
            l = l.rstrip('\r\n')
            if not l.strip() or l[0] == '#': continue
            k, _, v = l.partition('\t'); e = None
            if k not in at: e = 'no such row'
            elif not v or '\t' in v or not v.isascii(): e = 'empty, extra tab or non-ASCII text'
            elif k in seen: e = 'row listed twice'
            else:
                old = L[at[k]].split('\t', 1)[1]
                if codes(old)[0] != codes(v)[0]: e = f'links or codes differ: {codes(old)[0]} / {codes(v)[0]}'
                elif codes(old)[1]-codes(v)[1]: print('  note: name token dropped', k)
            if e: bad += 1; print('PROBLEM', b, k, e); continue
            seen.add(k)
            if v != old: log.append((ps, k, old, v)); L[at[k]] = k+'\t'+v
        print(b, len(log), 'rows changed')
        if write and log:
            open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
            with open(os.path.join(RV, 'log.tsv'), 'a', encoding='utf-8', newline='\n') as f: f.writelines('\t'.join(x)+'\n' for x in log)
    print('problems', bad); return bad
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--write']; w = '--write' in sys.argv
    if w and main(a[0], a[1:], False): sys.exit('not written')
    main(a[0], a[1:], w)
