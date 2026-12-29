"""Write *.en.json copies of the translation without Japanese, for committing: python tools/strip_jp.py"""
import glob, json, os, re, sys
from paths import ROOT
JP = re.compile('[\u3040-\u30fa\u30fc-\u30ff\u3400-\u9fff]'); D = os.path.join(ROOT, 'work', 'translation', 'en'); n = 0
for p in sorted(glob.glob(os.path.join(D, 'b*.txt'))):
    d = dict(l.rstrip('\n').split('\t', 1) for l in open(p, encoding='utf-8') if '\t' in l and l[0] != '#')
    if any(JP.search(v) for v in d.values()): sys.exit('Japanese text in '+p)
    json.dump(d, open(p[:-4]+'.en.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); n += len(d)
p = os.path.join(D, 'occurrence.txt')                 # English for one copy of a shared line
if os.path.exists(p): json.dump(dict(l.rstrip('\n').split('\t', 1) for l in open(p, encoding='utf-8') if '\t' in l and l[0] != '#'), open(p[:-4]+'.en.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
import ui, hashlib                                    # interface strings: the key is a hash of the source string
sec = ''; d = {}
for l in open(os.path.join(D, 'ui.en.txt'), encoding='utf-8'):
    l = l.rstrip('\n')
    if not l or l[0] == '#': continue
    if l[0] == '@': sec = l[1:]; continue
    k, _, v = l.partition('=')
    if JP.search(v): print('kept out, Japanese value:', v); continue
    d[sec+':'+hashlib.sha1(k.encode()).hexdigest()[:12]] = v
json.dump(d, open(os.path.join(D, 'ui.en.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print('rows', n, 'interface strings', len(d))
