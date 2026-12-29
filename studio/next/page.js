/* the page around the clock: finger, keys, sound, the comparison and the measuring */
'use strict';
{
  const $ = q => document.querySelector(q), calm = matchMedia('(prefers-reduced-motion: reduce)').matches, sound = Sound(), grab = $('#grab'), hero = $('#new'), tip = $('#tip');
  let clock, ready = 0, used = false, buzz = 0, test = null, touch = [], hz = 0;
  const M = { paint: 0, picture: 0 };
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (e.name == 'first-contentful-paint') M.paint = e.startTime; }).observe({ type: 'paint', buffered: true }); new PerformanceObserver(l => { for (const e of l.getEntries()) if (!used && !ready) M.picture = Math.max(M.picture, e.renderTime || e.startTime); }).observe({ type: 'largest-contentful-paint', buffered: true }); } catch { }
  const place = () => { const z = clock.zone, h = hero.clientHeight, top = Math.max(76, z.y - z.r), bottom = Math.min(h, z.y + z.r * .82); grab.style.cssText = `left:${Math.max(0, z.x - z.r)}px;width:${Math.min(innerWidth, z.r * 2)}px;top:${top}px;height:${bottom - top}px`; };
  const shown = v => { $('#new').hidden = v != 'new'; $('#old').hidden = v != 'old'; for (const b of document.querySelectorAll('[data-v]')) b.setAttribute('aria-pressed', b.dataset.v == v); const o = $('#old video'); if (v == 'old') { if (!o.src && !calm) { o.src = innerWidth > innerHeight ? o.dataset.wide : o.dataset.tall; o.onplaying = () => o.classList.add('on'); } o.play?.().catch(() => { }); clock?.stop(); } else { o.pause(); clock?.start(); } };

  function begin() {
    clock = Clock($('#clock'), {
      calm, measure: true, scale: window.CLOCK_SCALE,
      onReady() { ready = performance.now(); place(); hero.classList.add('live'); if (!calm) setTimeout(() => { if (!used) clock.turn(4); }, 900); show(); },
      onTooth(speed, held, idle) { sound.tooth(speed, held, idle); const n = performance.now(); if (!idle && used && navigator.vibrate && n - buzz > 42) { buzz = n; try { navigator.vibrate(held ? 7 : speed > 3 ? 3 : 5); } catch { } } },
      onHand() { sound.hand(); try { navigator.vibrate?.([14, 40, 22]); } catch { } },
      onFrame(ms, gpu) { sound.move(Math.abs(clock.st.om), clock.st.hold); if (ms > 200) return; if (test) test.add(ms, gpu); else if (hero.classList.contains('held')) { touch.push(ms); if (touch.length > 3600) touch.shift(); } },
      onLost() { hero.classList.remove('live'); }, onBack() { location.reload(); },
    });
    if (!clock) { hero.classList.add('flat'); $('#why').textContent = 'このブラウザでは3Dが使えないので、静止画を出しています。'; return; }
    clock.start();
  }
  // the first picture is on the screen before the clock is built
  const boot = () => requestAnimationFrame(() => setTimeout(begin, 30)); const first = $('#new .poster'); first.complete ? boot() : (first.onload = first.onerror = boot);

  /* finger */
  const xy = e => { const r = hero.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const firstUse = () => { if (used) return; used = true; tip.classList.add('gone'); };
  let id = null; grab.addEventListener('pointerdown', e => { if (id != null || !clock || test) return; id = e.pointerId; try { grab.setPointerCapture(id); } catch { } clock.down(...xy(e)); hero.classList.add('held'); });
  grab.addEventListener('pointermove', e => { if (e.pointerId != id) return; for (const q of e.getCoalescedEvents?.().length ? e.getCoalescedEvents() : [e]) clock.move(...xy(q)); firstUse(); });
  const end = e => { if (e.pointerId != id) return; id = null; clock.up(); hero.classList.remove('held'); show(); }; for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) grab.addEventListener(t, end);
  grab.addEventListener('keydown', e => { const n = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1, PageUp: 10, PageDown: -10 }[e.key]; if (n) { e.preventDefault(); firstUse(); clock.turn(n); } else if (e.key == 'Home' || e.key == 'Enter') { e.preventDefault(); clock.home(); } });
  grab.addEventListener('contextmenu', e => e.preventDefault()); addEventListener('resize', () => setTimeout(() => clock && ready && place(), 120));
  new IntersectionObserver(([e]) => { if (clock && !hero.hidden) e.isIntersecting ? clock.start() : clock.stop(); }).observe(hero);
  $('#snd').onclick = e => { const on = sound.toggle(); e.currentTarget.setAttribute('aria-pressed', on); e.currentTarget.lastChild.textContent = on ? '音 オン' : '音 オフ'; };
  for (const b of document.querySelectorAll('[data-v]')) b.onclick = () => { if (!test) shown(b.dataset.v); };

  /* measuring: the same twelve seconds for every phone */
  const sum = a => { if (a.length < 20) return null; const s = a.slice().sort((x, y) => x - y), avg = a.reduce((p, c) => p + c, 0) / a.length, mid = s[s.length >> 1]; return { fps: 1000 / avg, low: 1000 / s[Math.floor(s.length * .99)], late: a.filter(x => x > 1000 / 60 * 1.5).length, n: a.length, mid }; };
  const PARTS = [['静かな時', 3.5, () => 0], ['ゆっくり回す', 3, t => 1.3], ['速く回す', 3, t => 6], ['逆に回す', 2.5, t => -4]];
  let result = null;
  function run() {
    if (test || !clock || !ready) return; shown('new'); hero.scrollIntoView({ behavior: 'auto' }); const got = PARTS.map(() => []), g = []; let t = -.6, k = 0; $('#bar').hidden = false; document.body.classList.add('testing');
    test = { add(ms, gpu) { t += ms / 1000; if (t < 0) return; let a = t, i = 0; while (i < PARTS.length && a > PARTS[i][1]) a -= PARTS[i++][1]; if (i == PARTS.length) return done(); if (i != k) k = i; got[i].push(ms); if (gpu) g.push(gpu); const v = PARTS[i][2](a); if (i) clock.st.om += (v - clock.st.om) * .08; $('#bar i').style.transform = `scaleX(${t / 12})`; $('#bar span').textContent = PARTS[i][0]; } };
    const done = () => { test = null; $('#bar').hidden = true; document.body.classList.remove('testing'); result = { parts: got.map((a, i) => [PARTS[i][0], sum(a)]), all: sum(got.flat()), gpu: g.length ? g.sort((a, b) => a - b)[g.length >> 1] : 0 }; clock.home(); show(); $('#check').scrollIntoView({ behavior: 'smooth' }); };
  }
  $('#run').onclick = run;
  const f1 = x => x.toFixed(1), sec = x => (x / 1000).toFixed(2) + '秒';
  function show() {
    const i = clock?.info, rows = [], pic = M.picture || M.paint; if (!ready) return;
    rows.push(['最初の絵が出るまで', pic ? sec(pic) : '測れない', pic ? pic <= 2500 : null, '目標 2.5秒以内'], ['3Dが触れるまで', sec(ready), null, '開いてからの時間']);
    if (result?.all) { const a = result.all; rows.push(['平均', f1(a.fps) + 'コマ', a.fps >= 58, '目標 60コマ'], ['いちばん遅い1%', f1(a.low) + 'コマ', a.low >= 50, '目標 50コマ以上'], ['遅れたコマ', `${a.late} / ${a.n}`, a.late / a.n <= .01, '目標 1%以下']); for (const [n, s] of result.parts) if (s) rows.push([n, f1(s.fps) + 'コマ', s.fps >= 58, `遅い1%は${f1(s.low)}`]); if (result.gpu) rows.push(['1コマを描く時間', f1(result.gpu) + 'ミリ秒', result.gpu < 14, '16.7を超えると間に合わない']); }
    const m = sum(touch); if (m) rows.push(['自分の指で回した時', f1(m.fps) + 'コマ', m.fps >= 58, `遅い1%は${f1(m.low)}`]);
    const box = $('#res'); box.replaceChildren(...rows.map(([a, b, ok, c]) => { const d = document.createElement('div'); d.className = ok == null ? '' : ok ? 'ok' : 'ng'; for (const [t, x] of [['dt', a], ['dd', b + (ok == null ? '' : ok ? '　達成' : '　未達')], ['small', c]]) { const q = document.createElement(t); q.textContent = x; d.append(q); } return d; }));
    $('#raw').value = [`時計の測定${result ? '' : '（12秒の測定はまだ）'}`, ...rows.map(r => `${r[0]}: ${r[1]}${r[2] == null ? '' : r[2] ? ' 達成' : ' 未達'}`), `描いた大きさ: ${i.W}×${i.H}（画面 ${innerWidth}×${innerHeight}、密度${devicePixelRatio}）`, `画面を描く部品: ${clock.name()}`, `霧の動き: ${i.fog ? 'あり' : 'なし'}`, navigator.userAgent].join('\n');
  }
  $('#copy').onclick = async e => { const b = e.currentTarget, r = $('#raw'); let ok = false; show(); try { await navigator.clipboard.writeText(r.value); ok = true; } catch { r.focus(); r.select(); try { ok = document.execCommand('copy'); } catch { } } b.textContent = ok ? 'コピーした' : '下の文を長押しでコピーして'; setTimeout(() => b.textContent = '結果をコピー', 2600); };
  window.__clock = { get c() { return clock; }, get r() { return result; }, get test() { return test; } };
}
