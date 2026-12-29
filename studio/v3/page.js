'use strict';
/* menu and bar of the inner pages */
{
  const B = document.body, head = document.querySelector('header'), menu = document.querySelector('#menu'), sheet = document.querySelector('#sheet'), say = menu.querySelector('span'); let y0 = scrollY;
  sheet.querySelectorAll('li a').forEach((a, i) => a.style.setProperty('--i', i));
  const open = on => { sheet.classList.toggle('on', on); sheet.inert = !on; head.classList.toggle('open', on); menu.setAttribute('aria-expanded', on); say.textContent = on ? '閉じる' : 'メニュー'; document.documentElement.style.overflow = on ? 'hidden' : ''; document.querySelector('main').inert = on; };
  menu.onclick = () => open(!sheet.classList.contains('on')); addEventListener('keydown', e => { if (e.key == 'Escape' && sheet.classList.contains('on')) { open(false); menu.focus(); } }); sheet.addEventListener('click', e => e.target.closest('a') && open(false)); addEventListener('pageshow', e => e.persisted && open(false));
  addEventListener('scroll', () => { const y = scrollY; if (Math.abs(y - y0) < 6) return; B.classList.toggle('down', y > y0 && y > 80); y0 = y; }, { passive: true });
  const v = document.querySelector('.shots video'); if (v) { if (matchMedia('(prefers-reduced-motion: reduce)').matches) { v.pause(); v.controls = true; } else new IntersectionObserver(([e]) => e.isIntersecting ? v.play().catch(() => { }) : v.pause()).observe(v); }
  for (const t of ['pageswap', 'pagereveal']) addEventListener(t, e => { e.viewTransition?.ready.catch(() => { }); e.viewTransition?.finished.catch(() => { }); });
}
