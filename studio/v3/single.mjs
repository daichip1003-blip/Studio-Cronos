// The whole site as one page, for a place where walking from file to file is not possible. node single.mjs OUTDIR CLOCKURL OLDURL
import { readFileSync as R, writeFileSync as W, mkdirSync, cpSync } from 'node:fs';
const [out, clock, old] = process.argv.slice(2), here = new URL('.', import.meta.url), read = f => R(new URL(f, here), 'utf8'), game = 'https://daichip1003-blip.github.io/Studio-Cronos/';
const subs = ['orekaku', 'project-02', 'studio'], main = s => s.slice(s.indexOf('<main'), s.indexOf('</main>') + 7);
let I = read('index.html');
const inner = subs.map(n => main(read(n + '.html')).replace('id="main"', `id="p-${n}" hidden`).replaceAll(' autoplay', '')).join('\n').replaceAll('fetchpriority="high"', 'loading="lazy"');
I = I.replace('</main>', '</main>\n' + inner).replace('href="top.css">', 'href="top.css"><link rel="stylesheet" href="page.css"><link rel="stylesheet" href="single.css">').replace('<script src="top.js"></script>', '<script src="top.js"></script><script src="single.js"></script>')
  .replace(/href="(orekaku|project-02|studio)\.html"/g, 'href="#p-$1"').replaceAll('href="index.html#', 'href="#').replaceAll('href="index.html"', 'href="#film"').replaceAll('../../index.html', game).replaceAll('../next/index.html', clock).replaceAll('../v2/index.html', old);
mkdirSync(out, { recursive: true }); W(out + '/index.html', I);
W(out + '/single.css', `main[hidden]{display:none}.sub header:not(.open){background:#0b0806e8}body.sub.sub.sub>header .brand .wm{opacity:1}\n`);
W(out + '/single.js', `'use strict';
/* walks between the parts of the site inside one page: #p-name is an inner page, anything else is on the first one */
{
  const M = [...document.querySelectorAll('body>main')], calm = matchMedia('(prefers-reduced-motion: reduce)').matches, first = M[0], reel = document.querySelector('.shots video'); let y0 = 0, hit = 0;
  addEventListener('click', e => { if (e.target.closest('a[href^="#"]')) hit = performance.now(); }, true);   // a link leads to its place, the back button to where we were
  const show = () => { if (!first.hidden && document.getElementById(location.hash.slice(1))?.hidden) y0 = scrollY; const back = performance.now() - hit > 900; const id = location.hash.slice(1), m = M.find(m => m.id == id && m != first) || first, moved = m.hidden || m == first && M.some(x => x != first && !x.hidden);
    const go = () => { for (const x of M) x.hidden = x != m; document.body.classList.toggle('sub', m != first); document.documentElement.style.scrollBehavior = 'auto'; dispatchEvent(new Event('resize')); const t = m == first && id && document.getElementById(id); scrollTo(0, 0); if (m == first && back && y0) scrollTo(0, y0); else if (t) t.scrollIntoView(); document.documentElement.style.scrollBehavior = ''; };
    if (!moved) return; if (document.startViewTransition && !calm) { const v = document.startViewTransition(go); v.ready.catch(() => { }); v.finished.catch(() => { }); } else go(); };
  addEventListener('hashchange', show); show();
  if (reel) { if (calm) reel.controls = true; else new IntersectionObserver(([e]) => e.isIntersecting ? reel.play().catch(() => { }) : reel.pause()).observe(reel); }
}
`);
for (const f of ['top.css', 'top.js', 'page.css', 'media', 'brand']) cpSync(new URL(f, here), out + '/' + f, { recursive: true });
