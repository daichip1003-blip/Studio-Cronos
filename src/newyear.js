// ---------- what was taken out of the present box, and when: the last sixty
const GHI={esc:s=>String(s).replace(/<[^>]*>/g,' ').replace(/[<>&"]/g,'').trim().slice(0,40),
 good:l=>(Array.isArray(l)?l:[]).slice(0,80).filter(a=>Array.isArray(a)&&Number.isInteger(a[0])&&a[0]>0&&a[0]<1e8&&typeof a[1]=='string'&&Number.isInteger(a[2])&&Number.isInteger(a[3])).map(a=>[a[0],GHI.esc(a[1]),cl(a[2],0,1e6),cl(a[3],0,1e5)]),
 merge(a,b){const s=new Set(),o=[];for(const r of[...(a||[]),...(b||[])]){const k=JSON.stringify(r);if(!s.has(k)){s.add(k);o.push(r)}}return o.sort((x,y)=>y[0]-x[0]).slice(0,60)},
 add(t,e,n=0){store.d.gh=this.merge([[CD.min(),this.esc(t),e|0,n|0]],store.d.gh)},
 when:t=>{const d=new Date(t*6e4+324e5);return`${d.getUTCMonth()+1}/${d.getUTCDate()} ${d.getUTCHours()}:${String(d.getUTCMinutes()).padStart(2,'0')}`},
 open(back){MYP.frame('受け取り履歴','HISTORY');SHOP.tap=()=>{};const l=store.d.gh||[];$('#hub').innerHTML=`<div class="myp oth"><div class="scw"><ul class="ms gf hi">${l.map(r=>`<li><s class="${r[2]?'eg':'eg no'}"></s><span>${r[1]}</span><b>${r[2]?'＋'+r[2]:r[3]?r[3]+'個':''}</b><em>${this.when(r[0])}</em></li>`).join('')||'<p class="nt">まだ何も受け取ってない</p>'}</ul></div></div>`;LGL.go(0,1);menu('#mnu',[{t:'もどる',f:back}],{back})}};
GIFT.take=(old=>function(k){const g=this.list().find(q=>q[0]==k);old.call(this,k);if(g)GHI.add(g[1],g[2],g[4]||0)})(GIFT.take);
// ---------- the first three days of the year: something for the first visit of each, and a figure for fifty wins.
// what somebody has got is a count that only goes up, so two phones of one account never get it twice
const NY={W:50,
 day(){const t=CLK.now();return t>=NYA&&t<NYZ?1+((t-NYA)/864e5|0):0},
 got:d=>GROW.n('ny'+d)>0,
 due(){const d=this.day();return d&&!this.got(d)?d:0},
 wins:()=>GROW.n('nyw'),
 // half as much experience again, the day it came and the six after it
 half:()=>GROW.n('ny2')>0&&CLK.now()<JST(2027,1,9),
 take(d){if(this.got(d))return;GROW.add('ny'+d);GHI.add(`お年玉 ${d}日目`,d==1?100:0);if(d==3)CD.give('m','n','NY3');CD.put();},
 // fifty reached: it is given as soon as anybody looks, also when the wins came together from two phones
 fifty(){if(this.wins()<this.W||CD.all().NY5)return 0;CD.give('D','n','NY5');GHI.add('正月ミッション 50勝',0);CD.put();return 1},
 PR:[['エッグプラント','100'],['経験値 1.5倍','7日間'],['めぐる','Series2027正月']],
 face:c=>{const f=CD.fig({c,s:'n'});return`<div class="fc">${faceImg(f,0,330,330,1.02)}</div>`},
 prize(d){return d==1?`<div class="pz"><s class="eg"></s><b class="num">100</b></div>`:d==2?`<div class="pz">${icn('up','B')}<b class="num">×1.5</b></div>`:`<div class="pz ch" style="--sc:${el('m')[2]};--sd:${el('m')[3]}">${this.face('m')}</div>`},
 // the page with the three envelopes. today's is opened by the finger
 open(then=title){const t=this.day();show('gch');M=null;document.body.classList.remove('hub');clearInterval(GCH.t);const e=$('#gch'),cell=d=>{const g=this.got(d),now=d==t&&!g,past=d<t&&!g;return`<button class="pb ${g?'got':now?'now':past?'past':'yet'}" ${now?'data-open="1"':''}><em>1月${d}日</em><div class="ev"><i data-bg="gx_p"></i>${this.prize(d)}</div><b>${this.PR[d-1][0]}</b><u>${this.PR[d-1][1]}</u></button>`};
  e.innerHTML=`<div class="gbg" data-bg="gx_y"></div><div class="nyh"><h2>あけまして<br>おめでとう</h2><p>お年玉ログインボーナス</p></div><div class="nyr">${[1,2,3].map(cell).join('')}</div><p class="nyt"></p><button class="nyo">とじる</button>`;pack('gc').then(()=>GCH.bg()).catch(()=>{});const say=s=>e.querySelector('.nyt').innerHTML=s,off=e.querySelector('.nyo'),nx=()=>{e.onpointerup=null;then()};off.hidden=!!this.due();say(this.due()?'今日のポチ袋をタップ':this.got(3)?'3日間 ありがとう!':'また明日');
  off.onclick=v=>{v.stopPropagation();SND.play('ok',.7);nx()};const b=e.querySelector('[data-open]');if(b)b.onclick=v=>{v.stopPropagation();if(!this.due())return;const d=t;this.take(d);b.removeAttribute('data-open');SND.play('swL',.8,.9);b.classList.add('opn');setTimeout(()=>{SND.coin(1,1.1);if(d==3)SND.play('gold',.8,1.1);buzz(70);b.classList.remove('now');b.classList.add('got');say(d==1?`${egg(100)} をもらった!`:d==2?'1月8日まで、もらえる経験値が <b>1.5倍</b>':'<b>めぐる</b> Series2027正月 が仲間になった!');off.hidden=false},620)}},
 // the figure that fifty wins bring
 meet(c,s,then,h){show('gch');M=null;clearInterval(GCH.t);const f=CD.fig({c,s});faces(f).catch(()=>{});const e=$('#gch');e.innerHTML=`<div class="gbg" data-bg="gx_y"></div><div class="gfg"><div class="fg r"><img src="${pic('A_'+f)}" alt=""></div></div><div class="ginf in nym" style="--sc:${el(c)[2]};--sd:${el(c)[3]}"><small>${h}</small><em>${SRS[s].t}</em><h3>${CH[c].name}</h3><q>「${CH[c].line}」</q><p class="up">仲間になった!</p></div><button class="nyo">とじる</button>`;pack('gc').then(()=>GCH.bg()).catch(()=>{});SND.play('gold',1,1.1);buzz(120);e.querySelector('.nyo').onclick=v=>{v.stopPropagation();SND.play('ok',.7);then()}},
 // looked at each time the title comes up
 see(){if(scr!='ttl'||SIGNUP.on||SIGNUP.due()||$('#inv')||$('#load'))return;if(this.fifty())return this.meet('D','n',title,'正月ミッション 50勝');if(this.due())this.open()},
 // the row among the missions
 row(){if(!NYIN()&&!this.wins())return'';const n=this.wins(),ok=!!CD.all().NY5,t=Math.max(0,NYZ-CLK.now()),h=t/36e5|0;if(!NYIN()&&!ok)return'';return`<li class="nyq ${ok?'ok':''}"><span><small>三が日限定</small>どのモードでもいいから 50勝</span><i><u style="transform:scaleX(${Math.min(1,n/this.W)})"></u></i><em>${ok?'達成':`${Math.min(n,this.W)} / ${this.W}`}</em><b>${ok?'':h>47?'あと'+(h/24|0)+'日':h?'あと'+h+'時間':'あと'+(t/6e4|0)+'分'}</b><p>かずき <small>Series2027正月</small></p></li>`}};
GROW.eggs=(old=>function(){return old.call(this)+(this.n('ny1')>0?100:0)})(GROW.eggs);
GROW.done=(old=>function(m,S){const a=this.n('xp'),R=old.call(this,m,S);if(!R)return R;if(NY.half()){const v=Math.round(R.x*.5);this.add('xp',v);R.x+=v;R.P.push(['お年玉 1.5倍',v]);R.L1=this.lv()}if(S.win&&NYIN()&&!CD.all().NY5){this.add('nyw');const n=NY.wins();if(n<=NY.W&&(n%10==0||n==1||n==NY.W-1))toast(`正月ミッション　<b>${n} / ${NY.W}勝</b>`,0,null,'ny')}store.save();return R})(GROW.done);
MYP.day=(old=>function(){return NY.row()+old.call(this)})(MYP.day);
title=(old=>()=>{old();setTimeout(()=>NY.see(),450)})(title);
// ---------- 影ノ十番勝負: what a fight brought is shown after each of them, not only at the end
RUN.won=(old=>function(ok){const l=GROW.last,r=old.call(this,ok),R=GROW.last;if(R&&R!==l&&ok&&this.s&&!this.s.day)RSTR.go(R);return r})(RUN.won);
const RSTR={s:new Set(),go(R){const t0=performance.now(),t=()=>{if(performance.now()-t0>9e3||scr=='ttl')return;if(scr!='crd')return setTimeout(t,120);$('#rgx')?.remove();const e=document.createElement('div');e.id='rgx';const up=R.L1.l-R.L0.l,b=up?1:R.L1.x/R.L1.m;e.innerHTML=`<b>Lv.<i>${R.L0.l}</i></b><span><u style="transform:scaleX(${R.L0.x/R.L0.m})"></u></span><em>＋${R.x}<small>経験値</small></em>`;$('#crd').append(e);const u=e.querySelector('u');setTimeout(()=>{u.style.transform=`scaleX(${b})`;if(up)setTimeout(()=>{e.querySelector('i').textContent=R.L1.l;u.style.transition='none';u.style.transform='scaleX(0)';void u.offsetWidth;u.style.transition='';u.style.transform=`scaleX(${R.L1.x/R.L1.m})`},700)},250);
   if(up)toast(`レベル <b>${R.L1.l}</b> にアップ!`,0,'crd');for(const w of R.dn.slice(0,2))toast(`今日のミッション <b>${w}</b>`,0,'crd');for(const[k,q]of R.news.slice(0,2)){const w=MIS[k[0]].find(z=>z[0]==k.slice(2));toast(`ミッション達成　<b>${GROW.word(w,q-1)}</b>　${egg(MPAY[q-1])}`,0,'crd')}for(const w of R.dn)this.s.add(w);for(const n of R.news)this.s.add(n+'');ACC.sync(1)};setTimeout(t,120)}};
show=(old=>id=>{$('#rgx')?.remove();return old(id)})(show);
GROW.strip=(old=>function(R,run){if(R&&RSTR.s.size){R={...R,dn:R.dn.filter(w=>!RSTR.s.has(w)),news:R.news.filter(n=>!RSTR.s.has(n+''))};RSTR.s.clear()}return old.call(this,R,run)})(GROW.strip);
