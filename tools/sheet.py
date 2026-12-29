"""Contact sheet of emulator shots: python tools/sheet.py OUT.png NAME [NAME ...]"""
import sys, os
from PIL import Image, ImageDraw
from paths import ROOT
S = os.path.join(ROOT, 'work', 'emulator', 'shots')
n = sys.argv[2:]; c = 3 if len(n) > 4 else 2
W, H = 640, 480
if len(n) > 4: W, H = 480, 360
if len(n) > 9: W, H, c = 320, 240, 4 if len(n) < 25 else 5
im = Image.new('RGB', (c*W, ((len(n)+c-1)//c)*(H+14)))
for i, x in enumerate(n):
    a = Image.open(os.path.join(S, x+'.png')).resize((W, H)); im.paste(a, (i % c*W, i//c*(H+14)+14)); ImageDraw.Draw(im).text((i % c*W+4, i//c*(H+14)+1), x, fill='yellow')
im.save(os.path.join(S, sys.argv[1]))
