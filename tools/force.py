"""Show a screen that has no menu entry: from save state c0 (castle menu), the menu sound call 0x800223f8 is redirected to FUNC in RAM.
  python tools/force.py FUNC CHAPTER NAME [--inst rN] [--flags ID ...] [--shots K]
FUNC: 0x8002a5e0 chapter card, 0x8002a8f0 narration page, 0x80032114 battle objective. CHAPTER goes to 0x8006da1c. Flags are story flags to set.
"""
import argparse, struct, emu, script
a = argparse.ArgumentParser(); a.add_argument('func', type=lambda x: int(x, 0)); a.add_argument('chapter', type=int); a.add_argument('name')
a.add_argument('--inst', default='run'); a.add_argument('--flags', nargs='*', type=int, default=[]); a.add_argument('--lua', default=''); a.add_argument('--keys', nargs='*', default=[], help='emu.py commands before each later shot'); a.add_argument('--shots', type=int, default=3); a.add_argument('--gap', type=int, default=180); a.add_argument('--first', type=int, default=0); a.add_argument('--iso', default='work/build/test.cue'); a.add_argument('--state', default='c0'); a = a.parse_args()
o = struct.unpack('<2I', script.exe()[0x800223f8-0x8000f800:][:8]); J = lambda t: 0x08000000 | (t & 0x0fffffff) >> 2
# one-shot stub at 0x80029e58 (unused debug menu): the first call goes to FUNC, later calls are the normal sound routine
stub = struct.pack('<12I', 0x3c088003, 0x8d099e90, 0, 0x15200004, 0x24090001, J(a.func), 0xad099e90, 0, *o, J(0x80022400), 0)
j = struct.pack('<II', J(0x80029e58), 0).hex(); f = bytearray(32)
for n in a.flags: f[n >> 3] |= 1 << (n & 7)
c = ['wait:10', 'load:'+a.state, 'wait:60', 'poke:0x80029e58:'+stub.hex(), 'poke:0x80029e90:00000000', 'poke:0x800223f8:'+j, 'poke:0x8006da1c:'+struct.pack('<I', a.chapter).hex()]+(['poke:0x80110d30:'+f.hex()] if a.flags else [])+(['lua:'+a.lua] if a.lua else [])+['press:CIRCLE']
for i in range(a.shots): c += (a.keys if i else [])+[f'wait:{a.gap+(0 if i else a.first)}', f'shot:{a.name}{i}']
emu.run(c, a.iso, True, 110, a.inst)
