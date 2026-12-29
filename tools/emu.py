"""Headless PCSX-Redux batch runner (muted, no window, own portable profile in work/emulator/run).

  python tools/emu.py [--iso X.cue] [--debug] [--timeout S] CMD [CMD ...]
CMD: wait:N | press:BTN[+BTN][:frames][*repeat] | mash:MAX[:GAP] (Circle until no enemy is alive) | shot:NAME | vram:NAME | ram:NAME | save:NAME | load:NAME | poke:ADDR:HEX | lua:CODE | luafile:PATH
Buttons: CROSS CIRCLE SQUARE TRIANGLE UP DOWN LEFT RIGHT START SELECT L1 R1 L2 R2
Shots go to work/emulator/shots/NAME.png, states to work/emulator/states/NAME.sav, dumps to work/emulator/run/NAME.bin
"""
import argparse, os, struct, subprocess, sys, time
from paths import ROOT, original
EMU = os.path.join(ROOT, 'work', 'emulator')
RUN = 'run'
def p(kind, name, ext): return os.path.join(EMU, RUN if kind == 'run' else kind, name+ext).replace('\\', '/')
def q(s): return '[==['+s+']==]'
def lua(c, shots):
    k, _, a = c.partition(':')
    if k == 'wait': return [f"{{'wait',{int(a)}}}"]
    if k == 'press':
        a, _, rep = a.partition('*'); b, _, n = a.partition(':')
        return ["{'press',%d,{%s}}" % (int(n or 4), ','.join("'%s'" % x for x in b.split('+')))]*int(rep or 1)
    if k == 'mash': n, _, w = a.partition(':'); return [f"{{'mash',{int(n)},{int(w or 40)}}}"]
    if k == 'shot': shots.append(a); return [f"{{'shot',{q(p('run',a,'.raw'))}}}"]
    if k in ('vram', 'ram'): return [f"{{'{k}',{q(p('run',a,'.bin'))}}}"]
    if k in ('save', 'load'): return [f"{{'{k}',{q(p('states',a,'.sav'))}}}"]
    if k == 'poke':
        ad, h = a.split(':'); return ["{'poke',%d,'%s'}" % (int(ad, 0), ''.join('\\%03d' % x for x in bytes.fromhex(h)))]
    if k == 'lua': return [f"{{'lua',{q(a)}}}"]
    if k == 'luafile': return [f"{{'lua',{q(open(a, encoding='utf-8').read())}}}"]
    raise SystemExit('bad command '+c)
def png(name):
    from PIL import Image
    d = open(p('run', name, '.raw'), 'rb').read(); w, h, bpp = struct.unpack_from('<III', d); d = d[12:]
    if bpp == 0:
        import numpy as np
        v = np.frombuffer(d, '<u2', w*h).reshape(h, w).astype(np.uint32)
        im = Image.fromarray(np.stack([(v >> k & 31)*255//31 for k in (0, 5, 10)], 2).astype(np.uint8))
    else: im = Image.frombytes('RGB', (w, h), d[:w*h*3])
    im = im.resize((640, 480), 0) if w else im
    im.save(p('shots', name, '.png'), compress_level=1); os.remove(p('run', name, '.raw')); return p('shots', name, '.png')
def run(cmds, iso=None, debug=False, timeout=110, inst='run', pre=''):
    global RUN
    RUN = inst; os.makedirs(os.path.join(EMU, inst), exist_ok=True)
    iso = iso or original('.cue')
    shots = []; L = [x for c in cmds for x in lua(c, shots)]
    s = p('run', 'cmds', '.lua')
    open(s, 'w', encoding='utf-8').write(pre+'\nEMU_CMDS={\n'+',\n'.join(L)+'}\n'+open(os.path.join(ROOT, 'tools', 'emu.lua'), encoding='utf-8').read())
    a = [os.path.join(EMU, 'redux', 'pcsx-redux.main'), '-no-ui', '-portable', os.path.join(EMU, inst), '-softgpu', '-fastboot', '-noupdate',
         '-bios', os.path.join(EMU, 'redux', 'openbios.bin'), '-iso', os.path.abspath(iso), '-run', '-exec', open(s, encoding='utf-8').read()]
    a += ['-interpreter', '-debugger'] if debug else ['-dynarec', '-no-debugger']
    t = time.time()
    try: r = subprocess.run(a, cwd=os.path.join(EMU, 'redux'), capture_output=True, timeout=timeout); o = r.stdout+r.stderr
    except subprocess.TimeoutExpired as e: o = (e.stdout or b'')+(e.stderr or b'')+b'\n@@TIMEOUT'
    o = o.decode('utf-8', 'replace'); open(p('run', 'last', '.log'), 'w', encoding='utf-8').write(o)
    for l in o.splitlines():
        if '@@' in l: print(l[l.index('@@'):])
    print('%.1fs' % (time.time()-t))
    for n in shots:
        if os.path.exists(p('run', n, '.raw')): print(png(n))
    return o
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--iso'); ap.add_argument('--debug', action='store_true'); ap.add_argument('--inst', default='run', help='profile folder, for parallel runs'); ap.add_argument('--pre', default='', help='Lua run first'); ap.add_argument('--timeout', type=int, default=110); ap.add_argument('cmds', nargs='+')
    a = ap.parse_args(); run(a.cmds, a.iso, a.debug, a.timeout, a.inst, a.pre)
