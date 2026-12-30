"""Where the night of story.py meets the sunrise of film.py the mark stands still and only the light changes: twelve pictures of one melting into the other. python melt.py DONE_DIR tall|wide"""
import sys, os
from PIL import Image
d, k = sys.argv[1:3]; N = 12; A = 228
for i in range(N):
    q = (i + 1) / (N + 1); q = q * q * (3 - 2 * q); n = A + i; a, b = Image.open(f'{d}/story/{k}_{min(n, 233):04d}.jpg'), Image.open(f'{d}/dawn/{k}_{max(n - 42, 192):04d}.jpg'); o = f'{d}/run/{n:04d}.jpg'
    if os.path.lexists(o): os.remove(o)   # a link to one of the two
    Image.blend(a, b, q).save(o, quality=95, subsampling=0)
