// Studio-Cronos: the pieces of grow.py (shapes.json) put together: spacing, the two lines, the mark beside the name, the files.
// node logo.mjs write : the files here      node logo.mjs put FILE... : fills <svg class="wm"> (one line) and <svg class="sk"> (two lines, piece by piece) in the pages
import { readFileSync, writeFileSync } from 'fs';
const dir = new URL('.', import.meta.url).pathname, G = JSON.parse(readFileSync(dir + 'shapes.json')), H = 24, n = v => +v.toFixed(3);
const GAP = 4.3, K = { ST: -.7, TU: -.9, UD: .1, DI: -1, IO: -1, 'O-': -1.5, '-C': -1.5, CR: -.5, RO: -1.9, ON: -1, 'NO*': -1, 'O*S': -.9 };   // space between two letters, and what is taken from it
export const word = (t, gap = GAP) => { let x = 0; const L = []; t.forEach((c, i) => { if (i) x += gap + (K[t[i - 1] + c] || 0); L.push([G[c][1], n(x)]); x += G[c][0]; }); return { L, w: x }; };
const A = [...'STUDIO-'], B = [...'CRON', 'O*', 'S'];
const put = (l, y = 0) => l.map(([d, x], i) => `<path fill-rule="evenodd" style="--k:${i}" d="${d}" transform="translate(${x} ${y})"/>`).join('');
const plain = s => s.replace(/ style="[^"]*"/g, '');
const away = d => { const v = d.match(/-?[\d.]+/g).map(Number), m = q => v.filter((_, i) => i % 2 == q).reduce((a, b) => a + b) / (v.length / 2), x = m(0), y = m(1), r = Math.hypot(x, y); return `${n(x / r * 9)}px ${n(y / r * 9)}px`; };   // where a field comes from: straight out
/** mark: diameter D, its middle at height y. The mark is 36 across in its own numbers */
const mark = (D, y, k = 'mark') => `<g class="mk" transform="translate(${n(D / 2)} ${n(y)}) scale(${n(D / 36)})">${G[k].map((d, i) => `<path style="--k:${i};--m:${away(d)}" d="${d}"/>`).join('')}</g>`;
const line = () => { const D = H * 1.72, x = D + 11, w = word([...A, ...B]); return { box: `0 ${n(H / 2 - D / 2)} ${n(x + w.w)} ${n(D)}`, s: mark(D, H / 2, 'mark') + `<g class="ln" transform="translate(${n(x)} 0)">${put(w.L)}</g>` }; };
const two = () => { const lead = 6.4, b = word(B), a0 = word(A), a = word(A, GAP + (b.w - a0.w) / 6), h = 2 * H + lead, D = h * 1.06, x = D + 11.5; return { box: `0 ${n(h / 2 - D / 2)} ${n(x + b.w)} ${n(D)}`, s: mark(D, h / 2) + `<g class="ln" transform="translate(${n(x)} 0)">${put(a.L)}</g><g class="ln" transform="translate(${n(x)} ${H + lead})">${put(b.L)}</g>` }; };
const [, me, what, ...files] = process.argv;
if (me?.endsWith('logo.mjs') && what == 'write') {
  const svg = (f, box, c, body, bg = '') => writeFileSync(dir + f, `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${box}" role="img"><title>Studio-Cronos</title>${bg}<g fill="${c}">${plain(body)}</g></svg>\n`), w = word([...A, ...B]);
  for (const [k, c] of [['black', '#0b0806'], ['white', '#fff']]) {
    svg(`mark-${k}.svg`, '0 0 36 36', c, mark(36, 18)); svg(`word-${k}.svg`, `0 -.5 ${n(w.w)} 25`, c, put(w.L));
    svg(`line-${k}.svg`, line().box, c, line().s); svg(`stack-${k}.svg`, two().box, c, two().s);
  }
  svg('icon.svg', '0 0 40 40', '#f3efe6', `<g transform="translate(3 3)">${mark(34, 17, 'small')}</g>`, '<rect width="40" height="40" fill="#0b0806"/>');
}
if (me?.endsWith('logo.mjs') && what == 'put') {
  const wm = `<svg class="wm" viewBox="${line().box}" aria-hidden="true">${plain(line().s)}</svg>`, sk = `<svg class="sk" viewBox="${two().box}" aria-hidden="true">${two().s}</svg>`;
  for (const f of files) writeFileSync(f, readFileSync(f, 'utf8').replace(/<svg class="wm"[^]*?<\/svg>/g, () => wm).replace(/<svg class="sk"[^]*?<\/svg>/g, () => sk));
}
