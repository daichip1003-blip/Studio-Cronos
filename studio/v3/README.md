# Studio-Cronos, first page, third version
Two roots, always together: the field (sow, grow, reap) and time (it lasts). The mark: three sickles, one inside the other - a C, a moon, the rings of a tree - around one grain.

- `index.html` `top.css` `top.js` - the page. No library: everything heavy is rendered beforehand, so a phone only has to play it.
- `orekaku.html` `project-02.html` `studio.html` `page.css` `page.js` - the inner pages, written by `node pages.mjs` (header, menu and foot come from `index.html`).
- `single.mjs` - puts the whole site into one page, for places where one cannot walk from file to file.
- `blender/` - the pictures. `world.py` (sky, wheat, earth, mark), `film.py` (the opening, 10.5 s), `year.py` (72 pictures the finger turns), `still.py` (the blade), `corridor.py` (Project 02), `grade.py` (glow, shafts of light, colour), `sound.py`. Needs `pip install bpy==5.2.6 numpy pillow OpenEXR`.
- `media/` - what the page loads.

The myth and our reading of it are kept apart on the page: Cronos carries a sickle and was honoured at harvest; Chronos, time, is someone else. Joining the two is the studio's own idea.
`../v2/` (the clock) and the older pages stay for comparison.
