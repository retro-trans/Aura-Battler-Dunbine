"""PS1 MODE2/2352 image access: ISO9660 listing, file read, sector write with EDC/ECC.

  python tools/psxdisc.py ls  IMAGE.bin
  python tools/psxdisc.py x   IMAGE.bin OUTDIR
"""
import os, struct, sys

SEC = 2352

def _tables():
    edc = []; f = [0]*256; b = [0]*256
    for i in range(256):
        e = i
        for _ in range(8): e = (e >> 1) ^ (0xD8018001 if e & 1 else 0)
        edc.append(e)
        j = (i << 1) ^ (0x11D if i & 0x80 else 0)
        f[i] = j; b[i ^ j] = i
    return edc, f, b
EDC, ECCF, ECCB = _tables()

def edc(data):
    e = 0
    for c in data: e = (e >> 8) ^ EDC[(e ^ c) & 255]
    return e

def _ecc(src, majc, minc, majm, mini):
    out = bytearray(majc*2); size = majc*minc
    for maj in range(majc):
        idx = (maj >> 1)*majm + (maj & 1); a = b = 0
        for _ in range(minc):
            t = src[idx]; idx += mini
            if idx >= size: idx -= size
            a ^= t; b ^= t; a = ECCF[a]
        a = ECCB[ECCF[a] ^ b]
        out[maj] = a; out[maj+majc] = a ^ b
    return out

def seal(sector):
    """Recompute EDC/ECC of a mode-2 sector (bytearray, 2352)."""
    s = bytearray(sector)
    if s[18] & 0x20:                                   # form 2
        s[2348:2352] = struct.pack('<I', edc(s[16:2348])); return s
    s[2072:2076] = struct.pack('<I', edc(s[16:2072]))
    hdr = bytes(s[12:16]); s[12:16] = b'\0'*4          # address is zeroed for mode 2 ECC
    s[2076:2248] = _ecc(s[12:], 86, 24, 2, 86)
    s[2248:2352] = _ecc(s[12:], 52, 43, 86, 88)
    s[12:16] = hdr
    return s

class Disc:
    def __init__(self, path, mode='rb'):
        self.cache = None; self.f = open(path, mode); self.nsec = os.path.getsize(path)//SEC
    def raw(self, lba):
        self.f.seek(lba*SEC); return self.f.read(SEC)
    def data(self, lba, n=1):
        self.f.seek(lba*SEC); b = self.f.read(SEC*n)
        return b''.join(b[i*SEC+24:i*SEC+2072] for i in range(n))
    def write_data(self, lba, data):
        """Replace the 2048-byte user data of form-1 sectors."""
        for i in range(0, len(data), 2048):
            s = bytearray(self.raw(lba+i//2048)); d = data[i:i+2048].ljust(2048, b'\0')
            assert not s[18] & 0x20, 'form 2 sector'
            if s[24:2072] != d:
                s[24:2072] = d; self.f.seek((lba+i//2048)*SEC); self.f.write(self.cache.get(bytes(s), lambda: seal(s)) if self.cache else seal(s))
    def files(self):
        p = self.data(16); r = p[156:190]
        yield from self._dir(struct.unpack('<I', r[2:6])[0], struct.unpack('<I', r[10:14])[0], '')
    def _dir(self, lba, size, pre):
        d = self.data(lba, (size+2047)//2048); o = 0
        while o < len(d):
            n = d[o]
            if n == 0: o = (o//2048+1)*2048; continue
            r = d[o:o+n]; nm = r[33:33+r[32]]; l, = struct.unpack('<I', r[2:6]); s, = struct.unpack('<I', r[10:14])
            if nm not in (b'\0', b'\1'):
                name = pre+nm.decode('ascii').split(';')[0]
                yield name, l, s, bool(r[25] & 2), lba*2048+o
                if r[25] & 2: yield from self._dir(l, s, name+'/')
            o += n
    def read(self, name):
        for n, l, s, d, _ in self.files():
            if n == name: return self.data(l, (s+2047)//2048)[:s]
        raise KeyError(name)

if __name__ == '__main__':
    d = Disc(sys.argv[2])
    if sys.argv[1] == 'ls':
        print('sectors', d.nsec, d.data(16)[8:72])
        for n, l, s, isd, _ in d.files():
            print(f"{l:7d} {s:10d} {'D' if isd else 'x' if not isd and d.raw(l)[18] & 0x64 != 0 else ' '} {n}  sub={d.raw(l)[18]:02x}")
    else:
        for n, l, s, isd, _ in d.files():
            p = os.path.join(sys.argv[3], n)
            if isd: os.makedirs(p, exist_ok=True); continue
            os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
            open(p, 'wb').write(d.data(l, (s+2047)//2048)[:s])
