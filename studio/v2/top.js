/* Studio-Cronos, the first page: the film, the scroll, the menu, the clock (only fetched when it is near) */
'use strict';
{
  const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)], B = document.body, calm = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const film = $('#film'), movie = $('#movie'), again = $('#again'), snd = $('#snd'), needle = d => $('.mark').style.setProperty('--n', d + 'deg');
  $('.lock h1').replaceChildren(...[...'Studio-Cronos'].map((c, i, a) => { const s = document.createElement('span'); s.textContent = c; s.ariaHidden = true; s.style.setProperty('--k', Math.abs(i - (a.length - 1) / 2)); return s; }));
  $$('#thought h2 span').forEach((s, n) => { const t = s.textContent; s.replaceChildren(...[...t].map((c, i) => { const b = document.createElement('b'); b.textContent = c; b.style.setProperty('--k', i + n * 7); return b; })); });
  $$('#sheet li a').forEach((a, i) => a.style.setProperty('--i', i));

  /* the film: which file fits this phone and this line */
  const LOCK = 11.35, SEAL = 10.35, net = navigator.connection || {}, tall = () => innerHeight > innerWidth;
  const pick = () => { const slow = net.saveData || /2g|3g/.test(net.effectiveType || '') || (navigator.deviceMemory || 8) <= 2, px = (tall() ? innerWidth : innerWidth * .62) * Math.min(devicePixelRatio || 1, 3); return `media/film-${tall() ? 'tall' : 'wide'}${slow || px < 700 ? '-s' : ''}.mp4`; };
  const locked = on => { B.classList.toggle('lock-on', on); again.textContent = on ? 'もう一度見る' : '映像を飛ばす'; if (on) needle(0); };
  // the mark lies exactly on the great ring, whatever part of the picture this screen shows
  const seal = () => { const W = film.clientWidth, H = film.clientHeight, t = tall(), [w, h, y, r] = t ? [1080, 2160, .331, .2325] : [1600, 900, .367, .37], k = Math.max(W / w, H / h); film.style.setProperty('--sx', W / 2 + 'px'); film.style.setProperty('--sy', H / 2 + (y - .5) * h * k + 'px'); film.style.setProperty('--sw', r * h * k * 48 / 20.5 + 'px'); };
  let raf = 0, wait = 0, skip = false;
  const watch = () => { raf = 0; const t = movie.currentTime; if (!B.classList.contains('lock-on')) needle(t / LOCK * 360); if (t > SEAL && t < LOCK + 2) B.classList.add('seal-on'); if (t > LOCK) locked(true); if (!movie.paused && !movie.ended) raf = requestAnimationFrame(watch); };
  const rest = () => { clearTimeout(wait); skip = true; movie.pause(); movie.classList.remove('on'); B.classList.remove('film-on', 'seal-on'); locked(true); };
  function play() {
    clearTimeout(wait); skip = false; const src = pick(); if (movie.dataset.src != src) { movie.dataset.src = src; movie.src = src; } else movie.currentTime = 0;
    locked(false); B.classList.remove('seal-on'); B.classList.add('film-on'); wait = setTimeout(rest, 7000); movie.play().catch(e => { if (e.name != 'AbortError') rest(); });
  }
  movie.addEventListener('playing', () => { if (skip) return movie.pause(); clearTimeout(wait); movie.classList.add('on'); snd.hidden = false; try { sessionStorage.cronosFilm = 1; } catch { } if (!raf) raf = requestAnimationFrame(watch); }); movie.addEventListener('error', rest); movie.addEventListener('ended', () => locked(true));
  again.onclick = () => B.classList.contains('lock-on') ? play() : rest();
  $('#replay').onclick = () => { scrollTo({ top: 0, behavior: 'instant' }); play(); };
  snd.onclick = () => { movie.muted = !movie.muted; snd.setAttribute('aria-pressed', !movie.muted); snd.textContent = movie.muted ? '音を出す' : '音を消す'; if (!movie.muted && B.classList.contains('lock-on')) play(); };
  new IntersectionObserver(([e]) => { if (skip || !movie.src || movie.ended) return; e.isIntersecting ? movie.play().then(() => raf ||= requestAnimationFrame(watch)).catch(() => { }) : movie.pause(); }).observe($('#film'));
  let seen = false; try { seen = sessionStorage.cronosFilm && performance.getEntriesByType('navigation')[0]?.type != 'reload'; } catch { }
  seal(); calm || seen || location.hash.length > 1 || (net.saveData && !movie.canPlayType) ? rest() : play();

  /* scroll: each part gets one number, 0 to 1; places are measured only when the size changes */
  const parts = $$('[data-p]').map(el => ({ el, a: 0, b: 1, v: -1 })), p2 = $('#project-02'), fog = $('#thought'); let vh = innerHeight, fogAt = [0, 0], tick = 0, last = 0;
  const measure = () => { vh = innerHeight; const y = scrollY; for (const p of parts) { const r = p.el.getBoundingClientRect(), t = r.top + y; [p.a, p.b] = p.el.classList.contains('cast') ? [t - vh, t + r.height] : [t - vh * .25, t + r.height - vh]; } const f = fog.getBoundingClientRect(); fogAt = [f.top + y, f.bottom + y]; seal(); draw(); };
  function draw() {
    tick = 0; const y = scrollY;
    for (const p of parts) { const v = calm ? (p.el.classList.contains('cast') ? 0 : 1) : clamp((y - p.a) / (p.b - p.a)); if (v == p.v) continue; p.v = v; p.el.style.setProperty('--p', v.toFixed(4));
      if (p.el == p2) { const k = v < .16 ? 0 : v < .27 ? .34 : v < .38 ? .58 : v < .5 ? .8 : .97; p2.style.setProperty('--s', k); const c = p2.classList; c.toggle('s1', v > .12); c.toggle('s2', v > .34); c.toggle('s3', v > .62); c.toggle('out', v > .62 && v < .76); c.toggle('s4', v > .76); } }
    if (Math.abs(y - last) > 6) { B.classList.toggle('down', y > last); last = y; } B.classList.toggle('past', y > vh * .55); B.classList.toggle('on-fog', y + 36 > fogAt[0] && y + 36 < fogAt[1]);
  }
  addEventListener('scroll', () => tick ||= requestAnimationFrame(draw), { passive: true }); new ResizeObserver(measure).observe($('main')); addEventListener('resize', measure); measure();

  /* the fight is only fetched and played while it can be seen */
  const reel = $('.reel video'); new IntersectionObserver(([e]) => { if (e.isIntersecting) { if (!reel.src) reel.src = reel.dataset.src; if (!calm) reel.play().catch(() => { }); else reel.controls = true; } else reel.pause(); }, { rootMargin: '30% 0px' }).observe(reel);

  /* menu */
  const sheet = $('#sheet'), menu = $('#menu'), open = on => { sheet.classList.toggle('on', on); sheet.inert = !on; $('header').classList.toggle('open', on); menu.setAttribute('aria-expanded', on); menu.firstChild.textContent = on ? '閉じる' : 'メニュー'; document.documentElement.style.overflow = on ? 'hidden' : ''; $('main').inert = on; };
  menu.onclick = () => open(!sheet.classList.contains('on')); addEventListener('keydown', e => { if (e.key == 'Escape' && sheet.classList.contains('on')) { open(false); menu.focus(); } }); sheet.addEventListener('click', e => { if (e.target.closest('a')) open(false); });

  /* the clock: its program is fetched one screen before it is needed */
  const zone = $('#touch'), grab = $('#grab'), snd2 = $('#snd2'); let clock, sound, ready = false, asked = false, seenClock = false, used = false;
  const place = () => { const z = clock.zone; grab.style.cssText = `left:${z.x - z.r}px;top:${z.y - z.r}px;width:${z.r * 2}px;height:${z.r * 1.75}px`; };
  const build = () => { sound = Sound(); clock = Clock($('#clock'), { calm, onReady() { ready = true; place(); zone.classList.add('live'); }, onTooth(v, held, idle) { sound.tooth(v, held, idle); if (held && navigator.vibrate) try { navigator.vibrate(6); } catch { } }, onHand() { sound.hand(); }, onFrame() { sound.move(Math.abs(clock.st.om), clock.st.hold); }, onLost() { zone.classList.remove('live'); }, onBack() { zone.classList.add('live'); } }); if (!clock) { snd2.hidden = true; return; } window.__clock = clock; if (seenClock) clock.start(); };
  new IntersectionObserver(([e], o) => { if (!e.isIntersecting || asked) return; asked = true; o.disconnect(); const s = document.createElement('script'); s.src = 'clock.js'; s.onload = build; document.head.append(s); }, { rootMargin: '120% 0px' }).observe(zone);
  new IntersectionObserver(([e]) => { seenClock = e.isIntersecting; if (clock) seenClock ? clock.start() : clock.stop(); if (seenClock && ready && !used && !calm) { used = true; clock.turn(5); } }, { threshold: .35 }).observe(zone);
  const xy = e => { const r = zone.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }; let id = null;
  grab.addEventListener('pointerdown', e => { if (id != null || !ready) return; id = e.pointerId; used = true; try { grab.setPointerCapture(id); } catch { } clock.down(...xy(e)); zone.classList.add('held'); });
  grab.addEventListener('pointermove', e => { if (e.pointerId == id) for (const q of e.getCoalescedEvents?.().length ? e.getCoalescedEvents() : [e]) clock.move(...xy(q)); });
  for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) grab.addEventListener(t, e => { if (e.pointerId != id) return; id = null; clock.up(); zone.classList.remove('held'); });
  grab.addEventListener('contextmenu', e => e.preventDefault()); addEventListener('resize', () => setTimeout(() => ready && place(), 150));
  grab.addEventListener('keydown', e => { const n = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (!ready) return; if (n) { e.preventDefault(); clock.turn(n); } else if (e.key == 'Enter') clock.home?.(); });
  snd2.onclick = () => { if (!sound) return; const on = sound.toggle(); snd2.setAttribute('aria-pressed', on); snd2.textContent = on ? '音を消す' : '音を出す'; };
  for (const t of ['pageswap', 'pagereveal']) addEventListener(t, e => { e.viewTransition?.ready.catch(() => { }); e.viewTransition?.finished.catch(() => { }); });
}
