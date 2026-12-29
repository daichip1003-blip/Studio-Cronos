// node build.mjs            writes the pages beside this file (no packages needed)
// node build.mjs --single F writes the whole site as one page into F, for a preview where only one page can be opened
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { site, games, about } from './content.mjs';
const here = dirname(fileURLToPath(import.meta.url)), one = process.argv[2] == '--single' && process.argv[3];
const e = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const live = games.filter(g => g.status == 'live'), first = live[0], next = games.find(g => g.status == 'idea');
const tag = g => g.status == 'live' ? 'いま遊べる' : '構想中';
// links: a page is named by its folder ('' is the first page). r = the way back to the root of the site
const to = (r, p) => one ? '#' + (p ? p.replace('/', '-') : 'home') : (r + (p ? p + '/' : '')) || './';
const play = (r, g) => one ? new URL(g.play, site.url).href : r + g.play;
const MARK = '<svg class="mark" viewBox="0 0 48 48" aria-hidden="true"><path d="M38.6 14.6A18 18 0 1 0 38.6 33.4" fill="none" stroke="currentColor" stroke-width="5"/><path d="M31.6 18.9A9.2 9.2 0 1 0 31.6 29.1" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M22.6 24 24 1.5 25.4 24 24 31Z" fill="var(--hand)"/></svg>';
const pic = (r, n, alt, cls = '', lazy = 1) => `<picture class="${cls}"><source media="(orientation:portrait)" srcset="${r}media/${n}-tall.webp"><img src="${r}media/${n}.webp" alt="${e(alt)}"${lazy ? ' loading="lazy"' : ' fetchpriority="high"'} decoding="async"></picture>`;

const feature = (r, g, h = 'h2') => `<section class="feat ${g.status}" style="--tint:${g.tint}">${pic(r, g.key, g.keyAlt, 'bg')}
<div class="in"><p class="tag">${tag(g)}<span>${e(g.genre)}</span></p>${g.logo ? `<${h}><img class="glogo" src="${r}media/${g.logo}" alt="${e(g.name)}"></${h}>` : `<${h}>${e(g.name)}</${h}>`}
<p class="say">${e(g.short)}</p><p class="go">${g.status == 'live' ? `<a class="btn" href="${play(r, g)}">あそぶ</a>` : ''}<a class="btn line" href="${to(r, 'games/' + g.id)}">くわしく見る</a></p></div></section>`;

const pages = {
  '': { t: site.name, d: site.lead, img: 'hero', m: r => `<section class="hero"><div class="stage">${pic(r, 'hero', '霧の水面に立つ巨大な時の輪と、その前に立つ人', 'bg', 0)}<video muted loop playsinline aria-hidden="true" data-wide="${r}media/hero.mp4" data-tall="${r}media/hero-tall.mp4"></video></div>
<div class="in"><h1>${site.title.map(x => `<span>${e(x)}</span>`).join('')}</h1><div class="foot"><p>${e(site.lead)}</p><p class="go"><a class="btn" href="${to(r, 'games')}">作品を見る</a></p></div></div></section>
${feature(r, first)}${feature(r, next)}
<section class="fog"><div class="in two"><h2>時計を見るのを、<br>忘れるほうへ。</h2><div><p>${e(about.lead)}</p><p class="go"><a class="btn ink" href="${to(r, 'about')}">スタジオについて</a></p></div></div></section>` },
  games: { t: '作品', d: 'Studio Chronosのゲーム一覧', img: 'orekaku-key', m: r => `<section class="top"><div class="in"><h1>作品</h1><p>遊べるものと、これからつくるもの。</p></div></section>
<ul class="shelf">${games.map(g => `<li class="${g.status}" style="--tint:${g.tint}"><a href="${to(r, 'games/' + g.id)}">${pic(r, g.key, g.keyAlt, 'bg')}<div><p class="tag">${tag(g)}<span>${e(g.genre)}</span></p><h2>${g.logo ? `<img class="glogo" src="${r}media/${g.logo}" alt="${e(g.name)}">` : e(g.name)}</h2><p>${e(g.short)}</p></div></a></li>`).join('')}</ul>` },
  play: { t: 'あそぶ', d: 'ブラウザでそのまま遊べるゲーム', img: 'orekaku-key', m: r => `<section class="top"><div class="in"><h1>あそぶ</h1><p>ダウンロードはいりません。押したら始まります。</p></div></section>
${live.map(g => `<section class="launch" style="--tint:${g.tint}">${pic(r, g.key, g.keyAlt, 'bg')}<div class="in"><h2><img class="glogo" src="${r}media/${g.logo}" alt="${e(g.name)}"></h2><p class="go"><a class="btn big" href="${play(r, g)}">${e(g.name)}をはじめる</a></p><ul class="notes">${g.notes.map(n => `<li>${e(n)}</li>`).join('')}</ul></div></section>`).join('')}
<section class="next"><div class="in"><h2>まだ遊べない作品</h2>${games.filter(g => g.status != 'live').map(g => `<a href="${to(r, 'games/' + g.id)}"><b>${e(g.name)}</b><span>${e(g.genre)}、${tag(g)}</span></a>`).join('')}</div></section>` },
  about: { t: 'スタジオ', d: about.lead, img: 'hero', m: r => `<section class="abt">${pic(r, 'hero', '霧の水面に立つ巨大な時の輪', 'bg', 0)}<div class="in"><h1>止まった針の、<br>まわりで。</h1><p>${e(about.lead)}</p></div></section>
<section class="fog"><div class="in"><h2>つくるときの約束</h2><dl class="bel">${about.beliefs.map(([a, b]) => `<div><dt>${e(a)}</dt><dd>${e(b)}</dd></div>`).join('')}</dl></div></section>
<section class="how"><div class="in"><h2>つくり方</h2><ol>${about.how.map(([a, b]) => `<li><b>${e(a)}</b><span>${e(b)}</span></li>`).join('')}</ol><p>はじまりは、ひとつの格闘ゲームでした。次は、3Dの暗闇へ向かいます。</p><p class="go"><a class="btn" href="${to(r, 'games')}">作品を見る</a></p></div></section>` },
};
for (const g of games) pages['games/' + g.id] = { t: g.name, d: g.lead, img: g.key, m: r => `<article style="--tint:${g.tint}"><section class="ghero ${g.status}">${pic(r, g.key, g.keyAlt, 'bg', 0)}<div class="in"><p class="tag">${tag(g)}<span>${e(g.genre)}</span></p><h1>${g.logo ? `<img class="glogo" src="${r}media/${g.logo}" alt="${e(g.name)}">` : e(g.name)}</h1><p class="say">${e(g.lead)}</p>${g.status == 'live' ? `<p class="go"><a class="btn" href="${play(r, g)}">あそぶ</a></p>` : ''}</div></section>
<section class="facts"><dl class="in">${g.facts.map(([a, b]) => `<div><dt>${e(a)}</dt><dd>${e(b)}</dd></div>`).join('')}</dl></section>
<section class="rows ${g.status}"><div class="in">${g.rows.map(x => `<div class="row${x.wide ? ' wide' : ''}${x.img ? '' : ' text'}">${x.img ? `<img src="${r}media/${x.img}" alt="${e(x.alt)}" loading="lazy" decoding="async">` : ''}<div><h2>${e(x.h)}</h2><p>${e(x.p)}</p></div></div>`).join('')}</div></section>
<section class="fog end"><div class="in two"><h2>${g.status == 'live' ? '押したら、始まる。' : 'できたら、ここで知らせます。'}</h2><div><ul class="notes">${g.notes.map(n => `<li>${e(n)}</li>`).join('')}</ul><p class="go">${g.status == 'live' ? `<a class="btn ink" href="${play(r, g)}">${e(g.name)}をはじめる</a>` : `<a class="btn ink" href="${to(r, 'games/' + first.id)}">いま遊べる作品へ</a>`}</p></div></div></section></article>` };

const NAV = [['games', '作品'], ['play', 'あそぶ'], ['about', 'スタジオ']];
const head = (r, at) => `<a class="skip" href="#main">本文へ</a><header><a class="brand" href="${to(r, '')}" aria-label="Studio Chronos トップへ">${MARK}<span>Studio<br>Chronos</span></a><nav aria-label="メニュー">${NAV.map(([p, n]) => `<a href="${to(r, p)}"${at.split('/')[0] == p ? ' aria-current="page"' : ''} data-nav="${p}">${n}</a>`).join('')}</nav></header>`;
const foot = r => `<footer><div class="in"><a class="brand" href="${to(r, '')}" aria-label="Studio Chronos トップへ">${MARK}<span>Studio<br>Chronos</span></a><nav aria-label="フッター">${[['', 'トップ'], ...NAV, ...games.map(g => ['games/' + g.id, g.name])].map(([p, n]) => `<a href="${to(r, p)}">${e(n)}</a>`).join('')}</nav><p>試作版。内容は変わることがあります。</p></div></footer>`;
const FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Marcellus&family=Zen+Antique&family=Zen+Kaku+Gothic+New:wght@500;700&display=swap">';
const doc = (r, p, body, extra) => { const g = pages[p], t = p ? `${g.t} | ${site.name}` : site.name;
  return `<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><title>${one ? 'Studio Chronos 試作' : e(t)}</title>
${one ? '<meta name="claude:search" content="Prototype of the official website of a game studio, Studio Chronos. Moves between a cinematic first page with great turning rings of time, a list of games, a page for each game, a play page and a page about the studio. Dark iron and fog colours with one red clock hand.">\n' : ''}<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="description" content="${e(g.d)}"><meta name="theme-color" content="#0d0e0e">${site.hidden && !one ? '<meta name="robots" content="noindex">' : ''}
<meta property="og:title" content="${e(t)}"><meta property="og:description" content="${e(g.d)}"><meta property="og:type" content="website"><meta property="og:image" content="${site.url}media/${g.img}.webp"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="${r}media/icon.svg" type="image/svg+xml">${FONT}${extra}</head>
${body}</html>
`; };
if (one) {
  const css = readFileSync(join(here, 'src/site.css'), 'utf8'), js = readFileSync(join(here, 'src/site.js'), 'utf8');
  const body = `<body data-single><div id="main">${head('', '')}${Object.entries(pages).map(([p, g]) => `<main id="p-${p ? p.replace('/', '-') : 'home'}"${p ? ' hidden' : ''}>${g.m('')}</main>`).join('\n')}${foot('')}</div><script>${js}</script></body>`;
  mkdirSync(dirname(one), { recursive: true }); writeFileSync(one, doc('', '', body, `<style>${css}</style>`));
} else for (const [p, g] of Object.entries(pages)) {
  const r = '../'.repeat(p ? p.split('/').length : 0), d = join(here, p);
  mkdirSync(d, { recursive: true });
  writeFileSync(join(d, 'index.html'), doc(r, p, `<body>${head(r, p)}<main id="main">${g.m(r)}</main>${foot(r)}<script src="${r}src/site.js"></script></body>`, `<link rel="stylesheet" href="${r}src/site.css">`));
  console.log(p || '(top)');
}
