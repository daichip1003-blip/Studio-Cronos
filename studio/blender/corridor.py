"""Mood picture for the 3D horror idea: a school corridor at night, one lamp left. python corridor.py OUT W H SPP"""
import sys, math, random, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out, W, H, spp = sys.argv[1], *map(int, sys.argv[2:5])
s = reset(w=W, h=H, spp=spp)
s.view_settings.exposure = 1.15
s.cycles.max_bounces, s.cycles.diffuse_bounces = 7, 4
AIR = dict(lit=(.012, .016, .015), dark=(.004, .005, .006), toward=(0, 1, 0), tight=4)
world(**AIR, strength=.4)
F = dict(fog=AIR, near=9, far=44, power=1.2)
wall = fogged('wall', (.20, .205, .17), .82, 0, bump=.35, scale=2.6, **F)
dado = fogged('dado', (.045, .085, .072), .55, 0, bump=.3, scale=3, **F)
floor = fogged('floor', (.075, .055, .038), .17, 0, bump=.10, scale=1.6, **F)
ceil = fogged('ceil', (.12, .12, .11), .9, 0, bump=.3, scale=2, **F)
wood = fogged('wood', (.12, .062, .030), .5, 0, bump=.3, scale=5, **F)
dark = fogged('dark', (.006, .007, .008), .25, 0, **F)
metal = fogged('metal', (.10, .10, .10), .35, .9, bump=.2, **F)
night = fogged('night', (.01, .012, .016), .06, 0, emit=((.10, .20, .30), .10), **F)
lampm = fogged('lamp', (1, .9, .7), .5, 0, emit=((1, .72, .38), 26), **F)
red = fogged('red', (.5, .02, .01), .4, 0, emit=((1, .05, .015), 3.2), **F)
random.seed(4)
L = 46
box('floor', floor, (3.2, L, .1), (0, L/2 - 3, -.05))
box('ceil', ceil, (3.2, L, .1), (0, L/2 - 3, 2.85))
for x in (-1.65, 1.65):
    box('low', dado, (.1, L, 1.0), (x, L/2 - 3, .5))
    box('rail', wood, (.14, L, .07), (x * .99, L/2 - 3, 1.02))
box('high', wall, (.1, L, 1.9), (-1.65, L/2 - 3, 1.95))
for i in range(11):                                   # windows on the right, classrooms on the left
    y = i * 4 - 1
    box('post', wood, (.2, .16, 1.9), (1.62, y, 1.95), bevel=.01)
    box('glass', night, (.02, 3.84, 1.35), (1.66, y + 2, 1.75))
    box('head', wall, (.1, 3.84, .5), (1.65, y + 2, 2.65))
    for k in (.98, 1.96, 2.94): box('bar', wood, (.07, .05, 1.35), (1.63, y + k, 1.75))
    box('bar', wood, (.07, 3.84, .05), (1.63, y + 2, 1.95))
    box('beam', ceil, (3.2, .22, .16), (0, y, 2.74), bevel=.01)
    d = y + 1.1
    gap = .55 if i == 2 else 0                        # one door has been left open
    box('hole', dark, (.06, 1.7, 2.05), (-1.62, d + .1, 1.03))
    for j, o in ((0, 0), (1, gap)):
        dy = d - .33 + j * .85 - o
        box('door', wood, (.05, .84, 2.02), (-1.58 + j * .03, dy, 1.02), bevel=.008)
        box('pane', night, (.055, .56, .62), (-1.575 + j * .03, dy, 1.48))
    box('frame', wood, (.12, 1.9, .1), (-1.6, d + .1, 2.1))
    box('plate', wall, (.45, .03, .17), (-1.32, d - .95, 2.28), bevel=.005)
box('end', wall, (3.2, .1, 2.9), (0, 40, 1.4))
# the lamp that still burns, far in; one hangs crooked nearer by
for y, on, r in [(3.2, 0, .0), (8.4, 0, .16), (17.5, 1, 0), (27, 0, 0)]:
    box('case', metal, (.22, 1.25, .06), (0, y, 2.62 - r * 2.2), (r, r * .5, 0), .01)
    box('tube', lampm if on else dark, (.05, 1.15, .05), (0, y, 2.56 - r * 2.2), (r, r * .5, 0))
light('AREA', 60, (0, 17.5, 2.5), (0, 17.5, 0), .9, (1, .72, .40))
light('POINT', 7, (0, 17.4, 1.9), size=.3, color=(1, .70, .40))
for i in (0, 1, 2, 4, 6): light('AREA', 26, (4.6, i * 4 + 1.4, 3.6), (-1, i * 4 + 1.0, .2), 1.6, (.42, .68, 1))
# a clock on the wall, its hand the only colour here; a chair in the middle that nobody put there
c = ring('face', wall, .0001, .27, .05, seg=64, bevel=.004); c.location, c.rotation_euler = (1.50, 5.0, 2.38), (0, 0, math.pi / 2)
def chair(p, r):
    e = bpy.data.objects.new('chair', None); bpy.context.collection.objects.link(e); e.location, e.rotation_euler = p, (0, 0, r)
    P = [box('seat', wood, (.40, .38, .025), (0, 0, .43), bevel=.008), box('back', wood, (.38, .02, .16), (0, .19, .76), bevel=.006)]
    for x in (-.17, .17):
        P += [box('l', metal, (.024, .024, .43), (x, -.16, .215)), box('l', metal, (.024, .024, .84), (x, .19, .42)), box('l', metal, (.024, .36, .024), (x, .01, .40))]
    for o in P: o.parent = e
chair((.16, 9.2, 0), -.38)
for i in range(16):                                   # loose sheets on the boards
    y = random.uniform(1.5, 15); box('paper', wall, (.21, .297, .002), (random.uniform(-1.3, 1.3), y, .004 + i * .0004), (0, 0, random.uniform(0, 6)))
# far down, just under the light: somebody, turned away
q = Vector((-.42, 21.5, 0))
cone('skirt', dark, .27, .15, .95, q + Vector((0, 0, .72))); cone('chest', dark, .16, .13, .42, q + Vector((0, 0, 1.26)))
ball('hair', dark, .135, q + Vector((0, 0, 1.56)), (1, 1, 1.25))
for x in (-.07, .07): box('leg', dark, (.07, .08, .5), q + Vector((x, 0, .2)))
sg = box('sign', red, (.44, .05, .16), (.95, 13.0, 2.50), bevel=.01)
light('POINT', 3.0, (.95, 12.7, 2.35), size=.1, color=(1, .10, .03))
camera((-.28, -.6, 1.28), (.05, 14, 1.36), 21)
os.makedirs(out, exist_ok=True)
render(f'{out}/corridor_{W}.png')
