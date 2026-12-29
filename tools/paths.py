"""Shared project paths."""
import glob, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SHA1 = '56d2ce2d817407a863056f4b6b95176897b35aa3'      # original image, SLPS-02390 (Rev 1)
def original(ext='.bin'):
    for d in ('work/source', 'work/output', 'work/output/extracted', 'incoming'):
        for f in glob.glob(os.path.join(glob.escape(ROOT), d, '*(Japan) (Rev 1)'+ext)):
            if os.path.exists(f[:-4]+'.bin'): return f
    raise SystemExit('original image not found')
