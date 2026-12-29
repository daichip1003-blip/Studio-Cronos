"""One picture: among the ears at dusk, at the foot of the blade. python still.py OUT tall|wide HEIGHT SAMPLES"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
out, kind, H, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); tall = kind == 'tall'
sc = reset('CYCLES', int(H * (.62 if tall else 16 / 9)), H, spp); cy = sc.cycles; cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 4, 2, 3, 2; world(True); ground(500, .6, 40, 240); L, g = mark(17., 12.2); W = surface('wheat', wheat); s = L[0]
eye = np.array((-15.5, -13., 1.12)); aim = Vector((-13.2, 0, 4.4 if tall else 3.2)); w = .75 if tall else 1.35; ax = (aim.x - eye[0]) / 13.
fr = lambda P: (P[:, 1] > eye[1] + .25) & (np.abs(P[:, 0] - eye[0] - (P[:, 1] - eye[1]) * ax) < (P[:, 1] - eye[1]) * w + 1.2); d = lambda P: P[:, 1] - eye[1]
F = [Field(tufts(W, 8, 4, True, 1), rows(8, 24, .34, .16, 1, lambda P: fr(P) & (d(P) < 6))), Field(tufts(W, 5, 9, False, 2), rows(2, 60, .5, .27, 2, lambda P: fr(P) & (d(P) >= 6)))]
for f in F: f.pose(2.2, .12, 1., 1.)
sun(-.36, .13, 10., (1, .56, .24), .02, .30); set_sky(low=(.15, .055, .024), high=(.012, .014, .030), glow=(1., .42, .13), shade=(.016, .012, .018), wide=.34, near=3.4, cloud=.95, haze=-.0008, drift=.8, boil=.6, ember=.8)
light('AREA', 260, (-19, -11, 4.2), (-14, -3, 4), 2.5, (.55, .68, 1.)); c = camera((0, 0, 0), (0, 1, 0), 30); look(c, Vector(eye), aim, .03); c.data.lens = 12 / (.50 if tall else .36); c.data.dof.use_dof = True; c.data.dof.focus_distance = 1.7; c.data.dof.aperture_fstop = 2.2
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = f'{out}/{kind}_0250.exr'; os.makedirs(out, exist_ok=True); from film import note; note(sc.render.filepath, c, 0); bpy.ops.render.render(write_still=True)
