"""Build the English image.
  python tools/build.py [VERSION] [--out FILE.bin] [--no-check]
--fresh rebuilds everything without the step cache (tools/bcache.py); use it for a release and compare.
Missing translations keep the Japanese text. Writes work/output/<name> v<VERSION>.bin/.cue
"""
import argparse, os, re, shutil, struct, subprocess, sys, zlib
import bcache, gfx
from paths import ROOT, original
import script, text, tl, ui
from psxdisc import Disc
from uitext import OV
B = os.path.join(ROOT, 'work', 'build'); LBA_EXE, LBA_DATA = 24, 674
SPILL = 261231-LBA_DATA                          # DMY.BIN: padding that the game never opens
BUF_SCENE, BUF_ENC = 0x5C40, 0xA000
def assemble():
    os.makedirs(B, exist_ok=True); subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'font.py'), os.path.join(B, 'font.bin')], check=True, stdout=subprocess.DEVNULL)
    r = subprocess.run([os.path.join(ROOT, 'work', 'emulator', 'armips', 'armips.exe'), '../../tools/asm/vwf.asm', '-strequ', 'EXE_IN', '../source/disc/SLPS_023.90', '-strequ', 'EXE_OUT', 'exe_vwf.bin', '-strequ', 'FONT_BIN', 'font.bin', '-sym', 'vwf.sym'], cwd=B, capture_output=True, text=True)
    if r.returncode or 'error' in r.stdout.lower(): raise SystemExit(r.stdout+r.stderr)
    return open(os.path.join(B, 'exe_vwf.bin'), 'rb').read()
def patch_overlay(name, asm, b):
    open(os.path.join(B, name+'_in.bin'), 'wb').write(b)
    r = subprocess.run([os.path.join(ROOT, 'work', 'emulator', 'armips', 'armips.exe'), '../../tools/asm/'+asm, '-strequ', 'OV_IN', name+'_in.bin', '-strequ', 'OV_OUT', name+'_out.bin', '-sym', name+'.sym'], cwd=B, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode or r.stdout.strip(): print(r.stdout+r.stderr)
    if r.returncode: raise SystemExit(1)
    return open(os.path.join(B, name+'_out.bin'), 'rb').read()
def article(jpdata, en, kind):
    """encyclopedia (240 px lines) and machine descriptions: title line, then wrapped text"""
    t, _, body = en.partition(' = '); w = {'enc': ENC_PX, 'mech': MECH_PX}[kind]; d = text.split(jpdata); out = text.ctl(d['lead'])
    L = [t]+([''] if kind == 'mech' else [])
    for p in body.split('|'):
        L += text.wrap(text.fix(p.strip()), w) if p.strip() else ['']
    for l in L: out += (text.slots(text.fix(l).encode('cp932')) or ([0x2020] if kind != 'mech' else [0x8140]))+[10]
    return struct.pack('<%dH' % (len(out)+len(text.ctl(d['tail']))+1), *out, *text.ctl(d['tail']), 0), len(L)
ENC_PX, MECH_PX = 247, 137
def translations():
    I = tl.index(); D = {}
    for b in sorted({e['b'] for e in I.values()}):
        p = os.path.join(tl.OUT, b+'.txt')
        if os.path.exists(p): D.update(tl.read(p))
    return I, D
def files(stat):
    I, D = translations(); cache = {}; out = {}; C = bcache.Cache('text', 'build', 'text', 'tl', 'script', 'font')
    OCC = {}; p = os.path.join(tl.OUT, 'occurrence.txt')      # FILE:REC<TAB>English for one copy of a shared line
    if os.path.exists(p): OCC = dict(l.rstrip('\n').split('\t', 1) for l in open(p, encoding='utf-8') if '\t' in l and l[0] != '#')
    for n, i, r, d, f in tl.rows():
        if f'{n}:{i}' in OCC:
            v = OCC[f'{n}:{i}']; f = f'occ{n}:{i}'
            I[f] = {'jp': 1, 'ch': [], 'kind': 'scene'}; D[f] = v
        if n not in out: out[n] = script.parse(script.load(n))
        if f not in cache:
            e = I.get(f); v = D.get(f)
            if e is None: cache[f] = r.data
            elif e['jp'] and not v or e['ch'] and not D.get(f+'?1'): cache[f] = None
            else:
                try:
                    if e['kind'] == 'scene': ch = [D.get(f'{f}?{k+1}') for k in range(len(e['ch']))]; cache[f] = C.get(('scene', bytes(r.data), v, ch), lambda: text.encode(r.data, tl.markup(v) if v else '', ch))
                    else:
                        cache[f], L = C.get((e['kind'], bytes(r.data), v), lambda: article(r.data, v, e['kind']))
                        stat['lines_'+e['kind']] = max(stat.get('lines_'+e['kind'], (0, '')), (L, f))
                except Exception as x: print('encode', f, repr(x)); cache[f] = None
        x = cache[f]; stat['records'] = stat.get('records', 0)+1
        if x is None: stat['untranslated'] = stat.get('untranslated', 0)+1
        else: out[n][i].data = x
    C.save(); return out
def build(ver, out, check=True):
    exe = assemble(); stat = {}; exe, n = ui.apply('exe', exe); print('EXE strings', n)
    exe = bytearray(exe); F = files(stat); blobs = {k: script.build(R) for k, R in F.items()}
    for k in range(script.NFILES): blobs.setdefault(k, script.load(k))
    for k, b in blobs.items():
        lim = BUF_ENC if k in range(231, 241) else BUF_SCENE
        o = len(script.load(k))
        if len(b) > max(lim, o): print('FILE TOO BIG', k, len(b), 'limit', lim)
    big = max((len(b), k) for k, b in blobs.items() if k not in range(231, 241)); be = sorted(((len(b), k) for k, b in blobs.items() if k in range(231, 241)), reverse=True)[:3]
    # pack script files into the original script area, sector aligned, any order
    T = [struct.unpack_from('<II', exe, script.T0+8*k) for k in range(script.NFILES)]
    lo = min(s for s, _ in T); hi = max(s+(z+2047)//2048 for s, z in T); pos = lo; W = []; same = {}; spill = SPILL
    for k in sorted(blobs, key=lambda k: (k in range(231, 241), T[k][0])):
        b = blobs[k]; s = same.get(b); n = (len(b)+2047)//2048
        if s is None:
            if pos+n <= hi: s = pos; pos += n
            else: s = spill; spill += n
            same[b] = s; W.append((s, b))
        struct.pack_into('<II', exe, script.T0+8*k, s, len(b))
    print('script area sectors', hi-lo, 'used', pos-lo, 'in padding file', spill-SPILL, 'largest scene file', big, 'encyclopedia', be)
    assert spill < SPILL+2000
    src = original(); shutil.copyfile(src, out); d = Disc(out, 'r+b'); S = d.cache = bcache.Cache('ecc', 'psxdisc')
    G = bcache.Cache('gfx', 'gfx', 'font', 'tm22', 'uitext', 'script', 'psxdisc'); images, credit_table = G.get(b'all', lambda: (gfx.files(), gfx.credits()[1])); G.save()
    d.write_data(LBA_EXE, bytes(exe))
    for s, b in W: d.write_data(LBA_DATA+s, b)
    for name in ('battle', 'ov2', 'ov3', 'movie'):
        b, n = ui.apply(name, ui.ovl(name))
        if name == 'ov3':                            # memory card title: full-width letters, same slots
            for o, j, e in ((0x1494, '聖戦士ダンバイン', 'Ｄｕｎｂｉｎｅ　'), (0x14d8, '聖戦士ダンバイン', 'Ｄｕｎｂｉｎｅ　'), (0x14d8+46, '　第１章', 'Ｃｈ１　'), (0x151c, 'クリア　　　', 'Ｃｌｅａｒ　'), (0x1f6bc, '聖戦士ダンバイン', 'Ｄｕｎｂｉｎｅ　')):
                j, e = j.encode('cp932'), e.encode('cp932'); assert b[o:o+len(j)] == j and len(e) == len(j), hex(o); b = b[:o]+e+b[o+len(j):]
        if name == 'movie':                          # credits sprite rectangles
            b = bytearray(b); o = 0x80170a98-0x80154200; b[o:o+16*118] = b''.join(credit_table); b = bytes(b)
        A = {'ov3': 'name_entry.asm', 'ov2': 'combat.asm'}.get(name); b = patch_overlay(name, A, b) if A else b; s, z = struct.unpack_from('<II', exe, OV[name]); assert len(b) == z; d.write_data(LBA_DATA+s, b); print(name, 'strings', n)
    for o, b in images.items():
        z = struct.unpack_from('<II', exe, o); assert z[1] == len(b); d.write_data(LBA_DATA+z[0], b)
    import movie
    for lba, raw in movie.files(): d.f.seek(lba*2352); d.f.write(raw)          # sectors keep their address, subheader and size
    S.save(); d.f.close(); c = os.path.basename(out); open(out[:-4]+'.cue', 'w').write(f'FILE "{c}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')
    print(stat)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(); a.add_argument('version', nargs='?', default='test'); a.add_argument('--out'); a.add_argument('--fresh', action='store_true'); a = a.parse_args(); bcache.FRESH = a.fresh
    out = a.out or os.path.join(B, 'test.bin') if a.version == 'test' else os.path.join(ROOT, 'work', 'output', f'Aura Battler Dunbine - Seisenshi Densetsu (English) v{a.version}.bin')
    build(a.version, out)
