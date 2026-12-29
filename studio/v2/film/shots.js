/* The opening film, as numbers: where the camera is, what the light does, what time does. 24 frames a second. */
const CUT = [0, 1.75, 3.5, 5.75, 7.5, 10.1, 13.2], END = CUT[6], K = Math.PI * 2 / 60;
const io = x => x * x * (3 - 2 * x), out3 = x => 1 - Math.pow(1 - x, 3), in3 = x => x * x * x, L3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const light = (lit, dark, x, z, o = {}) => ({ lit, dark, x, z, stars: 0, hand: 1, sun: 1, ...o });
const GOLD = light([1.10, .70, .37], [.012, .013, .014], 0, 4.4);
/* one heavy tooth at a time */
const beat = (t, per) => { const n = Math.floor(t / per), f = t / per - n, k = Math.min(1, f / .34); return n + 1 - Math.pow(1 - k, 3) * (1 + Math.sin(k * 9) * .12 * (1 - k)); };
function shot(t, tall) {
  const i = Math.max(0, CUT.findIndex((c, k) => k && t < c) - 1), n = t >= END ? 5 : i, u = clamp((t - CUT[n]) / (CUT[n + 1] - CUT[n]), 0, 1), s = t - CUT[n];
  if (n == 0) { // the hand takes fire in the dark
    const z = lerp(9.6, 13.4, io(u) * .8 + u * .2), on = smooth(-.12, .5, s) * (1 + .5 * Math.exp(-Math.pow((s - .34) * 9, 2)));
    return { eye: [lerp(1.9, 1.05, u), lerp(33.6, 35.2, u), z - 1.6], aim: [tall ? 0 : lerp(.9, .5, u), 40, z + 1.3], tv: tall ? .42 : .34, roll: -.05, focus: 5.3, lens: .05, th: .55 + u * .22, day: 0, tau: t * 1.4, ex: 1.15,
      D: light(L3([.012, .012, .014], [.17, .10, .055], in3(u)), [.0016, .0018, .0022], 6, 9, { hand: on * 1.7, sun: .25 }) };
  }
  if (n == 1) { // the teeth go by, one blow each
    const e = [lerp(-22.4, -21.4, u), lerp(30.4, 31.6, u), lerp(6.2, 7.6, u)];
    return { eye: e, aim: [tall ? -17.7 : -18.7, 37, lerp(9.2, 10.4, u)], tv: tall ? .60 : .44, roll: tall ? .12 : .2, focus: 6.4, lens: .06, th: 2 + beat(s + .02, .4375) * K * 1.0, day: 0, tau: t * 2, ex: 1.1, kick: Math.exp(-900 * Math.pow((s % .4375) - .1, 2)),
      D: light([1.25, .74, .36], [.010, .010, .012], 23, 20, { hand: 1 }) };
  }
  if (n == 2) { // low over the water, past the one who waits
    const k = u * .72 + io(u) * .28;
    return { eye: [lerp(-1.5, .95, io(u)), lerp(-9, 17.3, k), lerp(.62, 1.62, io(u))], aim: [0, 40, lerp(5.2, 10.4, io(u))], tv: tall ? .74 : .52, roll: lerp(.07, -.02, u), focus: lerp(26, 6, k), lens: .02, th: 2.6 + s * .85, wind: .55, day: .1, tau: t * 2.6, ex: 1.05, D: light([1.16, .66, .32], [.013, .012, .014], 4.5, 4.6, { hand: 1.05 }) };
  }
  if (n == 3) { // inside: the rings pass over
    return { eye: [lerp(-2.2, 1.4, u), lerp(33.4, 35.6, u), lerp(1.3, 2.6, u)], aim: [lerp(1.8, -.6, u), 41.5, lerp(9.5, 14.5, io(u))], tv: tall ? .95 : .74, roll: lerp(.30, -.16, u), focus: 9, lens: .03, th: 5 + s * 1.5 + s * s * .25, wind: .6, day: .1, tau: t * 3, ex: 1.05, D: light([1.2, .72, .38], [.012, .012, .015], -7, 50, { hand: 1.1 }) };
  }
  if (n == 4) { // a whole day goes by - and stops dead
    const S = 2.18, k = Math.min(1, s / S), r = k * .35 + k * k * .65, stop = s > S ? Math.exp(-(s - S) * 14) * Math.sin((s - S) * 60) * .010 : 0;
    return { eye: [0, lerp(tall ? -50 : -34, tall ? -36 : -23, io(u)), lerp(1.8, 2.6, u)], aim: [0, 40, tall ? 12.4 : 10.6], tv: tall ? lerp(.55, .56, u) : lerp(.37, .375, u), roll: 0, focus: 85, lens: 0, th: .4 + r * 8.6 + stop, wind: s < S ? .5 + k * .5 : 0, day: r * 1.53, tau: t * 2 + r * 26, ex: 1.05, far: 16, om: s < S ? 2 + 5 * k : 0 };
  }
  // every ring turns to us, and the light comes up behind the mark
  const a = 1 - Math.pow(1 - clamp(s / .62, 0, 1), 4), up = io(clamp((s - .72) / 1.5, 0, 1)), y = lerp(-62, -56, out3(u));
  const N = [.085, .12, .185], d = light(L3(L3(N, [.56, .15, .07], clamp(up * 2, 0, 1)), [1.26, .64, .255], clamp(up * 1.6 - .6, 0, 1)), L3([.0025, .004, .0075], [.010, .011, .012], up), 0, lerp(2.6, 5.0, up), { stars: (1 - up) * .9, hand: lerp(1.9, 1.55, up), sun: .15 + .85 * up });
  return { eye: [0, y, 3.4], aim: [0, 40, 3.4], sy: tall ? .235 : .10, tv: tall ? .415 : .262, roll: 0, focus: 100, lens: 0, th: 9 + lerp(-.5, 0, a), align: a, day: 0, tau: 40 + s * 1.2, ex: 1.1, far: 62, tight: lerp(60, 52, up), D: d, om: 0 };
}
/* the clock at one moment, with the shutter and the lens a little open: many thin pictures make one */
function film(clock, view, tall) {
  const st = clock.st, place = t => { const v = shot(t, tall); Object.keys(view).forEach(k => delete view[k]); Object.assign(view, v); st.th = v.th; st.day = v.day; st.tau = v.tau; st.wind = v.wind || 0; st.om = v.om || 0; st.pulse = 0; st.swirl = 0; for (let i = 0; i < RINGS.length; i++) { st.follow[i] = v.align ? v.th : v.th - i * .05 * (v.om ? 1 : 0); st.fv[i] = v.om || .4; } return v; };
  return { place, one(t, n, W, H) {
    n = Math.max(3, Math.round(n * [1.35, 1.35, 1, 1.25, 1, .7][Math.max(0, CUT.findIndex((c, k) => k && t < c) - 1)]));
    const lin = film.lin ||= Float32Array.from({ length: 256 }, (_, i) => Math.pow(i / 255, 2.2)), sum = film.sum?.length == W * H * 3 ? film.sum.fill(0) : (film.sum = new Float32Array(W * H * 3)), px = film.px?.length == W * H * 4 ? film.px : (film.px = new Uint8Array(W * H * 4)), gl = clock.gl;
    const ht = (i, b) => { let f = 1, r = 0; while (i) { f /= b; r += f * (i % b); i = i / b | 0; } return r; };
    for (let q = 0; q < n; q++) {
      const c = Math.max(0, CUT.findIndex((c, k) => k && t < c) - 1), v = place(clamp(t + (q + .5) / n * .5 / 24, 0, Math.min(END - 1e-4, (t < CUT[5] ? CUT[c + 1] : 99) - 1e-4)));
      const a = ht(q + 1, 2) * TAU, r = Math.sqrt(ht(q + 1, 3)) * v.lens, f = norm(sub(v.aim, v.eye)), R = norm(cross(f, [0, 0, 1])), U = cross(R, f), o = [0, 1, 2].map(i => R[i] * Math.cos(a) * r + U[i] * Math.sin(a) * r), F = [0, 1, 2].map(i => v.eye[i] + f[i] * v.focus); // swing the lens about the point in focus
      view.eye = v.eye.map((e, i) => e + o[i]); if (r) view.aim = F; if (v.kick) view.eye[2] += v.kick * .012; view.jx = (ht(q + 1, 5) - .5) * 2 / W; view.jy = (ht(q + 1, 7) - .5) * 2 / H;
      clock.draw(.001); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); for (let i = 0, j = 0; i < px.length; i += 4, j += 3) { sum[j] += lin[px[i]]; sum[j + 1] += lin[px[i + 1]]; sum[j + 2] += lin[px[i + 2]]; }
    }
    const cv = film.cv ||= document.createElement('canvas'); cv.width = W; cv.height = H; const x = cv.getContext('2d'), im = x.createImageData(W, H), d = im.data; let s = (t * 1000 | 0) + 7;
    for (let y = 0; y < H; y++) { let j = (H - 1 - y) * W * 3, i = y * W * 4; for (let k = 0; k < W; k++, i += 4, j += 3) { s = s * 1103515245 + 12345 & 2147483647; const g = (s / 2147483647 - .5) * 1.7; d[i] = Math.pow(sum[j] / n, 1 / 2.2) * 255 + g; d[i + 1] = Math.pow(sum[j + 1] / n, 1 / 2.2) * 255 + g; d[i + 2] = Math.pow(sum[j + 2] / n, 1 / 2.2) * 255 + g; d[i + 3] = 255; } }
    x.putImageData(im, 0, 0); return cv.toDataURL('image/jpeg', .96).slice(23);
  } };
}
