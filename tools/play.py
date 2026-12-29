"""Interactive playtest step: resume a playtest state, send inputs, take shots, save the next state, log the route.
  python tools/play.py FROM TO CMD [CMD ...]     (FROM '-' = cold boot; states are work/emulator/states/pt_NAME.sav)
CMDs are those of tools/emu.py plus short forms:  o*3:90 = press Circle 3 times, waiting 90 frames after each; s:NAME = shot,  talk:NAME:COUNT[:WAIT] = shot + Circle repeated.
Short buttons: o x q(square) t u d l r st se l1 r1 l2 r2.  Env PT_ISO selects the image, PT_INST the emulator profile (memory cards).
The run folder is named in work/playtests/current.txt; a contact sheet is written to work/emulator/shots/pt_sheet_<TO>.png.
"""
import os, re, subprocess, sys, time
from paths import ROOT
B = dict(o='CIRCLE', x='CROSS', q='SQUARE', t='TRIANGLE', u='UP', d='DOWN', l='LEFT', r='RIGHT', st='START', se='SELECT', l1='L1', r1='R1', l2='L2', r2='R2')
def main():
    fr, to, *cmds = sys.argv[1:]
    out, shots = [] if fr == '-' else ['wait:10', 'load:pt_'+fr, 'wait:20'], []
    for c in cmds:
        m = re.fullmatch(r'(o|x|q|t|u|d|l|r|st|se|l1|r1|l2|r2)(?:\*(\d+))?(?::(\d+))?', c)
        if m: out += ['press:'+B[m[1]], 'wait:'+(m[3] or '30')]*int(m[2] or 1)
        elif c == 'weak':                                 # test aid: enemy DP 1, own DP full (documented in the report)
            out.append('lua:local m=PCSX.getMemPtr() for k=-1,23 do local o=0x112106+70*k if m[o]+m[o+1]*256~=255 and m[o+10]+m[o+11]*256>0 and m[o+8]+m[o+9]*256>1 then m[o+8]=1 m[o+9]=0 end end for k=0,23 do local o=0x110d50+70*k if m[o]~=255 and m[o+8]+m[o+9]>0 then m[o+8]=m[o+10] m[o+9]=m[o+11] end end')
        elif c.startswith('talk:'):                       # talk:NAME:COUNT[:WAIT] = shot, Circle, wait, repeated
            _, a, k, *w = c.split(':')
            for i in range(int(k)): n = f'pt_{a}{i:02d}'; shots.append(n); out += ['shot:'+n, 'press:CIRCLE', 'wait:'+(w[0] if w else '100')]
        elif c.startswith('s:'): shots.append('pt_'+c[2:]); out.append('shot:pt_'+c[2:])
        else: out.append(c)
    if to != '-': out += ['save:pt_'+to]
    iso = os.environ.get('PT_ISO', 'work/output/Aura Battler Dunbine - Seisenshi Densetsu (English) v0.1.0.cue')
    run = os.path.join(ROOT, open(os.path.join(ROOT, 'work/playtests/current.txt')).read().strip())
    open(os.path.join(run, 'route.log'), 'a', encoding='utf-8').write(f"{time.strftime('%F %T')} [{os.path.basename(iso)}] {fr} -> {to}: {' '.join(cmds)}\n")
    d = os.path.join(ROOT, 'tools')
    lock = os.path.join(ROOT, 'work/emulator', os.environ.get('PT_INST', 'pt')+'.lock')     # one emulator per profile
    try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
    except FileExistsError: raise SystemExit('profile busy (or stale lock): '+lock)
    try: subprocess.run([sys.executable, os.path.join(d, 'emu.py'), '--iso', iso, '--inst', os.environ.get('PT_INST', 'pt'), '--timeout', os.environ.get('PT_TIMEOUT', '45')]+out, cwd=ROOT)
    finally: os.remove(lock)
    if len(shots) > 1: subprocess.run([sys.executable, os.path.join(d, 'sheet.py'), f'pt_sheet_{to}.png']+shots, cwd=ROOT)
if __name__ == '__main__': main()
