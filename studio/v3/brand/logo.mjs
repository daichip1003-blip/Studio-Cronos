// Studio-Cronos: the mark and the letters, drawn from numbers.
// The myth: Cronos parted the sky from the earth. The S is a square stone with two cuts: a slab above (sky), a slab below (earth), and between them what grows.
// Both cuts are one shape, turned half round - so the mark stands the same on its head. Nothing begins without the other ending.
const n = v => +v.toFixed(3) + '', J = (...a) => a.map(v => typeof v == 'number' ? n(v) : v).join(' ');
export const H = 24, LAW = { T: 6, t: 2.8 };   // height, stem, crossbar
export const stone = ({ w = 24, b = 3.6, m = 2, o = 12, p = .55, q = .83, r = .56, x = 0 } = {}) => {
  const h = H, L = w - m, c = [[m, b], [m + L * p, b], [m + L * q, b + (o - b) * (1 - r)], [w, o]], F = v => v.map(([u, y]) => J(x + u, y)).join(' '), R = v => v.map(([u, y]) => [w - u, h - y]);
  return J('M', x, 0, 'H', x + w, 'V', b, 'H', x + m, 'C') + ' ' + F(c.slice(1)) + J('V', h, 'H', x, 'V', h - b, 'H', x + w - m, 'C') + ' ' + F(R(c.slice(1))) + 'Z';
};
export const letters = ({ T, t } = LAW, s = {}) => {
  const box = (x, y, w, h) => J('M', x, y, 'h', w, 'v', h, 'h', -w, 'Z'), e = .3, r = H / 2 + e, el = (x, w) => J('M', x, H / 2, 'A', w / 2, r, 0, 1, 1, x + w, H / 2, 'A', w / 2, r, 0, 1, 1, x, H / 2, 'Z');
  const ow = 27, ri = r - t, at = (a, b, u) => b * Math.sqrt(1 - (u / a) ** 2);
  return {
    T: [21, x => J('M', x, 0, 'H', x + 21, 'V', t, 'H', x + (21 + T) / 2, 'V', H, 'h', -T, 'V', t, 'H', x, 'Z')],
    U: [22.5, x => { const w = 22.5, k = t * 1.08, a = (w) / 2, i = (w - T - k) / 2, y = H + e - 11.5; return J('M', x, 0, 'V', y, 'A', a, 11.5, 0, 0, 0, x + w, y, 'V', 0, 'h', -k, 'V', y, 'A', i, 11.5 - t, 0, 0, 1, x + T, y, 'V', 0, 'Z'); }],
    D: [25, x => { const w = 25, a = 13.5, b = a - T; return J('M', x, 0, 'V', H, 'H', x + w - a, 'A', a, H / 2, 0, 0, 0, x + w - a, 0, 'Z', 'M', x + T, t, 'H', x + w - a, 'A', b, H / 2 - t, 0, 0, 1, x + w - a, H - t, 'H', x + T, 'Z'); }],
    I: [T, x => box(x, 0, T, H)],
    O: [ow, x => el(x, ow) + (i => J('M', x + T, H / 2, 'A', i, ri, 0, 1, 0, x + T + 2 * i, H / 2, 'A', i, ri, 0, 1, 0, x + T, H / 2, 'Z'))(ow / 2 - T)],
    C: [22.8, x => { const w = 22.8, a = ow / 2, i = a - T, X = w - a, A = 17.5, B = 13, c = H / 2, cx = x + a, Y = at(A, r, X), y = at(B, ri, X); return J('M', x + w, c - Y, 'A', A, r, 0, 0, 0, cx, c - r, 'A', a, r, 0, 0, 0, cx, c + r, 'A', A, r, 0, 0, 0, x + w, c + Y, 'V', c + y, 'A', B, ri, 0, 0, 1, cx, c + ri, 'A', i, ri, 0, 0, 1, cx, c - ri, 'A', B, ri, 0, 0, 1, x + w, c - y, 'Z'); }],
    R: [23.6, x => { const w = 21.4, h = 13.6, a = 8.4, b = a - T * .94, l = T * 1.2; return J('M', x, 0, 'V', H, 'h', T, 'V', h, 'h', 1.5, 'L', x + 23.6 - l, H, 'h', l, 'L', x + 15.1, h - .62, 'A', a, h / 2, 0, 0, 0, x + w - a, 0, 'Z', 'M', x + T, t, 'H', x + w - a, 'A', b, h / 2 - t, 0, 0, 1, x + w - a, h - t, 'H', x + T, 'Z'); }],
    N: [24.5, x => { const w = 24.5, k = t * 1.08, d = T * 1.22; return J('M', x, 0, 'V', H, 'h', k, 'V', 5.2, 'L', x + w - k - .6, H, 'H', x + w, 'V', 0, 'h', -k, 'V', H - 6.9, 'L', x + d, 0, 'Z'); }],
    '-': [9, x => box(x, (H - t * 1.2) / 2, 9, t * 1.2)],
    S: [21, x => stone({ w: 21, x, b: 3.4, m: 1.8, ...s })],
  };
};
const K = { CR: -.2, ST: -.4, TU: -.4, IO: -.9, DI: -.9, 'O-': -1.4, '-C': -1.4, RO: -2.2, ON: -.9, NO: -.9, OS: -.9, TO: -2 };
export const word = (t, { gap = 4.4, law = LAW, s = {} } = {}) => { const L = letters(law, s); let x = 0; const parts = []; [...t].forEach((c, i) => { const [w, f] = L[c]; if (i) x += gap + (K[t[i - 1] + c] || 0); parts.push(f(x)); x += w; }); return { d: parts.join(''), w: x, parts }; };
/** two lines of one length: the name opens with the stone and closes with it */
export const stack = (lead = 5) => { const b = word('CRONOS'), a = word('STUDIO-'), f = word('STUDIO-', { gap: 4.4 + (b.w - a.w) / 6 }); return { a: f.d, b: b.d, A: f.parts, B: b.parts, w: b.w, y: H + lead, h: 2 * H + lead }; };
if (process.argv[1]?.endsWith('logo.mjs') && process.argv[2] == 'write') {
  const { writeFileSync } = await import('fs'), dir = new URL('.', import.meta.url).pathname;
  const svg = (vb, body, bg = '') => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}" role="img"><title>Studio-Cronos</title>${bg}${body}</svg>\n`, p = (d, c, x = '') => `<path fill="${c}" fill-rule="evenodd" d="${d}"${x}/>`;
  const line = word('STUDIO-CRONOS'), st = stack();
  for (const [k, c] of [['black', '#0b0806'], ['white', '#fff']]) {
    writeFileSync(dir + `mark-${k}.svg`, svg('0 0 24 24', p(stone(), c)));
    writeFileSync(dir + `word-${k}.svg`, svg(`0 -.3 ${n(line.w)} 24.6`, p(line.d, c)));
    writeFileSync(dir + `stack-${k}.svg`, svg(`0 -.3 ${n(st.w)} ${n(st.h + .6)}`, p(st.a, c) + p(st.b, c, ` transform="translate(0 ${st.y})"`)));
  }
  // small sizes: thicker slabs, cuts open right to the wall, on whole pixels of a 16 grid
  writeFileSync(dir + 'icon.svg', svg('0 0 32 32', p(stone({ b: 4.5, m: 1, o: 12 }), '#f3efe6', ' transform="translate(4 4)"'), '<rect width="32" height="32" fill="#0b0806"/>'));
}
if (process.argv[1]?.endsWith('logo.mjs') && process.argv[2] == 'put') {   // node logo.mjs put FILE... : fills <svg class="wm"> (one line) and <svg class="sk"> (two lines, letter by letter) in the pages
  const { readFileSync, writeFileSync } = await import('fs'), line = word('STUDIO-CRONOS'), st = stack(), n = v => +v.toFixed(3);
  const wm = `<svg class="wm" viewBox="0 -.3 ${n(line.w)} 24.6" aria-hidden="true"><path fill-rule="evenodd" d="${line.d}"/></svg>`;
  const row = (L, y, far) => `<g transform="translate(0 ${y})">${L.map((d, i) => `<path style="--k:${far ? L.length - 1 - i : i}" fill-rule="evenodd" d="${d}"/>`).join('')}</g>`, sk = `<svg class="sk" viewBox="0 -.3 ${n(st.w)} ${n(st.h + .6)}" aria-hidden="true">${row(st.A, 0)}${row(st.B, st.y, 1)}</svg>`;
  for (const f of process.argv.slice(3)) writeFileSync(f, readFileSync(f, 'utf8').replace(/<svg class="wm"[^]*?<\/svg>/g, wm).replace(/<svg class="sk"[^]*?<\/svg>/g, sk));
}
