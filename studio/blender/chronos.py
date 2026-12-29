"""Key visual: great rings of time turn around a hand that stands still.
python chronos.py OUT wide|tall W H SPP FIRST LAST  -  frames 0..LOOP-1 make a loop without a seam (each ring moves on by whole teeth)."""
import sys, math, random, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out, shape, W, H, spp, first, last = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:8])
LOOP = 24
s = reset(w=W, h=H, spp=spp)
s.cycles.adaptive_threshold = .02 if last == first else .05
AIR = dict(lit=(1.7, 1.22, .78), dark=(.030, .036, .040), toward=(0, 44, 6), tight=15)
world(**AIR)
F = dict(fog=AIR, near=24, far=250, power=1.1)
iron = fogged('iron', (.050, .045, .038), .38, .9, bump=.30, scale=1.1, **F)
stone = fogged('stone', (.055, .052, .048), .8, 0, bump=.6, scale=1.4, **F)
red = fogged('red', (.72, .05, .015), .35, .1, emit=((1, .045, .01), 1.5), fog=AIR, near=22, far=900)
black = fogged('black', (.012, .012, .012), .7, 0, **F)
water = fogged('water', (.02, .021, .021), .045, 0, bump=.035, scale=.55, **F)

C = Vector((0, 40, 7.5))
parts = []
def add(o, tilt, teeth, d, step=1):
    o.location = C
    o.rotation_mode = 'QUATERNION'
    from mathutils import Euler, Quaternion
    parts.append((o, Euler(tilt).to_quaternion(), math.tau / teeth * step * d))
    return o
# the great wheel, a toothed crown and a dial of sixty marks
add(ring('great', iron, 15.2, 17.4, 1.7, teeth=60, tooth=1.15, bevel=.07), (0, 0, .30), 60, 1)
add(ring('lip', iron, 14.6, 15.25, 2.5, seg=300, bevel=.09), (0, 0, .30), 60, 1)
for i in range(60):
    big = i % 5 == 0
    o = box('m', iron, (.34 if big else .13, 2.15, 1.5 if big else .75), bevel=.03)
    o.parent = parts[0][0]
    a = i / 60 * math.tau
    r = 16.35
    o.location, o.rotation_euler = (math.cos(a) * r, 0, math.sin(a) * r), (0, math.pi / 2 - a, 0)
for i in range(12):
    o = ring('bolt', iron, .16, .42, 2.1, seg=20, bevel=.03); o.parent = parts[0][0]
    a = (i + .5) / 12 * math.tau; o.location = (math.cos(a) * 16.35, 0, math.sin(a) * 16.35)
add(ring('mid', iron, 11.6, 12.7, 1.1, teeth=48, tooth=.62, bevel=.05), (.16, 0, -.62), 48, -1)
add(ring('mid2', iron, 9.55, 10.05, 2.3, teeth=72, tooth=.28, bevel=.04), (1.02, .12, .2), 72, 1, 2)
add(ring('in', iron, 7.0, 7.75, .8, teeth=36, tooth=.55, bevel=.04), (.25, .35, .95), 36, -1)
add(ring('in2', iron, 4.7, 5.0, 1.3, teeth=40, tooth=.2, bevel=.03), (1.25, -.5, .4), 40, 1)
# the hand that does not move
hand = cone('hand', red, .36, .075, 15.6, C + Vector((0, -1.6, 6.2)), seg=4)
cone('tail', red, .36, .2, 3.2, C + Vector((0, -1.6, -3.1)), rot=(math.pi, 0, 0), seg=4)
h = ring('hub', iron, .35, 1.15, 2.2, seg=64, bevel=.06); h.location = C + Vector((0, -1.2, 0))
h = ring('hub2', red, .0001, .34, 2.6, seg=48, bevel=.03); h.location = C + Vector((0, -1.3, 0))
# still water, a causeway and what is left standing
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=600); obj('sea', bm, water)
random.seed(11)
for i in range(9):
    box('step', stone, (2.5 - i * .02, 1.9, .5), (random.uniform(-.1, .1), 5.5 + i * 2.5, -.12), (random.uniform(-.02, .02), random.uniform(-.03, .03), random.uniform(-.06, .06)), .06)
for x, y, z, r in [(-19, 50, 16, 1.5), (-25, 64, 25, 1.9), (24, 58, 21, 1.8), (31, 80, 34, 2.4), (-40, 92, 40, 3), (17, 34, 4.2, 1.1), (-13.5, 27, 2.6, .9), (52, 112, 50, 4), (-66, 130, 60, 5)]:
    box('pillar', stone, (r * 1.5, r * 1.5, z * 2), (x, y, 0), (random.uniform(-.05, .05), random.uniform(-.06, .06), random.uniform(0, 1)), .12)
    box('cap', stone, (r * 2, r * 2, r * .5), (x, y, z), (random.uniform(-.05, .05), random.uniform(-.06, .06), random.uniform(0, 1)), .1)
# somebody, for the measure of it
P = Vector((.1, 20.4, .13))
cone('coat', black, .40, .17, 1.18, P + Vector((0, 0, .70)))
ball('head', black, .135, P + Vector((0, 0, 1.52)), (1, 1, 1.15))
ball('sh', black, .23, P + Vector((0, 0, 1.24)), (1.05, .7, .6))
for x in (-.11, .11): box('leg', black, (.13, .15, .5), P + Vector((x, 0, .2)))
light('SUN', 5.5, (-34, 62, 40), (0, 30, 0), .03, (1, .86, .66))
light('AREA', 26000, (-30, 8, 34), tuple(C), 14, (.86, .93, 1))
light('AREA', 6000, (26, 10, 8), tuple(C), 8, (1, .8, .6))
if shape == 'tall': camera((0, -13.5, 2.5), (0, 40, 11.6), 25)
else: camera((0, -4.5, 1.7), (0, 40, 8.6), 21, (.17, 0))
os.makedirs(out, exist_ok=True)
from mathutils import Quaternion
for f in range(first, last + 1):
    for o, q, a in parts: o.rotation_quaternion = q @ Quaternion((0, 1, 0), -a * f / LOOP)
    render(f'{out}/{shape}_{f:03d}.png')
