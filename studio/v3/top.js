/* Studio-Cronos, the first page. Everything runs by itself and the page scrolls like any other page: nothing is pinned, nothing waits for a gesture. */
'use strict';
{
  const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)], B = document.body, calm = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const film = $('#film'), movie = $('#movie'), again = $('#again'), snd = $('#snd');
  /* the film: which file fits this phone and this line. CUES: the word that goes with each part, in seconds */
  const LOCK = 11.25, CUES = [[.3, 1.85, '生まれる。'], [2.1, 3.55, 'ひろがる。'], [3.8, 5.25, '気づく。'], [5.55, 7.0, '耕す。'], [7.3, 9.0, 'つくる。'], [9.3, 10.9, 'わたす。']];
  const net = navigator.connection || {}, tall = () => innerHeight > innerWidth;
  const pick = () => { const slow = net.saveData || /2g|3g/.test(net.effectiveType || '') || (navigator.deviceMemory || 8) <= 2, px = (tall() ? innerWidth : innerWidth * .62) * Math.min(devicePixelRatio || 1, 3); return `media/film-${tall() ? 'tall' : 'wide'}${slow || px < 700 ? '-s' : ''}.mp4`; };
  const locked = on => { B.classList.toggle('lock-on', on); again.textContent = on ? 'もう一度' : '映像を飛ばす'; };
  const cue = $('.cue'), tell = t => { const c = CUES.find(c => t >= c[0] && t < c[1]); cue.classList.toggle('on', !!c); if (c && cue.textContent != c[2]) cue.textContent = c[2]; };
  let raf = 0, wait = 0, skip = false;
  const watch = () => { raf = 0; const t = movie.currentTime; tell(t); if (t > LOCK) locked(true); if (!movie.paused && !movie.ended) raf = requestAnimationFrame(watch); };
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
    B.classList.add('js'); const io = new IntersectionObserver(L => { for (const e of L) if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }, { threshold: .28 }); $$('.shot').forEach(e => io.observe(e));
    const lamp = new IntersectionObserver(([e]) => { if (e.isIntersecting) { e.target.classList.add('seen'); lamp.disconnect(); } }, { rootMargin: '0px 0px -22% 0px' }); lamp.observe($('.p2-w header'));
    const c = $('.cast'); new IntersectionObserver(([e]) => { c.classList.toggle('off', !e.isIntersecting); if (e.isIntersecting) c.classList.add('in'); }).observe(c);
  }

  /* the fight is only fetched and played while it can be seen */
  const reel = $('.reel video'); new IntersectionObserver(([e]) => { if (e.isIntersecting) { if (!reel.src) reel.src = reel.dataset.src; if (!calm) reel.play().catch(() => { }); else reel.controls = true; } else reel.pause(); }, { rootMargin: '30% 0px' }).observe(reel);

  /* menu */
  const sheet = $('#sheet'), menu = $('#menu'), open = on => { sheet.classList.toggle('on', on); sheet.inert = !on; $('header').classList.toggle('open', on); menu.setAttribute('aria-expanded', on); menu.firstChild.textContent = on ? '閉じる' : 'メニュー'; document.documentElement.style.overflow = on ? 'hidden' : ''; $('main').inert = on; };
  menu.onclick = () => open(!sheet.classList.contains('on')); addEventListener('keydown', e => { if (e.key == 'Escape' && sheet.classList.contains('on')) { open(false); menu.focus(); } }); sheet.addEventListener('click', e => { if (e.target.closest('a')) open(false); });

  for (const t of ['pageswap', 'pagereveal']) addEventListener(t, e => { e.viewTransition?.ready.catch(() => { }); e.viewTransition?.finished.catch(() => { }); });
}
