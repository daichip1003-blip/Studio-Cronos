/* Studio-Cronos, the first page. Everything runs by itself and the page scrolls like any other page: nothing is pinned, nothing waits for a gesture. A finger may turn the year, nobody has to. */
'use strict';
{
  const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)], B = document.body, calm = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const film = $('#film'), movie = $('#movie'), again = $('#again'), snd = $('#snd'), needle = d => $('.mark').style.setProperty('--n', d + 'deg');
  $('.lock h1').replaceChildren(...[...'Studio-Cronos'].map((c, i, a) => { const s = document.createElement('span'); if (i == 7) { s.className = 'c'; s.innerHTML = '<svg viewBox="1 0 42 48"><path d="' + $('.mark .r0').getAttribute('d') + '"/></svg>'; } else s.textContent = c; s.ariaHidden = true; s.style.setProperty('--k', Math.abs(i - (a.length - 1) / 2)); return s; }));

  /* the film: which file fits this phone and this line. CUES: the word that goes with each part, in seconds */
  const up = innerHeight > innerWidth, LOCK = up ? 11.3 : 9.55, CUES = up ? [[.25, 1.7, 'まく。'], [1.95, 4.35, '育てる。'], [4.6, 6.4, '実る。'], [6.6, 8.4, '刈る。'], [8.6, 11.0, '種が、残る。']] : [[.25, 1.7, 'まく。'], [1.95, 3.9, '育てる。'], [4.15, 5.9, '実る。'], [6.1, 7.9, '刈る。'], [8.1, 9.3, '種が、残る。']];
  const net = navigator.connection || {}, tall = () => innerHeight > innerWidth;
  const pick = () => { const slow = net.saveData || /2g|3g/.test(net.effectiveType || '') || (navigator.deviceMemory || 8) <= 2, px = (tall() ? innerWidth : innerWidth * .62) * Math.min(devicePixelRatio || 1, 3); return `media/film-${tall() ? 'tall' : 'wide'}${slow || px < 700 ? '-s' : ''}.mp4`; };
  const locked = on => { B.classList.toggle('lock-on', on); again.textContent = on ? 'もう一度' : '映像を飛ばす'; if (on) needle(0); };
  const cue = $('.cue'), tell = t => { const c = CUES.find(c => t >= c[0] && t < c[1]); cue.classList.toggle('on', !!c); if (c && cue.textContent != c[2]) cue.textContent = c[2]; };
  let raf = 0, wait = 0, skip = false;
  const watch = () => { raf = 0; const t = movie.currentTime; if (!B.classList.contains('lock-on')) needle(t / LOCK * 360); tell(t); if (t > LOCK) locked(true); if (!movie.paused && !movie.ended) raf = requestAnimationFrame(watch); };
  const rest = () => { clearTimeout(wait); skip = true; movie.pause(); movie.classList.remove('on'); B.classList.remove('film-on'); locked(true); };
  function play() {
    clearTimeout(wait); skip = false; const src = pick(); if (movie.dataset.src != src) { movie.dataset.src = src; movie.src = src; } else movie.currentTime = 0;
    locked(false); B.classList.add('film-on'); wait = setTimeout(rest, 7000); movie.play().catch(e => { if (e.name != 'AbortError') rest(); });
  }
  movie.addEventListener('playing', () => { if (skip) return movie.pause(); clearTimeout(wait); movie.classList.add('on'); snd.hidden = false; try { sessionStorage.cronosFilm = 1; } catch { } if (!raf) raf = requestAnimationFrame(watch); }); movie.addEventListener('error', rest); movie.addEventListener('ended', () => locked(true));
  again.onclick = () => B.classList.contains('lock-on') ? play() : rest();
  $('#replay').onclick = () => { scrollTo({ top: 0, behavior: 'instant' }); play(); };
  snd.onclick = () => { movie.muted = !movie.muted; snd.setAttribute('aria-pressed', !movie.muted); snd.textContent = movie.muted ? '音を出す' : '音を消す'; if (!movie.muted && B.classList.contains('lock-on')) play(); };
  new IntersectionObserver(([e]) => { if (skip || !movie.src || movie.ended) return; e.isIntersecting ? movie.play().then(() => raf ||= requestAnimationFrame(watch)).catch(() => { }) : movie.pause(); }).observe(film);
  let seen = false; try { seen = sessionStorage.cronosFilm && performance.getEntriesByType('navigation')[0]?.type != 'reload'; } catch { }
  calm || seen || location.hash.length > 1 || (net.saveData && !movie.canPlayType) ? rest() : play();

  /* the bar: away while reading on, back at the first move upward */
  let last = 0, tick = 0; const bar = () => { tick = 0; const y = scrollY; if (Math.abs(y - last) > 6) { B.classList.toggle('down', y > last); last = y; } B.classList.toggle('past', y > innerHeight * .55); };
  addEventListener('scroll', () => tick ||= requestAnimationFrame(bar), { passive: true }); bar();

  /* pictures come alive once, when they are seen */
  {
    B.classList.add('js'); const io = new IntersectionObserver(L => { for (const e of L) if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }, { threshold: .28 }); $$('.art').forEach(e => io.observe(e));
    const c = $('.cast'); new IntersectionObserver(([e]) => { c.classList.toggle('off', !e.isIntersecting); if (e.isIntersecting) c.classList.add('in'); }).observe(c);
  }

  /* the fight is only fetched and played while it can be seen */
  const reel = $('.reel video'); new IntersectionObserver(([e]) => { if (e.isIntersecting) { if (!reel.src) reel.src = reel.dataset.src; if (!calm) reel.play().catch(() => { }); else reel.controls = true; } else reel.pause(); }, { rootMargin: '30% 0px' }).observe(reel);

  /* menu */
  const sheet = $('#sheet'), menu = $('#menu'), open = on => { sheet.classList.toggle('on', on); sheet.inert = !on; $('header').classList.toggle('open', on); menu.setAttribute('aria-expanded', on); menu.firstChild.textContent = on ? '閉じる' : 'メニュー'; document.documentElement.style.overflow = on ? 'hidden' : ''; $('main').inert = on; };
  menu.onclick = () => open(!sheet.classList.contains('on')); addEventListener('keydown', e => { if (e.key == 'Escape' && sheet.classList.contains('on')) { open(false); menu.focus(); } }); sheet.addEventListener('click', e => { if (e.target.closest('a')) open(false); });

  /* a year of the field: 72 pictures, going round by itself in 18 seconds. the files wait packed; only the few around the present day are unpacked, so a phone's memory stays free */
  {
    const N = 72, PACE = N / 18, zone = $('#year'), turn = $('.turn'), cv = $('#year canvas'), g = cv.getContext('2d', { alpha: false }), dial = $('.season'), word = $('.season span'), AT = [[.06, '種が残る'], [.2, 'まく'], [.42, '育てる'], [.68, '実る'], [.88, '刈る'], [1.01, '種が残る']];
    let kind = '', blob = [], got = 0, bit = new Map(), at = 9, off = 9, vel = 0, id = null, x0 = 0, tm = 0, raf2 = 0, near = false, shown = -1, seen2 = false, was = 0, own = 1;
    const wrap = i => (i % N + N) % N, wake = () => raf2 ||= requestAnimationFrame(step);
    const need = i => { i = wrap(i); if (bit.has(i) || !blob[i]) return bit.get(i); bit.set(i, null); const k = kind; createImageBitmap(blob[i]).then(b => { if (k != kind || !bit.has(i)) return b.close(); bit.set(i, b); shown = -1; wake(); }, () => bit.delete(i)); return null; };
    async function fetchAll() { const k = kind, order = []; for (const s of [12, 4, 2, 1]) for (let i = 0; i < N; i += s) order.includes(i) || order.push(i); const one = async () => { while (order.length && k == kind) { const i = order.shift(); try { const r = await fetch(`media/year/${k}-${String(i).padStart(2, '0')}.webp`), b = r.ok && await r.blob(); if (b && k == kind) { blob[i] = b; got++; shown = -1; wake(); } } catch { } } }; await Promise.all([one(), one(), one(), one()]); }
    const fit = () => { const w = zone.clientWidth, h = zone.clientHeight, k = tall() ? 'tall' : 'wide', q = Math.min(devicePixelRatio || 1, 2, k == 'tall' ? 1280 / h : 1280 / w); if (!w) return; cv.width = Math.round(w * q); cv.height = Math.round(h * q); shown = -1; if (k != kind) { kind = k; blob = []; got = 0; for (const b of bit.values()) b?.close(); bit = new Map(); if (near) fetchAll(); } wake(); };
    const cover = (b, a) => { const s = Math.max(cv.width / b.width, cv.height / b.height), w = b.width * s, h = b.height * s; g.globalAlpha = a; g.drawImage(b, (cv.width - w) / 2, (cv.height - h) / 2, w, h); };
    function step(now) {
      raf2 = 0; if (!seen2) { was = 0; return; } const dt = was ? clamp((now - was) / 1000, 0, .1) : 0; was = now;
      own += ((id == null && Math.abs(vel) < .02 && !calm ? 1 : 0) - own) * Math.min(1, dt * 2.2);   // lets go for the finger, takes over again softly
      if (id == null) { off += vel * dt * 60; vel *= Math.pow(.91, dt * 60); if (Math.abs(vel) < .002) vel = 0; }
      if (got > 17) off += PACE * own * dt; at += (off - at) * (calm ? 1 : Math.min(1, dt * 14)); if (Math.abs(off - at) < .004) at = off;
      if (Math.abs(at - shown) > .06) {
        const a = Math.floor(at), f = at - a; for (const i of [...bit.keys()]) { const d = Math.abs(wrap(i - a + N / 2) - N / 2); if (d > 6) { bit.get(i)?.close(); bit.delete(i); } }
        let A = need(a), B2 = need(a + 1); for (const d of [2, -1, 3, -2]) need(a + d); if (!A) for (let d = 1; d < 13 && !A; d++) { const q = [a - d, a + d].map(wrap).find(i => blob[i]); if (q != null) A = need(q); }
        if (A) { cover(A, 1); if (B2) cover(B2, f); shown = B2 || !blob[wrap(a + 1)] ? at : -1; zone.classList.add('live'); }
        const u = wrap(at) / N, name = AT.find(q => u < q[0])[1]; dial.style.setProperty('--t', u.toFixed(3)); if (word.textContent != name) { word.textContent = name; turn.setAttribute('aria-valuenow', Math.round(u * 100)); turn.setAttribute('aria-valuetext', name); }
      }
      if (!calm || vel || id != null || at != off) wake();
    }
    new IntersectionObserver(([e]) => { if (e.isIntersecting && !near) { near = true; fetchAll(); } }, { rootMargin: '90% 0px' }).observe(zone); new IntersectionObserver(([e]) => { seen2 = e.isIntersecting; wake(); }).observe(zone);
    const rate = () => N * .62 / Math.min(innerWidth, 900);
    turn.addEventListener('pointerdown', e => { if (id != null) return; id = e.pointerId; x0 = e.clientX; vel = 0; wake(); });
    turn.addEventListener('pointermove', e => { if (e.pointerId != id) return; const d = (e.clientX - x0) * rate(), n = e.timeStamp; x0 = e.clientX; off += d; vel = vel * .5 + d / Math.max(1, (n - tm) / 16.7) * .5; tm = n; });
    for (const t of ['pointerup', 'pointercancel']) addEventListener(t, e => { if (e.pointerId != id) return; if (e.timeStamp - tm > 90) vel = 0; vel = clamp(vel, -1.4, 1.4); id = null; wake(); });
    turn.addEventListener('contextmenu', e => e.preventDefault()); turn.addEventListener('keydown', e => { const n = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (n) { e.preventDefault(); off += n * 2; wake(); } });
    addEventListener('resize', fit); fit(); window.__year = { get at() { return at; }, get n() { return got; }, get held() { return bit.size; } };
  }
  for (const t of ['pageswap', 'pagereveal']) addEventListener(t, e => { e.viewTransition?.ready.catch(() => { }); e.viewTransition?.finished.catch(() => { }); });
}
