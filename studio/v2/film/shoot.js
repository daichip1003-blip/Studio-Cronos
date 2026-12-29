/* node shoot.js OUT tall|wide W H SUB FIRST LAST [STEP] - draws the film frame by frame (no screen needed). JPEG files, numbered. */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const [, , out, kind, w, h, sub, a, b, step] = process.argv, W = +w, H = +h; fs.mkdirSync(out, { recursive: true });
  const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await br.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e => { console.log('ERR', e.message); process.exit(1); }); p.on('console', m => /clock |rror/.test(m.text()) && console.log(m.text().slice(0, 900)));
  await p.setContent('<body style="margin:0"><canvas id="c" style="width:100vw;height:100vh;display:block"></canvas>');
  await p.addScriptTag({ content: fs.readFileSync(path.join(__dirname, '../clock.js'), 'utf8') + fs.readFileSync(path.join(__dirname, 'shots.js'), 'utf8') + `;window.view={eye:[0,0,3],aim:[0,40,3],tv:.5};window.F=film(Clock(document.getElementById('c'),{keep:true,scale:1,fixed:1,view}),view,${kind == 'tall'})` });
  for (let f = +a; f <= +b; f += +step || 1) { const n = path.join(out, `${kind}_${String(f).padStart(4, '0')}.jpg`); if (fs.existsSync(n)) continue; const t = Date.now(), d = await p.evaluate(([t, n, W, H]) => F.one(t, n, W, H), [f / 24, +sub, W, H]); fs.writeFileSync(n + '~', Buffer.from(d, 'base64')); fs.renameSync(n + '~', n); console.log(f, Date.now() - t); }
  await br.close();
})();
