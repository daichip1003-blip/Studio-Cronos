// The three inner pages. node pages.mjs - writes orekaku.html, project-02.html, studio.html beside this file; header, menu and foot are taken over from index.html. Then: node wrap.mjs index.html orekaku.html project-02.html studio.html
import { readFileSync as R, writeFileSync as W } from 'node:fs';
const I = R(new URL('index.html', import.meta.url), 'utf8'), cut = (a, b) => I.slice(I.indexOf(a), I.indexOf(b, I.indexOf(a)) + b.length), home = s => s.replace(/href="#(\w[\w-]*)"/g, 'href="index.html#$1"');
const bar = home(cut('<header>', '</header>')).replace('先頭へ', 'トップへ').replace('index.html#film', 'index.html'), sheet = home(cut('<nav id="sheet"', '</nav>')), word = cut('<div class="word"', '</span></div>'), nav = home(I.slice(I.indexOf('<nav aria-label="ページ">')).split('</nav>')[0] + '</nav>'), fonts = cut('<link rel="preconnect"', 'display=swap">');
const pic = (n, alt, extra = '') => `<picture><source media="(orientation:landscape)" srcset="media/${n}-wide.webp"><img src="media/${n}-tall.webp" alt="${alt}" ${extra}></picture>`;
const facts = L => `<dl>${L.map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('')}</dl>`, words = L => `<div class="words">${L.map(([a, b]) => `<div><h2>${a}</h2><p>${b}</p></div>`).join('')}</div>`;
const page = (file, title, about, body, next, go = '') => W(new URL(file, import.meta.url), `<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><title>${title} | Studio-Cronos</title>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="description" content="${about}"><meta name="robots" content="noindex"><meta name="theme-color" content="#0b0806">
<link rel="icon" href="brand/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="brand/icon-180.png">
${fonts}
<link rel="stylesheet" href="top.css"><link rel="stylesheet" href="page.css"></head>
<body class="past">
<a class="skip" href="#main">本文へ</a>
${bar}
${sheet}
<main id="main" class="${file.split('.')[0]}">
${body}
<section id="end"><p class="bye">${next}</p>${go && `<div class="go">${go}</div>`}
${nav}
${word}</section>
</main><script src="page.js"></script></body></html>
`);

page('orekaku.html', '俺格', 'スマホを横に持って、すぐ始まる対戦格闘。ボタンは5つ、21人の全員がちがう勝ち方をする。', `<section class="ring"><i aria-hidden="true"></i><img class="l" src="media/f-k.webp" alt=""><img class="r" src="media/f-p.webp" alt=""><h1><img src="media/orekaku-logo.webp" width="900" height="445" alt="俺格"></h1></section>
<section class="open"><p class="tag"><b>公開中</b>対戦格闘</p><p class="lead">スマホを横に持って、すぐ始まる。あとは、読み合い。</p><div class="go"><a class="btn hot" href="../../index.html">あそぶ</a></div>${facts([['人数', '1〜4人'], ['あそぶ場所', 'スマホのブラウザ（横画面）'], ['値段', '無料'], ['準備', 'いらない。開いたら始まる']])}</section>
<section class="shots"><video muted loop playsinline autoplay preload="metadata" src="media/orekaku.mp4" aria-label="俺格の実際の対戦画面"></video><div><img src="media/orekaku-1.webp" width="1440" height="810" alt="俺格の対戦画面" loading="lazy"><img src="media/orekaku-2.webp" width="1440" height="810" alt="技がぶつかる瞬間" loading="lazy"><img src="media/orekaku-3.webp" width="1440" height="810" alt="超必殺を出した場面" loading="lazy"></div></section>
<section>${words([['5つのボタンで、全部の技', '攻撃、技、ダッシュ、ガード、超必殺。方向を足せば、どの技も出る。覚えることを減らしたぶん、いつ出すかで勝負が決まる。'], ['21人、全員ちがう勝ち方', '炎の格闘家、居合の剣士、氷の紳士に、フライパンの達人まで。技も超必殺も構えも、同じものは一つもない。'], ['影は、待ってくれない', '「影ノ十番勝負」は、倒れるまで続く連戦。勝つたびに力をひとつ選び、どこまで行けるかを競う。'], ['友達のスマホと、そのまま対戦', '同じ番号を打ちこめば、1対1が始まる。4人まで入れる乱闘は、空いた席をコンピューターが埋める。']])}<p class="fine note">記録は、遊んだブラウザの中に残ります。前と同じブラウザで開くと、続きから遊べます。</p></section>`, 'さあ、もう一戦。', '<a class="btn hot" href="../../index.html">俺格であそぶ</a>');

page('project-02.html', 'Project 02', '開発準備中の3Dホラー。題名も公開日も、これから決めます。', `<section class="tall">${pic('corridor', '夜の学校の廊下。月明かりの中、いすが一つこちらを向いていて、奥の明かりの前に人影', 'fetchpriority="high"')}<div><h1>Project 02</h1><p class="state">開発準備中</p></div></section>
<section class="open"><p class="lead">夜の学校。<br>いすの向きが、さっきとちがう。</p><p class="plain">ブラウザでそのまま歩ける、3Dのホラーゲームを準備しています。まだ遊べるものはありません。上の絵はBlenderでつくったイメージで、ゲームの画面とはちがいます。</p>${facts([['いまの段階', '開発準備中'], ['ジャンル', '3Dホラー'], ['目標', 'スマホのブラウザで動くこと'], ['公開日', '未定']])}</section>
<section>${words([['見えない場所を、つくる', 'こわいのは、暗くて見えないところ。光を一つずつ置いて、画面の外で鳴る音と合わせて、その場にいる感じを出したい。'], ['最初は、廊下ひとつ', '物語より先に、歩ける廊下をひとつ仕上げます。スマホでなめらかに動いて、立ち止まるのがこわければ、その先へ進む。']])}<p class="fine note">内容は変わることがあり、中止になる場合もあります。</p></section>`, '芽が出たら、ここで。');

page('studio.html', 'スタジオ', 'Studio-Cronosは、オリジナルのゲームをつくるスタジオです。', `<section class="tall">${pic('make', '夜の麦畑に浮かぶ紙の灯籠。空にも町にも無数の明かり', 'fetchpriority="high"')}<div><p class="tag">スタジオ</p><h1>急がず、育てる。</h1></div></section>
<section class="open"><p class="lead">ゲームは、出した日から育ちはじめる。</p><p class="plain">遊んだ人の声で何度でも直して、長く残るものにします。最初の一粒は、ひとつの格闘ゲームでした。次は、3Dの暗闇へ向かいます。</p></section>
<section>${words([['押したら、始まる', 'ダウンロードを待たせない。リンクを開いたその場所が、ゲームの入口になる。'], ['いつものスマホで動く', '手元の一台でなめらかに動くまで、軽くする。'], ['まねで終わらせない', '好きな作品からは学ぶ。キャラクターも世界も手ざわりも、自分たちのものをつくる。'], ['ないものを、あると言わない', '準備中のものは、準備中と書く。遊べるようになったら、そのとき知らせる。']])}</section>`, 'いま、実っているもの。', '<a class="btn hot" href="orekaku.html">俺格を見る</a>');
