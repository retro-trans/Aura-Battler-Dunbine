"""Disassembler / cross-reference helper for the game EXE.
  python tools/exe.py dis ADDR [COUNT]      disassemble
  python tools/exe.py func ADDR             disassemble the function containing ADDR
  python tools/exe.py xref ADDR             code that builds ADDR (lui+addiu/lw/..) or jumps to it, and words equal to it
  python tools/exe.py imm VALUE             instructions that use a 16-bit immediate
"""
import struct, sys, os
import capstone
BASE = 0x80010000 - 0x800
PATH = os.path.join(os.path.dirname(__file__), '..', 'work', 'source', 'disc', 'SLPS_023.90')
exe = open(PATH, 'rb').read()
md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 | capstone.CS_MODE_LITTLE_ENDIAN)
W = struct.unpack('<%dI' % (len(exe)//4), exe)
def w(a): return W[(a-BASE)//4]
def line(a):
    x = w(a)
    for i in md.disasm(struct.pack('<I', x), a): return f'{a:08x} {x:08x} {i.mnemonic} {i.op_str}'
    return f'{a:08x} {x:08x} .word'
def func(a):
    s = a
    while s > 0x80010000 and not (w(s-8) == 0x03e00008): s -= 4
    e = a
    while w(e) != 0x03e00008: e += 4
    return s, e+8
def s16(v): return v-0x10000 if v & 0x8000 else v
def refs():
    """yield (pc, address) for lui-based address formation, register tracked linearly"""
    r = {}
    for i, x in enumerate(W):
        a = BASE+i*4; op = x >> 26; rs = x >> 21 & 31; rt = x >> 16 & 31; im = x & 0xffff
        if op == 15: r[rt] = im << 16; continue
        if rs in r and op in (9, 13, 32, 33, 35, 36, 37, 40, 41, 43):
            v = (r[rs] + s16(im)) & 0xffffffff if op != 13 else r[rs] | im
            yield a, v, op
            if op in (9, 13):
                if rt != rs: r[rt] = v
                else: r[rt] = v
            elif op < 40 and rt in r: del r[rt]
        elif op in (9, 13, 32, 33, 35, 36, 37) and rt in r: del r[rt]
        if x == 0x03e00008: r = {}
if __name__ == '__main__':
    c, v = sys.argv[1], int(sys.argv[2], 0)
    if c == 'dis':
        for k in range(int(sys.argv[3], 0) if len(sys.argv) > 3 else 40): print(line(v+4*k))
    elif c == 'func':
        s, e = func(v)
        for a in range(s, e, 4): print(line(a))
    elif c == 'xref':
        for a, t, op in refs():
            if t == v: print('ref', line(a))
        for i, x in enumerate(W):
            a = BASE+i*4
            if x == v: print('word %08x' % a)
            if x >> 26 in (2, 3) and ((x & 0x3ffffff) << 2 | 0x80000000) == v: print('jmp', line(a))
    elif c == 'imm':
        for i, x in enumerate(W):
            if x & 0xffff == v and 1 < x >> 26 < 44: print(line(BASE+i*4))
