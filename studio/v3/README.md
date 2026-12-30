# Studio-Cronos, first page, third version
Two roots, always together: the field (sow, grow, reap) and time (it lasts). The page tells it wider: nature begins, spreads, people notice, till, make, hand on, and it outlasts them.

- `brand/` - the logo. `logo.mjs` draws it from numbers: a square stone with two cuts. The slab above is the sky, the slab below the earth, between them what grows; Cronos parted sky and earth with a sickle, and the cuts are that stroke. Turned half round it is the same. The name begins and ends with it. `node brand/logo.mjs write` writes the files (black, white, one line, two lines, mark, icon), `node brand/logo.mjs put index.html` puts it into the page. It never appears inside a picture.
- `index.html` `top.css` `top.js` - the page. No library: everything heavy is rendered beforehand, so a phone only has to play it. Nothing is pinned to the scroll and nothing waits for a gesture.
- `orekaku.html` `project-02.html` `studio.html` `page.css` `page.js` - the inner pages, written by `node pages.mjs` (header, menu and foot come from `index.html`).
- `wrap.mjs` - marks where Japanese lines may break (needs `npm i budoux`); run it over the four pages after every change of text.
- `single.mjs` - puts the whole site into one page, for places where one cannot walk from file to file.
- `blender/` - the pictures. `ages.py` (the opening film: `reel`, seven shots, and the six pictures of the story: `still`; what is close to the lens is in `near.py`), `world.py` (sky, wheat, earth, iron), `film.py` (small helpers, the first sunrise), `still.py` (the blade), `corridor.py` (Project 02), `grade.py` (glow, shafts of light, colour), `sound.py`, `finish.sh` (frames to films). `story.py` `year.py` `melt.py` `join.py` made the version before. Needs `pip install bpy==5.2.6 numpy pillow OpenEXR`.
- `media/` - what the page loads.

The myth and our reading of it are kept apart on the page: Cronos carries a sickle and was honoured at harvest; Chronos, time, is someone else. Joining the two is the studio's own idea.
`../v2/` (the clock) and the older pages stay for comparison.
