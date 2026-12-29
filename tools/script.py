"""Script file codec: binary <-> tokens <-> translator text.

File: u32 count, 12 zero bytes, count+1 records {u32 off, u16 len, u16 speaker, u32 kind, u32 extra}, text.
Text is little-endian u16: >=0xff00 control (with arguments), 0x000a newline, 0 end, other values = one text slot
(Shift-JIS pair, or two ASCII bytes in the English build; second byte 0x01 = filler).

  python tools/script.py check          byte-exact round trip over all script files
  python tools/script.py show FILE [REC]
"""
import os, re, struct, sys
from paths import ROOT
DISC = os.path.join(ROOT, 'work', 'source', 'disc')
T0, NFILES = 0x72308, 557                       # EXE file offset of the (sector, size) entry of script 0
ARGS = {0: 1, 1: 1, 2: 0, 3: 1, 4: 1, 5: 2, 6: 1, 7: 2, 8: 2, 9: 3, 10: 3, 11: 3, 12: 1, 13: 1, 14: 1, 15: 2,
        16: 2, 17: 1, 18: 1, 19: 2, 20: 1, 21: 5, 22: 2, 23: 1, 24: 2}
_exe = _dat = None
def exe():
    global _exe
    if _exe is None: _exe = open(os.path.join(DISC, 'SLPS_023.90'), 'rb').read()
    return _exe
def load(n):
    global _dat
    if _dat is None: _dat = open(os.path.join(DISC, 'DATA.BIN'), 'rb')
    s, z = struct.unpack_from('<II', exe(), T0+8*n); _dat.seek(s*2048); return _dat.read(z)

class Rec:
    __slots__ = ('off', 'len', 'spk', 'kind', 'extra', 'data')
def parse(b):
    n, = struct.unpack_from('<I', b); assert b[4:16] == b'\0'*12; R = []
    for i in range(n+1):
        r = Rec(); r.off, r.len, r.spk, r.kind, r.extra = struct.unpack_from('<IHHII', b, 16+16*i); r.data = b[r.off:r.off+r.len]; R.append(r)
    return R
def layout(b, R):
    """Pieces of the text area in file order: ('r', record) or ('x', bytes that no record points to)."""
    o = 32+16*(len(R)-1); L = []
    for r in sorted((r for r in R if r.len), key=lambda r: (r.off, r.len)):
        assert r.off >= o, 'overlap'
        if r.off > o: L.append(('x', b[o:r.off]))
        L.append(('r', r)); o = r.off+r.len
    if o < len(b): L.append(('x', b[o:]))
    return L
def build(R, L=None):
    """L = layout() keeps the original order and unreferenced text; without it, records are packed in order."""
    base = 32+16*(len(R)-1); d = b''; pos = {}; seen = {}
    for k, r in L or [('r', r) for r in R if r.data]:
        if L is None:                                # identical records share their text
            if r.data in seen: pos[id(r)] = seen[r.data]; continue
            seen[r.data] = base+len(d)
        if k == 'r': pos[id(r)] = base+len(d)
        d += r.data if k == 'r' else r
    h = struct.pack('<I12x', len(R)-1)
    for r in R: h += struct.pack('<IHHII', pos.get(id(r), base), len(r.data), r.spk, r.kind, r.extra)
    return h+d
def tokens(data):
    """[('c', code, args) | ('t', char) | ('n',) | ('0',)]"""
    w = struct.unpack('<%dH' % (len(data)//2), data); i = 0; T = []
    while i < len(w):
        x = w[i]; i += 1
        if x >= 0xff00:
            k = ARGS[x-0xff00]; T.append(('c', x-0xff00, tuple(w[i:i+k]))); assert len(T[-1][2]) == k; i += k
        elif x == 10: T.append(('n',))
        elif x == 0: T.append(('0',))
        else: T.append(('t', struct.pack('>H', x).decode('cp932')))
    return T
def untokens(T):
    w = []
    for t in T:
        if t[0] == 'c': w += [0xff00+t[1], *t[2]]
        elif t[0] == 'n': w.append(10)
        elif t[0] == '0': w.append(0)
        else: w.append(struct.unpack('>H', t[1].encode('cp932'))[0])
    return struct.pack('<%dH' % len(w), *w)
def raw(T):
    return ''.join(t[1] if t[0] == 't' else '/' if t[0] == 'n' else '$' if t[0] == '0' else '<%02x%s>' % (t[1], ''.join(':%x' % a for a in t[2])) for t in T)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1] == 'check':
        bad = 0; k = {}
        for n in range(NFILES):
            b = load(n); R = parse(b)
            for i, r in enumerate(R):
                try: T = tokens(r.data)
                except Exception as e: print(n, i, 'parse', repr(e), r.data.hex()); bad += 1; continue
                if untokens(T) != r.data: print(n, i, 'text differs'); bad += 1
                if r.data:
                    e = [j for j, t in enumerate(T) if t[0] == '0']
                    if e != [len(T)-1]: k[len(e)] = k.get(len(e), 0)+1; print('ends', n, i, raw(T)[-80:]) if sum(k.values()) < 6 else None
            try: ok = build(R, layout(b, R)) == b
            except AssertionError as e: ok = False; print(n, e)
            if not ok: print(n, 'file differs'); bad += 1
        print('files', NFILES, 'problems', bad, 'odd terminators', k)
    else:
        for i, r in enumerate(parse(load(int(sys.argv[2])))):
            if len(sys.argv) < 4 or int(sys.argv[3]) == i: print(i, '%x' % r.spk, r.kind, r.extra, raw(tokens(r.data)))
