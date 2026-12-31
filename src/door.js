// ---------- the way in: the nine from the start under the name of the game, one touch, a word to everybody, and then the title
const DOOR={
 up(){/* the music begins by itself wherever the browser lets it; where it does not, with the very first touch, wherever that lands */if(!this.sn){this.sn=1;try{SND.init();SND.music('menu')}catch(e){}}const l=$('#load');if(l.querySelector('.gp')||!DATA.im.gt_all)return;const e=document.createElement('div');e.className='gp';e.innerHTML=`<u></u><img src="${DATA.im.gt_all}" alt=""><b class="wd lgo"></b>`;l.prepend(e);l.classList.add('gt1')},
 open(){const l=$('#load');if(location.protocol=='file:'&&location.hash!='#door')return l.remove();this.up();l.querySelector(':scope>i')?.remove();const p=l.querySelector(':scope>div:not(.gp)');p.className='go';p.textContent='タップでプレイ';l.classList.add('rdy');
  let st=0,t0=performance.now(),T=0;const end=()=>{if(st==2)return;st=2;clearTimeout(T);removeEventListener('keydown',key,true);l.classList.add('bye');setTimeout(()=>l.remove(),420)},
   tap=()=>{if(st==0){st=1;t0=performance.now();try{SND.play('don',.7,1.1)}catch(e){}if(scr!='ttl'&&scr!='cod')return end();/* thrown out of a fight: straight back into it */
     const n=document.createElement('div');n.className='nte';n.innerHTML='<p>本ゲームに登場するキャラクターは、すべて架空の存在であり、<br>実在する人物・団体とは一切関係ありません。</p>';l.append(n);T=setTimeout(end,3600)}else if(st==1&&performance.now()-t0>900)end()},
   key=e=>{e.stopImmediatePropagation();e.preventDefault();if(!e.repeat)tap()};
  l.addEventListener('click',e=>{e.stopPropagation();tap()});addEventListener('keydown',key,true)}};
gate=()=>DOOR.open();
// ---------- a present for everybody who types the word of the season. n = eggplants, to = the last moment. once for each account
const CAMP={W:'THANKYOU2026',K:'c26',n:100,to:Date.UTC(2027,0,7,15),t:'「THANKYOU2026」のプレゼント',
 got(){return Math.min(this.n,GROW.n('g'+this.K))},out(){return Math.min(this.n,GROW.n('h'+this.K))},
 code(v){if(v!=this.W)return'';if(this.got()){SND.play('back',.9);return'このプレゼントは、もう受け取った。1人1回まで'}if(Date.now()>=this.to){SND.play('back',.9);return'このプレゼントの期間は終わった'}
  GROW.add('g'+this.K,this.n);store.save();ACC.sync(1);SND.coin(.9,1.2);buzz(60);return`1年間ありがとう！　${egg(this.n)} をプレゼントに送った`}};
GIFT.list=(old=>function(){const l=old.call(this),v=CAMP.got()-CAMP.out();if(v>0)l.unshift([CAMP.K,CAMP.t,v]);return l})(GIFT.list);
GROW.eggs=(old=>function(){return old.call(this)+Math.min(CAMP.got(),CAMP.out())})(GROW.eggs);
// ---------- a present from the one who runs the game: it waits in the box of everybody, once for each account. to = the last moment it can be taken
const ADM={K:'a27',n:250,to:Date.UTC(2027,0,31,15),t:'管理者からのプレゼント',out(){return Math.min(this.n,GROW.n('h'+this.K))},left(){return Date.now()<this.to?this.n-this.out():0}};
GIFT.list=(old=>function(){const l=old.call(this),v=ADM.left();if(v>0)l.unshift([ADM.K,ADM.t,v]);return l})(GIFT.list);
GIFT.take=(old=>function(k){if(k==ADM.K){const v=ADM.left();if(v>0){GROW.add('h'+k,v);GHI.add(ADM.t,v)}}else old.call(this,k)})(GIFT.take);
GROW.eggs=(old=>function(){return old.call(this)+ADM.out()})(GROW.eggs);
// ---------- 1戦だけ: one against one, or everybody against everybody with three of the machine's
function versusCpu(){duo('1戦だけ','VERSUS CPU',{s:'1対1で、サクッと1本',f:()=>levels()},{s:'CPU 3人と、最後の1人になるまで',f:()=>levels(1)})}
