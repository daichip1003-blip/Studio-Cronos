"""The picture of the title screen: the nine who were there from the start, together. python3 src/titlepic.py -> assets/gt_all.webp (needs Pillow)"""
import os
from PIL import Image, ImageFilter, ImageChops
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', '')
W, H = 2100, 1080
# who, middle of the figure, height, foot line, how dark. the ones behind come first
G = [('m', 500, 860, 985, .74), ('a', 1590, 880, 985, .74), ('i', 760, 900, 990, .80), ('e', 1335, 860, 985, .78),
     ('y', 1850, 800, 1030, .92), ('o', 255, 770, 1035, .92), ('r', 1500, 800, 1050, 1), ('p', 1190, 800, 1060, 1), ('k', 900, 880, 1075, 1)]
out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for c, x, h, y, l in G:
    a = Image.open(A + f'A_{c}.webp').convert('RGBA'); a = a.crop(a.getbbox()); a = a.resize((round(a.width * h / a.height), h), Image.LANCZOS)
    if l < 1: r, g, b, al = a.split(); a = Image.merge('RGBA', (*[q.point(lambda v: int(v * l)) for q in (r, g, b)], al))
    p = Image.new('RGBA', (W, H), (0, 0, 0, 0)); p.paste(a, (round(x - a.width / 2), y - h))
    s = p.getchannel('A').filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .55)); s = ImageChops.multiply(s, out.getchannel('A')); d = Image.new('RGBA', (W, H), (4, 5, 10, 0)); d.putalpha(s)   # a soft shadow on whoever stands behind
    e = p.getchannel('A').filter(ImageFilter.MaxFilter(7)); k = Image.new('RGBA', (W, H), (8, 8, 12, 0)); k.putalpha(e)
    out = Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(out, d), k), p)
out.save(A + 'gt_all.webp', quality=86, method=6); print(os.path.getsize(A + 'gt_all.webp') // 1024, 'KB')
