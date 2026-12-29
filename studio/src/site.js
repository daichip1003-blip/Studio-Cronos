{
  const still = matchMedia('(prefers-reduced-motion:reduce)'), tall = matchMedia('(orientation:portrait)'), vid = document.querySelector('.hero video');
  // the picture is there at once; the moving one is fetched after it, only where motion is wanted and data is not being saved
  const load = () => {
    if (!vid) return;
    if (still.matches || navigator.connection?.saveData) { vid.removeAttribute('src'); vid.classList.remove('on'); return }
    const u = tall.matches ? vid.dataset.tall : vid.dataset.wide;
    if (vid.getAttribute('src') == u) return;
    vid.classList.remove('on'); vid.src = u; vid.play().catch(() => {});
  };
  vid?.addEventListener('playing', () => vid.classList.add('on'));
  const start = () => { load(); tall.addEventListener('change', load); still.addEventListener('change', load) };
  document.readyState == 'complete' ? start() : addEventListener('load', start);
  // nothing is decoded while it is out of sight
  if (vid) new IntersectionObserver(l => { for (const e of l) if (vid.getAttribute('src')) e.isIntersecting ? vid.play().catch(() => {}) : vid.pause() }).observe(vid);
  // leaving for a page without the turning hand (the game itself) is no error
  for (const t of ['pageswap', 'pagereveal']) addEventListener(t, e => { e.viewTransition?.ready.catch(() => {}); e.viewTransition?.finished.catch(() => {}) });
  // the bar gets a ground once the page has moved
  const bar = () => document.body.classList.toggle('down', scrollY > 40); addEventListener('scroll', bar, { passive: true }); bar();
  // the preview with every page in one document
  if ('single' in document.body.dataset) {
    const P = [...document.querySelectorAll('main')], show = () => {
      const h = location.hash.slice(1) || 'home', m = P.find(x => x.id == 'p-' + h) || P[0];
      P.forEach(x => { x.hidden = x != m }); scrollTo(0, 0); bar();
      document.querySelectorAll('header [data-nav]').forEach(a => h.split('-')[0] == a.dataset.nav ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
    };
    addEventListener('hashchange', () => document.startViewTransition && !still.matches ? document.startViewTransition(show) : show()); show();
  }
}
