/* Studio-Cronos, the first page: the film, the scroll, the menu, and a year of the field turned by scroll or finger (its pictures are fetched when it is near) */
'use strict';
{
  const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)], B = document.body, calm = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const film = $('#film'), movie = $('#movie'), again = $('#again'), snd = $('#snd'), needle = d => $('.mark').style.setProperty('--n', d + 'deg');
  $('.lock h1').replaceChildren(...[...'Studio-Cronos'].map((c, i, a) => { const s = document.createElement('span'); if (i == 7) { s.className = 'c'; s.innerHTML = '<svg viewBox="1 0 42 48"><path d="'+$('.mark .r0').getAttribute('d')+'"/></svg>'; } else s.textContent = c; s.ariaHidden = true; s.style.setProperty('--k', Math.abs(i - (a.length - 1) / 2)); return s; }));
  $$('#sheet li a').forEach((a, i) => a.style.setProperty('--i', i));

  /* the film: which file fits this phone and this line */
  const LOCK = 9.55, net = navigator.connection || {}, tall = () => innerHeight > innerWidth;
  const pick = () => { const slow = net.saveData || /2g|3g/.test(net.effectiveType || '') || (navigator.deviceMemory || 8) <= 2, px = (tall() ? innerWidth : innerWidth * .62) * Math.min(devicePixelRatio || 1, 3); return `media/film-${tall() ? 'tall' : 'wide'}${slow || px < 700 ? '-s' : ''}.mp4`; };
  const locked = on => { B.classList.toggle('lock-on', on); again.textContent = on ? 'もう一度見る' : '映像を飛ばす'; if (on) needle(0); };
  let raf = 0, wait = 0, skip = false;
  const watch = () => { raf = 0; const t = movie.currentTime; if (!B.classList.contains('lock-on')) needle(t / LOCK * 360); if (t > LOCK) locked(true); if (!movie.paused && !movie.ended) raf = requestAnimationFrame(watch); };
  const rest = () => { clearTimeout(wait); skip = true; movie.pause(); movie.classList.remove('on'); B.classList.remove('film-on'); locked(true); };
  function play() {
    clearTimeout(wait); skip = false; const src = pick(); if (movie.dataset.src != src) { movie.dataset.src = src; movie.src = src; } else movie.currentTime = 0;
    locked(false); B.classList.add('film-on'); wait = setTimeout(rest, 7000); movie.play().catch(e => { if (e.name != 'AbortError') rest(); });
  }
  movie.addEventListener('playing', () => { if (skip) return movie.pause(); clearTimeout(wait); movie.classList.add('on'); snd.hidden = false; try { sessionStorage.cronosFilm = 1; } catch { } if (!raf) raf = requestAnimationFrame(watch); }); movie.addEventListener('error', rest); movie.addEventListener('ended', () => locked(true));
  again.onclick = () => B.classList.contains('lock-on') ? play() : rest();
  $('#replay').onclick = () => { scrollTo({ top: 0, behavior: 'instant' }); play(); };
  snd.onclick = () => { movie.muted = !movie.muted; snd.setAttribute('aria-pressed', !movie.muted); snd.textContent = movie.muted ? '音を出す' : '音を消す'; if (!movie.muted && B.classList.contains('lock-on')) play(); };
  new IntersectionObserver(([e]) => { if (skip || !movie.src || movie.ended) return; e.isIntersecting ? movie.play().then(() => raf ||= requestAnimationFrame(watch)).catch(() => { }) : movie.pause(); }).observe($('#film'));
  let seen = false; try { seen = sessionStorage.cronosFilm && performance.getEntriesByType('navigation')[0]?.type != 'reload'; } catch { }
  calm || seen || location.hash.length > 1 || (net.saveData && !movie.canPlayType) ? rest() : play();

  /* scroll: each part gets one number, 0 to 1; places are measured only when the size changes */
  const parts = $$('[data-p]').map(el => ({ el, a: 0, b: 1, v: -1 })), p2 = $('#project-02'); let vh = innerHeight, tick = 0, last = 0, seenY = -1, year;
  const measure = () => { vh = innerHeight; const y = scrollY; for (const p of parts) { const r = p.el.getBoundingClientRect(), t = r.top + y; [p.a, p.b] = p.el.classList.contains('cast') ? [t - vh, t + r.height] : [t - vh * .25, t + r.height - vh]; } draw(); };
  function draw() {
    tick = 0; const y = scrollY;
    for (const p of parts) { const v = calm ? (p.el.classList.contains('cast') ? 0 : 1) : clamp((y - p.a) / (p.b - p.a)); if (v == p.v) continue; p.v = v; p.el.style.setProperty('--p', v.toFixed(4));
      if (p.el == p2) { const k = v < .16 ? 0 : v < .27 ? .34 : v < .38 ? .58 : v < .5 ? .8 : .97; p2.style.setProperty('--s', k); const c = p2.classList; c.toggle('s1', v > .12); c.toggle('s2', v > .34); c.toggle('s3', v > .62); c.toggle('out', v > .62 && v < .76); c.toggle('s4', v > .76); } }
    if (Math.abs(y - last) > 6) { B.classList.toggle('down', y > last); last = y; } B.classList.toggle('past', y > vh * .55); if (y != seenY) { seenY = y; year?.(); }
  }
  addEventListener('scroll', () => tick ||= requestAnimationFrame(draw), { passive: true }); new ResizeObserver(measure).observe($('main')); addEventListener('resize', measure); measure();

  /* the fight is only fetched and played while it can be seen */
  const reel = $('.reel video'); new IntersectionObserver(([e]) => { if (e.isIntersecting) { if (!reel.src) reel.src = reel.dataset.src; if (!calm) reel.play().catch(() => { }); else reel.controls = true; } else reel.pause(); }, { rootMargin: '30% 0px' }).observe(reel);

  /* menu */
  const sheet = $('#sheet'), menu = $('#menu'), open = on => { sheet.classList.toggle('on', on); sheet.inert = !on; $('header').classList.toggle('open', on); menu.setAttribute('aria-expanded', on); menu.firstChild.textContent = on ? '閉じる' : 'メニュー'; document.documentElement.style.overflow = on ? 'hidden' : ''; $('main').inert = on; };
  menu.onclick = () => open(!sheet.classList.contains('on')); addEventListener('keydown', e => { if (e.key == 'Escape' && sheet.classList.contains('on')) { open(false); menu.focus(); } }); sheet.addEventListener('click', e => { if (e.target.closest('a')) open(false); });

  /* a year of the field: 72 pictures. the files wait packed; only the few around the present day are unpacked, so a phone's memory stays free */
  {
    const N = 72, zone = $('#year'), turn = $('.turn'), cv = $('#year canvas'), g = cv.getContext('2d', { alpha: false }), says = $$('.says p'), AT = [[.02, .17], [.2, .4], [.44, .66], [.69, .87], [.91, 1.02]];
    let kind = '', blob = [], bit = new Map(), at = 0, off = 0, vel = 0, id = null, x0 = 0, raf2 = 0, near = false, shown = -1, seen2 = false, used = false;
    const pos = () => { const p = parts.find(q => q.el == zone); return clamp((scrollY - p.a) / (p.b - p.a)); }, wrap = i => (i % N + N) % N, want = () => pos() * (N - 1) + off;
    const need = i => { i = wrap(i); if (bit.has(i) || !blob[i]) return bit.get(i); bit.set(i, null); const k = kind; createImageBitmap(blob[i]).then(b => { if (k != kind || !bit.has(i)) return b.close(); bit.set(i, b); shown = -1; wake(); }, () => bit.delete(i)); return null; };
    async function fetchAll() { const k = kind; const order = []; for (const s of [12, 4, 2, 1]) for (let i = 0; i < N; i += s) order.includes(i) || order.push(i); const one = async () => { while (order.length && k == kind) { const i = order.shift(); try { const r = await fetch(`media/year/${k}-${String(i).padStart(2, '0')}.webp`); if (r.ok) blob[i] = await r.blob(); if (k == kind) { shown = -1; wake(); } } catch { } } }; await Promise.all([one(), one(), one(), one()]); }
    const fit = () => { const w = zone.clientWidth, h = innerHeight, k = h > w ? 'tall' : 'wide', q = Math.min(devicePixelRatio || 1, 2, k == 'tall' ? 1280 / h : 1280 / w); cv.width = Math.round(w * q); cv.height = Math.round(cv.clientHeight * q); shown = -1; if (k != kind) { kind = k; blob = []; for (const b of bit.values()) b?.close(); bit = new Map(); if (near) fetchAll(); } wake(); };
    const cover = (b, a) => { const s = Math.max(cv.width / b.width, cv.height / b.height), w = b.width * s, h = b.height * s; g.globalAlpha = a; g.drawImage(b, (cv.width - w) / 2, (cv.height - h) / 2, w, h); };
    function step() {
      raf2 = 0; if (!seen2) return; if (id == null) { off += vel; vel *= .91; if (Math.abs(vel) < .002) vel = 0; } const to = want(); at += (to - at) * (calm ? 1 : .22); if (Math.abs(to - at) < .004) at = to;
      if (Math.abs(at - shown) > .003) {
        const a = Math.floor(at), f = at - a; for (const i of [...bit.keys()]) { const d = Math.abs(wrap(i - a + N / 2) - N / 2); if (d > 6) { bit.get(i)?.close(); bit.delete(i); } }
        let A = need(a), B2 = need(a + 1); for (const d of [2, -1, 3, -2]) need(a + d); if (!A) for (let d = 1; d < 13 && !A; d++) { const q = [a - d, a + d].map(wrap).find(i => blob[i]); if (q != null) A = need(q); }
        if (A) { cover(A, 1); if (B2) cover(B2, f); shown = B2 || !blob[wrap(a + 1)] ? at : -1; zone.classList.add('live'); }
        const u = wrap(at) / N; says.forEach((s, i) => s.classList.toggle('on', u >= AT[i][0] && u < AT[i][1])); turn.setAttribute('aria-valuenow', Math.round(u * 100)); turn.setAttribute('aria-valuetext', says[AT.findIndex(q => u < q[1])]?.textContent || '');
      }
      if (vel || at != to || id != null) wake();
    }
    const wake = () => raf2 ||= requestAnimationFrame(step); year = wake;
    new IntersectionObserver(([e]) => { if (e.isIntersecting && !near) { near = true; fetchAll(); } }, { rootMargin: '90% 0px' }).observe(zone); new IntersectionObserver(([e]) => { seen2 = e.isIntersecting; wake(); }).observe(zone);
    const rate = () => N * .62 / Math.min(innerWidth, 900); let moved = 0, tm = 0;
    turn.addEventListener('pointerdown', e => { if (id != null) return; id = e.pointerId; x0 = e.clientX; vel = 0; moved = 0; wake(); });
    turn.addEventListener('pointermove', e => { if (e.pointerId != id) return; const d = (e.clientX - x0) * rate(), n = e.timeStamp; x0 = e.clientX; off += d; moved += Math.abs(d); vel = vel * .5 + d / Math.max(1, (n - tm) / 16.7) * .5; tm = n; if (moved > 3 && !used) { used = true; zone.classList.add('used'); } });
    for (const t of ['pointerup', 'pointercancel']) turn.addEventListener(t, e => { if (e.pointerId != id) return; if (e.timeStamp - tm > 90) vel = 0; vel = clamp(vel, -1.4, 1.4); id = null; wake(); });
    turn.addEventListener('contextmenu', e => e.preventDefault()); turn.addEventListener('keydown', e => { const n = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (n) { e.preventDefault(); off += n * 2; wake(); } });
    addEventListener('resize', fit); fit(); window.__year = { get at() { return at; }, get n() { return blob.filter(Boolean).length; }, get held() { return bit.size; } };
  }
  for (const t of ['pageswap', 'pagereveal']) addEventListener(t, e => { e.viewTransition?.ready.catch(() => { }); e.viewTransition?.finished.catch(() => { }); });
}
