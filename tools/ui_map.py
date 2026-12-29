"""Labelled screenshots and coordinates of the main screens: python tools/ui_map.py
Source: shots in work/emulator/shots (name in SRC). Writes work/ui/screens/<id>.png and ui_map.json. Coordinates are pixels of the 640x480 capture."""
import json, os
from PIL import Image, ImageDraw
from paths import ROOT
SRC = {
 'title': ('p0', 'image 0x77f80', [('logo_subtitle', 100, 232, 440, 34), ('menu', 210, 316, 230, 104), ('copyright', 25, 430, 275, 28), ('publisher', 410, 428, 200, 28)]),
 'castle': ('v0', 'commands_a/b images, places table', [('place_banner', 140, 34, 360, 70), ('command_up', 272, 352, 96, 32), ('command_left', 222, 386, 96, 28), ('command_right', 320, 386, 96, 28), ('command_down', 272, 416, 96, 30)]),
 'save': ('v2', 'ov3', [('slot_tabs', 30, 45, 250, 32), ('mode_counter', 490, 40, 100, 44), ('file_row', 58, 92, 526, 80), ('empty_row', 58, 334, 526, 80), ('message', 128, 126, 320, 96)]),
 'choice': ('n0', 'scripts', [('speaker_name', 18, 308, 120, 24), ('dialogue', 138, 330, 456, 112), ('choice_highlight', 138, 386, 456, 28)]),
 'prologue': ('p5', 'movie 0', [('text', 90, 84, 460, 324)]),
}
def main():
    d = os.path.join(ROOT, 'work', 'ui', 'screens'); os.makedirs(d, exist_ok=True); out = {}
    for k, (s, src, E) in SRC.items():
        im = Image.open(os.path.join(ROOT, 'work', 'emulator', 'shots', s+'.png')).convert('RGB').resize((640, 480)); g = ImageDraw.Draw(im); out[k] = dict(source=src, elements=[])
        for i, (n, x, y, w, h) in enumerate(E):
            g.rectangle((x, y, x+w, y+h), outline=(255, 60, 60)); g.text((x+3, y-11 if y > 12 else y+2), f'{i} {n}', fill=(255, 255, 0), stroke_width=1, stroke_fill=(0, 0, 0)); out[k]['elements'].append(dict(id=i, name=n, x=x, y=y, w=w, h=h))
        im.save(os.path.join(d, k+'.png'))
    json.dump(out, open(os.path.join(d, 'ui_map.json'), 'w', encoding='utf-8'), indent=1)
if __name__ == '__main__': main()
