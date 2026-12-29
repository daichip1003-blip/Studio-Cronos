"""The year as the page loads it. python join.py GRADEDDIR tall|wide MEDIADIR  -  around dawn and dusk the light changes hands between sun and moon; the camera stands still, so those pictures melt into each other"""
import sys, numpy as np
from PIL import Image
d, k, m = sys.argv[1:4]; N = 72; P = [np.asarray(Image.open(f'{d}/{k}_{i:04d}.jpg')).astype('f') for i in range(N)]
Q = list(P)
for i in range(N):
    far = min(abs(i - 5.5), abs(i - 66.5)); s = 1.9 * max(0., 1 - max(0., far - 1.5) / 3.5)   # widest at the hand-over, nothing five pictures away
    if s > .3: w = [np.exp(-.5 * (j / s) ** 2) for j in range(-5, 6)]; a = sum(P[(i + j) % N] * q for j, q in zip(range(-5, 6), w)) / sum(w); Q[i] = a
for i in range(N):
    Image.fromarray(np.clip(Q[i] + .5, 0, 255).astype('u1')).save(f'{m}/year/{k}-{i:02d}.webp', quality=60, method=6)
Image.open(f'{d}/{k}_0009.jpg').save(f'{m}/year-{k}.webp', quality=70, method=6)
