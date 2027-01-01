// The games. One entry here is one card on the first page, one line in the menu and one in the foot. The first one stands in front.
// To add a game: put its picture (16:9, and a tall one if it has one) into media/, write an entry, then  node games.mjs && node pages.mjs && node wrap.mjs index.html orekaku.html project-02.html studio.html
//   play: where it starts. Leave it out while it cannot be played yet; then `state` says so.   film: a short silent video, shown while the card is in view
//   ground, ink, key: the card's own colours
import { readFileSync as R, writeFileSync as W } from 'node:fs';
export const games = [
  { id: 'orekaku', name: '俺格', kind: '対戦格闘', play: '../../index.html', page: 'orekaku.html', logo: ['media/orekaku-logo.webp', 900, 445], pic: 'media/orekaku-1.webp', film: 'media/orekaku.mp4', alt: '俺格の実際の対戦画面',
    line: 'ボタンは5つ。21人の、本気のけんか。', about: 'スマホを横に持って、すぐ始まる対戦格闘。むずかしいコマンドはありません。', facts: ['無料', 'インストールなし', '1〜4人'], ground: '#ffce1f', ink: '#0b0806', key: '#0b0806', on: '#ffce1f' },
  { id: 'project-02', name: 'Project 02', kind: '3Dホラー', state: '開発準備中', page: 'project-02.html', pic: 'media/corridor-wide.webp', alt: '夜の学校の廊下。いすが一つこちらを向いていて、奥の明かりの前に人影',
    line: '誰もいないはずの廊下で、いすが一つ、こちらを向いている。', about: '夜の学校を歩くホラーゲーム。まだ遊べません。題名も公開日も、これから決めます。', facts: [], ground: '#0a121d', ink: '#dbe6f3', key: '#dbe6f3', on: '#04070c', cold: 1 },
];
const arrow = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z"/></svg>';
const card = (g, i) => `<article id="${g.id}" class="g${i ? '' : ' first'}${g.cold ? ' cold-g' : ''}" style="--gr:${g.ground};--gi:${g.ink};--gk:${g.key};--go:${g.on}"><div class="in">
<a class="pic" href="${g.play || g.page}" tabindex="-1" aria-hidden="true"><img src="${g.pic}" width="1600" height="900" alt="${g.alt}"${i ? ' loading="lazy"' : ''}>${g.film ? `<video muted loop playsinline preload="none" data-src="${g.film}"></video>` : ''}</a>
<div class="txt">${g.logo ? `<h3><img src="${g.logo[0]}" width="${g.logo[1]}" height="${g.logo[2]}" alt="${g.name}"></h3>` : `<h3>${g.name}</h3>`}<p class="kind">${g.state ? `<b>${g.state}</b>` : ''}${g.kind}</p><p class="line">${g.line}</p><p class="about">${g.about}</p>${g.facts.length ? `<ul>${g.facts.map(f => `<li>${f}</li>`).join('')}</ul>` : ''}
<div class="go">${g.play ? `<a class="btn play" href="${g.play}" aria-label="${g.name}であそぶ">${arrow}あそぶ</a>` : ''}<a class="btn more" href="${g.page}" aria-label="${g.name}をくわしく見る">くわしく見る</a></div></div></div></article>`;
const now = games.find(g => g.play), put = (s, k, v) => { const a = `<!--${k}-->`, b = `<!--/${k}-->`, i = s.indexOf(a), j = s.indexOf(b); if (i < 0 || j < 0) throw Error(k); return s.slice(0, i + a.length) + v + s.slice(j); };
if (process.argv[1].endsWith('games.mjs')) {
  const f = new URL('index.html', import.meta.url); let s = R(f, 'utf8');
  s = put(s, 'cards', '\n' + card(games[0], 0) + `\n<div class="shelf">\n${games.slice(1).map((g, i) => card(g, i + 1)).join('\n')}\n</div>\n`);
  s = put(s, 'menu', games.map(g => `<li><a href="${g.play || g.page}"><b>${g.name}</b><span>${g.play ? 'いますぐあそぶ' : g.state}</span></a></li>`).join(''));
  s = put(s, 'foot', games.map(g => `<a href="${g.page}">${g.name}</a>`).join(''));
  for (const k of ['quick', 'quick2', 'quick3', 'quick4']) s = put(s, k, `<a class="btn hot" href="${now.play}">${now.name}であそぶ</a>`);
  W(f, s);
}
