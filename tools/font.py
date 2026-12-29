"""Build the proportional ASCII font from the game's own full-width Latin glyphs.
Output: 95 glyphs x 11 bytes (8 px rows) for 0x20..0x7e, then 95 advance widths. Used by tools/asm/vwf.asm and textfit.
Remapped codes: ^ = ellipsis, _ = em dash.
"""
import struct, sys, os
from paths import ROOT
B = 0x8006dc10-0x8000f800
def _exe(): return open(os.path.join(ROOT, 'work', 'source', 'disc', 'SLPS_023.90'), 'rb').read()
def make():
    e = _exe(); T = [struct.unpack_from('<HH', e, 0x8006db44-0x8000f800+4*i) for i in range(19)]
    def wide(c):
        k = [b+c-a for a, b in T if c >= a][-1]; o = B+22*k; return [e[o+2*y] << 8 | e[o+2*y+1] for y in range(11)]
    P = {
        "'": ['', 'X', 'X', 'X'], '"': ['', 'X.X', 'X.X', 'X.X'],
        '^': ['']*9+['X.X.X'], '_': ['']*5+['XXXXXXX'], '-': ['']*5+['XXXX'], '~': ['']*4+['.XX..X', 'X..XX.'],
        ',': ['']*8+['.X', '.X', 'X.'], '.': ['']*8+['XX', 'XX'], ':': ['']*4+['XX', 'XX', '', '', 'XX', 'XX'], ';': ['']*4+['.X', '.X', '', '', '.X', '.X', 'X.'],
        '!': ['']+['X']*6+['', 'X', 'X'], '/': ['', '....X', '....X', '...X', '...X', '..X', '.X', '.X', 'X', 'X'], '\\': ['', 'X', 'X', '.X', '.X', '..X', '...X', '...X', '....X', '....X'],
        '(': ['..X', '.X', '.X', 'X', 'X', 'X', 'X', '.X', '.X', '..X'], ')': ['X', '.X', '.X', '..X', '..X', '..X', '..X', '.X', '.X', 'X'],
        '[': ['XXX', 'X', 'X', 'X', 'X', 'X', 'X', 'X', 'X', 'X', 'XXX'], ']': ['XXX']+['..X']*9+['XXX'],
        '+': ['']*3+['..X', '..X', 'XXXXX', '..X', '..X'], '=': ['']*4+['XXXXX', '', '', 'XXXXX'],
        '<': ['', '', '...X', '..X', '.X', 'X', '.X', '..X', '...X'], '>': ['', '', 'X', '.X', '..X', '...X', '..X', '.X', 'X'],
        '*': ['']*3+['X.X', '.X', 'X.X'], '`': ['', 'X', '.X'], 'I': ['']+['X']*9, 'i': ['', 'X', 'X', '']+['X']*6, 'l': ['']+['X']*9, '|': ['X']*11,
        '#': ['', '.X.X', '.X.X', 'XXXXX', '.X.X', '.X.X', 'XXXXX', '.X.X', '.X.X'], '%': ['', 'XX...X', 'XX..X', '....X', '...X', '..X', '.X', '.X..XX', 'X...XX'],
        '&': ['', '.XX', 'X..X', 'X..X', '.XX', '.X..X', 'X.X.X', 'X..X', 'X..XX', '.XX..X'], '@': ['', '.XXXX', 'X....X', 'X..X.X', 'X.XX.X', 'X.XX.X', 'X..XX', 'X', '.XXXX'],
        '{': ['..X', '.X', '.X', '.X', '.X', 'X', '.X', '.X', '.X', '.X', '..X'], '}': ['X', '.X', '.X', '.X', '.X', '..X', '.X', '.X', '.X', '.X', 'X'],
        '$': ['..X', '.XXX', 'X.X.X', 'X.X', '.XXX', '..X.X', '..X.X', 'X.X.X', '.XXX', '..X'], '1': ['', '..X', '.XX']+['..X']*7, '4': ['', '....X', '...XX', '..X.X', '..X.X', '.X..X', 'X...X', 'XXXXXX', '....X', '....X'], 't': ['', '.X', '.X', '.X', 'XXXX', '.X', '.X', '.X', '.X', '..XX'],
        'f': ['', '..XX', '.X', '.X', 'XXXX', '.X', '.X', '.X', '.X', '.X'], 'M': ['', 'X.....X', 'XX...XX', 'XX...XX', 'X.X.X.X', 'X.X.X.X', 'X..X..X', 'X..X..X', 'X.....X', 'X.....X'],
        'W': ['', 'X.....X', 'X.....X', 'X..X..X', 'X..X..X', 'X..X..X', 'X.X.X.X', 'XX...XX', '.X...X', '.X...X'], 'w': ['']*4+['X.....X', 'X..X..X', 'X..X..X', 'X.X.X.X', '.X...X', '.X...X'],
        'T': ['', 'XXXXXXX']+['...X']*8, 'G': ['', '..XXX', '.X...X', 'X', 'X', 'X..XXX', 'X....X', 'X....X', '.X..XX', '..XX.X'], 'Q': ['', '..XXX', '.X...X', 'X.....X', 'X.....X', 'X.....X', 'X.....X', 'X...X.X', '.X...X', '..XXX.X'],
    }
    g, w = b'', b''
    for c in range(0x20, 0x7f):
        ch = chr(c)
        if ch == ' ': rows, n = [0]*11, 3
        elif ch in P:
            r = [x.ljust(8, '.') for x in P[ch]]+['.'*8]*(11-len(P[ch])); rows = [int(x.replace('X', '1').replace('.', '0'), 2) for x in r]
            n = max(len(x) for x in P[ch])
            if ch == '1': n = 6                  # all digits have the same advance
        else:
            r = wide(int.from_bytes(chr(c+0xfee0).encode('cp932'), 'big')); L = min(16-x.bit_length() for x in r if x)
            rows = [(x << L & 0xffff) >> 8 for x in r]; n = max(16-L-((x & -x).bit_length()-1) for x in r if x)
            assert n <= 8, ch
        if n == 1: rows = [x >> 1 for x in rows]; n = 2      # one pixel of air on both sides
        assert n < 8, ch
        g += bytes(rows); w += bytes([n+1])
    return g, w
G, WIDTHS = make()
def width(s): return sum(WIDTHS[ord(c)-32] for c in s)
if __name__ == '__main__':
    open(sys.argv[1], 'wb').write(G+WIDTHS+b'\0'); print('font', len(G+WIDTHS), 'avg lower', sum(WIDTHS[65:91])/26)
