"""Play any script file in the emulator: every scene entry of the archive table in RAM is pointed at file N, then a scene is entered.
  python tools/scene.py N [SHOTS] [--every K] [--skip K] [--inst NAME] [--iso CUE]
Needs the save state c0 (castle menu, first chapter) made with the same build: work/emulator, see docs/debug_tools.md.
Shots go to work/emulator/shots/scN_00.. and one contact sheet scN.png. Presses Circle K times between shots.
"""
import argparse, os, subprocess, sys
from paths import ROOT
T = 0x72308+0x8000f800; NF = 557
def main():
    a = argparse.ArgumentParser(); a.add_argument('n', type=int); a.add_argument('shots', type=int, nargs='?', default=12); a.add_argument('--every', type=int, default=1); a.add_argument('--skip', type=int, default=0)
    a.add_argument('--state', default='c0'); a.add_argument('--inst', default='run'); a.add_argument('--iso', default='work/build/test.cue'); a.add_argument('--wait', type=int, default=110); a = a.parse_args()
    lua = f"local m=PCSX.getMemPtr() local t={T & 0x1fffff} for k=0,{NF-1} do if (k<231 or k>240) and k~={a.n} and k~=556 then for b=0,7 do m[t+8*k+b]=m[t+8*{a.n}+b] end end end"
    c = ['wait:10', 'load:'+a.state, 'wait:60', 'lua:'+lua, 'press:CIRCLE', 'wait:120', 'press:CIRCLE', 'wait:600']+['press:CIRCLE', f'wait:{a.wait}']*a.skip
    names = [f'sc{a.n}_{i:02d}' for i in range(a.shots)]
    for s in names: c += [f'shot:{s}']+['press:CIRCLE', f'wait:{a.wait}']*a.every
    py = sys.executable; d = os.path.join(ROOT, 'tools')
    subprocess.run([py, os.path.join(d, 'emu.py'), '--iso', a.iso, '--inst', a.inst, '--timeout', '175']+c, cwd=ROOT, check=True)
    subprocess.run([py, os.path.join(d, 'sheet.py'), f'sc{a.n}.png']+names, cwd=ROOT, check=True)
if __name__ == '__main__': main()
