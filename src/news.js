// ---------- what is new: a page of notices, the newest first. the first entry is the version this copy carries
// only things players should know about; small repairs and moved buttons are not listed and keep the version.
// numbers: 1.<something big>.<something smaller>
const NEWS=[
 {v:'1.5.1',d:'1/1',t:'図鑑とアイテムのまとめ使い',l:['マイページに「キャラクター図鑑」を追加。持ってないキャラも、Lv.100・覚醒ずみの強さと技が見れる','アイテムを何個でも重ねて、一気に使える。あと何戦効くかも、選ぶ時・試合のあと・ショップで見れる','試合前のキャラ選択で、体力・攻撃・速さが数字で見れる','試合のあとに、使ったキャラのレベルと、次のレベルまでの経験値が見れる']},
 {v:'1.5.0',d:'1/1',t:'あけましておめでとう！ お正月アップデート',w:'<b>お年玉ログインボーナス</b> 1/1〜1/3。その日はじめて開いた時にもらえる。1日目 エッグプラント100個、2日目 経験値1.5倍を1週間、3日目 <b>めぐる(Series2027正月)</b>',wh:'お年玉',l:['正月ミッション：1/3までに、どのモードでもいいから合計50勝で <b>かずき(Series2027正月)</b>','ガチャが始まった。ノーマルガチャは1連25、10連250エッグプラント。ショップでキャラを買うのは終わり','1/7までの期間限定ガチャ「Series1α第一弾」。αは20%強くて、1人に1つ特別な能力がある。3・6・9回目はαが必ず出る',...(DATA.sp.K00?['新キャラ「島ちゃん」。ノコギリ、トンカチ、はんだ付け、直定規ガンダム']:[]),'キャラクターにレベルがついた。最大100で、1上がるごとに1%強くなる。同じキャラを重ねる特訓10回で、覚醒','フレンドをパーティーに招待して、ボイスチャットしながら遊べる','フレンドが今なにしてるか、既読、相手が記入中かが見える','影ノ十番勝負の途中でも、経験値とミッションのごほうびがもらえる','プレゼントで、受け取った履歴が見れる','はじめの画面に「ログイン」を追加。別のスマホでも続きから遊べる']},
 {v:'1.4.0',d:'12/29',t:'2026年 最後のアップデート',w:'1/7まで。タイトルの「秘密のコード」で <b>THANKYOU2026</b> と打つと、エッグプラント100個のプレゼント。1人1回まで',wh:'プレゼント',l:['「1戦だけ」で乱闘が遊べる。CPU 3人と4人で、敵の強さも選べる。強いほど経験値も多い','文字を打つ画面に、ローマ字入力を追加。スマホのキーボードと同じ並び','「秘密のコード」で数字が打てる','ゲームのはじめに、タイトル画面を追加']},
 {v:'1.3.0',d:'12/29',t:'フレンドとチャット・さそい',w:'年始のアップデートで、ガチャが始まる。始まったら、ショップで好きなキャラを選んで買えなくなる。ほしいキャラがいる人は、今のうちに',l:['フレンドとチャットができる。マイページの「フレンド」から','遊んでるフレンドを、タイマンか乱闘にさそえる。試合中の人には、試合が終わったら届く','「1戦だけ」は、相手が強いほど経験値が多い。ふつう1.5倍、つよい1.8倍','今日の影に、順位のごほうびを表示','音量を、右のバーで好きなように変えられる','長押しで文字が選ばれて、青くなるのを直した','ランキングの点数が、右で切れるのを直した','プレイ時間のランキングのキャラが、マイページで選んだキャラになった']},
 {v:'1.2.2',d:'12/26',t:'プレゼントとプロフィールのキャラ',l:['もらったエッグプラントや買ったアイテムは、プレゼントに届く。受け取ると使える','マイページで、プロフィールのキャラを選べるようにした','キャラの解放は、強いキャラほど高くした（100〜200）']},
 {v:'1.2.1',d:'12/26',t:'スティックの直しと、お知らせ',l:['スティックを離しても、同じ方向に倒れたままになるバグを直した','試合が終わった画面で、ミッションを見れるようにした。クリアしたやつも出る','お知らせのページを作った。まだ見てない時は光る']},
 {v:'1.2.0',d:'12/26',t:'レベル・ミッション・ショップ・フレンド',l:['試合をすると経験値が入って、レベルが上がる。上がるとエッグプラントがもらえる','今日のミッションが毎日4つ。モードごとのミッションも30種類ずつ','ショップで、キャラの解放とアイテムの購入','かずき以降の9人はロック。エッグプラントは最初から100もらえる。練習なら全員試せる','マイページとフレンド。オンラインのフレンドを対戦にさそえる','今日の影の1〜3位に、次の日エッグプラント','Jakeの口癖を「Hello, everybody Jake here」にした']},
 {v:'1.1.1',d:'12/26',t:'アカウントとランキング',l:['最初にアカウントを作るようにした','タイトルに「ランキング」ボタン。総プレイ時間の順位が見れる','影ノ十番勝負が、途中で読み込みのまま止まるのを直した','キャラの「決定」が、1回で反応するようにした']},
 {v:'1.1.0',d:'12/26',t:'みんなで乱闘',l:['「友達と対戦」に、最大4人の乱闘を追加','練習でも、乱闘をためせる','キャラの絵をくっきりさせた']}];
const NWS={
 mark(){if(store.d.nwv=='3.1')store.d.nwv='1.2.1';/* the same notice under its first number */$('#nwb').classList.toggle('new',store.d.nwv!==NEWS[0].v)},
 open(){store.d.nwv=NEWS[0].v;store.save();MYP.frame('お知らせ','NEWS');SHOP.tap=()=>{};menu('#mnu',[{t:'バグを報告',s:'くわしい情報をコピー',f:()=>DIAG.open()},{t:'もどる',f:title}],{i:1,back:title});
  $('#hub').innerHTML=`<div class="myp oth"><div class="scw"><div class="nws">${NEWS.map((n,i)=>`<section class="${i?'':'top_'}"><h4><b>Ver ${n.v}</b>${n.t}<em>${n.d}</em></h4>${n.w?`<p class="wrn"><b>${n.wh||'注意'}</b>${n.w}</p>`:''}<ul>${n.l.map(t=>`<li>${t}</li>`).join('')}</ul></section>`).join('')}</div></div></div>`;LGL.go(0,1)}};
$('#nwb').onclick=()=>{SND.play('ok',.8);NWS.open()};
$('.logo small').onclick=e=>{e.stopPropagation();SND.play('ok',.8);NWS.open()};
title=(old=>()=>{old();$('.logo small').innerHTML=`<u>Ver ${NEWS[0].v}</u>　${BD} 更新`;NWS.mark()})(title);
// ---------- missions, seen from the result: what this fight has brought, the four of today, and those of the mode just played
const GMS={
 gl:GLIDE($('#res'),()=>document.querySelector('#gms .scw'),()=>document.querySelector('#gms .scw>*')),
 off(){$('#gms')?.remove()},
 open(R){this.off();const e=document.createElement('div');e.id='gms';e.className='myp';let v=0;const T=[['この試合・今日',()=>{const n=R.dn.filter(t=>t!='ぜんぶ達成!').map(t=>MYP.row(t,1,1,5,1)).concat(R.dn.includes('ぜんぶ達成!')?MYP.row('今日の4つ ぜんぶ達成',1,1,20,1):[],R.news.map(([k,q])=>MYP.row(GROW.word(MIS[k[0]].find(z=>z[0]==k.slice(2)),q-1),1,1,MPAY[q-1],1)));return`<h4>この試合でクリア</h4>${n.join('')||'<p class="nt">なし</p>'}<h4>今日のミッション</h4>${MYP.day()}`}],[GMO[R.m],()=>MYP.goal(R.m)],['クリアずみ',()=>MYP.gone(R.m)]],dr=()=>{e.innerHTML=`<div class="hd_">ミッション<button data-x="1">とじる</button></div><div class="tabs">${T.map((t,i)=>`<button data-v="${i}" class="${i==v?'on':''}">${t[0]}</button>`).join('')}</div><div class="scw"><ul class="ms">${T[v][1]()}</ul></div>`;this.gl.go(0,1)};
  e.onclick=q=>{q.stopPropagation();const b=q.target.closest('button');if(!b)return;SND.play('ok',.7);if(b.dataset.x)return this.off();v=+b.dataset.v;dr()};$('#res').append(e);dr()}};
GROW.strip=(old=>function(R){this.lsR=R;GMS.off();old.call(this,R);const e=$('#gx');if(!e||!R)return;const n=R.dn.length+R.news.length,b=document.createElement('button');b.innerHTML=`ミッション${n?`<s>${n}</s>`:''}`;b.onclick=q=>{q.stopPropagation();SND.play('ok',.8);GMS.open(R)};e.append(b)})(GROW.strip);
