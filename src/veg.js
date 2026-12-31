// ---------- what belongs to the hidden one and the one above, and to the hidden level of the brawl. none of it stands in the news
const VEG={
 // both words found: from then on there is one more page among the missions. the counts add up over all phones of an account
 on:()=>GROW.n('zk')>0&&GROW.n('zs')>0,
 L:[['z1','#回勝つ',10,200],['z2','超必殺でとどめを#回さす',5,200],['z3','ゴールデン茄子モードのまま#回勝つ',3,300],['z4','1発もくらわずに#回勝つ',3,300],['z5','「つよい」のタイマンで#回勝つ',5,300],['z6','みんなで乱闘で#回1位',3,300],['z7','合計#ダメージ',100000,300],['z8','影ノ十番勝負で#番をこえる',20,500],['z9','鬼を#回たおす',1,600]],
 full(){return this.L.every(q=>GROW.n(q[0])>=q[2])},
 eggs(){return this.L.reduce((a,q)=>a+(GROW.n(q[0])>=q[2]?q[3]:0),0)},
 PZ:1000,
 // a fight of his is over
 count(m,S,T){if(S.ch!='n'||!this.on())return;const b=this.L.map(q=>GROW.n(q[0])>=q[2]),f=this.full(),A=(k,v=1)=>v>0&&GROW.add(k,v),g=G&&G.f&&G.f.find(x=>x.ch=='n'&&x.ctl!='cpu'),W=S.win;if(W){A('z1');if(T&&T.fin=='u')A('z2');if(g&&g.gold>0||this.gw)A('z3');if(S.clean)A('z4');if(m=='t'&&!ONI&&store.d.lv==2)A('z5');if(m=='r')A('z6');if(ONI&&(m=='t'||m=='r'))A('z9')}A('z7',Math.min(S.dealt,5e4));if(m=='s'&&RUN.s&&W){const n=RUN.s.i+1,h=GROW.n('z8');if(n>h)A('z8',n-h)}
  this.L.forEach((q,i)=>{if(!b[i]&&GROW.n(q[0])>=q[2]){GHI.add('茄子ミッション '+this.word(q),q[3]);toast(`茄子ミッション達成　<b>${this.word(q)}</b>　${egg(q[3])}`,1)}});if(!f)this.all()},
 all(){if(!this.on()||!this.full()||CD.all().NQ)return;const c=ALPHA[Math.random()*ALPHA.length|0];CD.give(c,'a','NQ');GHI.add('茄子ミッション ぜんぶ達成',0,0);CD.put();toast(`茄子ミッション ぜんぶ達成!　<b>${CH[c].name} ${SRS.a.t}</b> と ストック経験値 ${this.PZ.toLocaleString()}`,1)},
 word:q=>q[1].replace('#',q[2].toLocaleString()),
 html(){return`<p class="nt vgt">なすびボーイ または スーパーなすびボーイで</p>`+this.L.map(q=>q[0]=='z9'&&!SEC.d().oni&&GROW.n('z9')<1?`<li><span>？？？</span><em></em><b>${egg(q[3])}</b></li>`:MYP.row(this.word(q),GROW.n(q[0]),q[2],q[3],GROW.n(q[0])>=q[2])).join('')+`<li class="all ${this.full()?'ok':''}"><span>ぜんぶ達成で Series1α 1体 ＋ ストック経験値${this.PZ.toLocaleString()}</span><em>${this.full()?'達成':this.L.filter(q=>GROW.n(q[0])>=q[2]).length+' / '+this.L.length}</em><b></b></li>`}};
GROW.eggs=(old=>function(){return old.call(this)+VEG.eggs()})(GROW.eggs);
CD.stock=(old=>function(){return old.call(this)+(this.all().NQ?VEG.PZ:0)})(CD.stock);
{let T0=null;const tk=TRK.take;TRK.take=function(...a){return T0=tk.apply(this,a)};GROW.done=(old=>function(m,S){T0=null;const R=old.call(this,m,S);if(R){VEG.count(m,S,T0);store.save()}return R})(GROW.done)}
MYP.mis=(old=>function(){if(!VEG.on())return this.mv=='z'?(this.mv='',old.call(this)):old.call(this);const b=`<button data-m="z" class="${this.mv=='z'?'on':''}">茄子</button>`;if(this.mv!='z')return old.call(this).replace('</div><div class="scw">',b+'</div><div class="scw">');this.mv='';const h=old.call(this);this.mv='z';return h.replace('class="on"','').replace('</div><div class="scw">',b+'</div><div class="scw">').replace(/<ul class="ms">[^]*<\/ul>/,()=>`<ul class="ms">${VEG.html()}</ul>`)})(MYP.mis);
// the two words, once each. nothing is said about it
SEC.found=(old=>function(k){if(k=='na'&&!GROW.n('zk')){GROW.add('zk');store.save();ACC.sync(1)}return old.call(this,k)})(SEC.found);
SUPER.go=(old=>function(...a){if(!GROW.n('zs')){GROW.add('zs');store.save();ACC.sync(1)}return old.apply(this,a)})(SUPER.go);
title=(old=>()=>{old();if(SEC.d().na&&!GROW.n('zk')){GROW.add('zk');store.save()}VEG.all()})(title);
// ---- the one above: five jumps, a rain as wide as the picture, dark stars as fast as the button
AB.jump=(old=>f=>{if(old(f))return true;if(f.sx&&(f.aj||0)<4){f.aj=(f.aj||0)+1;return true}return false})(AB.jump);
hStep=(old=>f=>{if(f.sx&&f.st=='atk'&&f.m){if(f.mv=='s1'){if(f.t<12)f.t=12;if(f.t>=20&&f.buf.k>0&&!(f.J&&(f.J.l||f.J.r||f.J.d))){f.buf.k=0;f.start('s1');f.t=11}}
  if(f.mv=='su2'){const n=(f.t-8)/2.5,o=f.op;if(f.t>=8&&f.t<=84&&(f.t-8)%5==0)for(const s of[-1,1])shoot(f,'rain',{x:cl(o.x+s*(260+(f.t*137%760)),-STG,STG),y:1350+(f.t*53%240),vy:-10,big:0,life:120,rt:f.t*1.7+s,gold:f.gold>0})}}old(f)})(hStep);
// ---- a run of his is written down like any other, and comes back after the phone has thrown the page away
RUN.keep=(old=>function(){const s=this.s;if(s&&s.ch=='n')s.sx=SUP;return old.call(this)})(RUN.keep);
RUN.resume=(old=>function(){const r=this.sd().run;if(r&&r.ch=='n'){SUPER(r.sx?1:0);if(r.sx)SUPER.gold().catch(()=>{});unlocked=true}return old.call(this)})(RUN.resume);
RUN.menu=(old=>function(v){const r=store.d.run;if(r&&r.ch=='n'&&!unlocked){SUPER(r.sx?1:0);unlocked=true}return old.call(this,v)})(RUN.menu);
// ---------- the hidden level, in the brawl too: three who read every move, and rather go for you than for each other
const AIO={n:'鬼',re:5,gd:.95,ag:1.2,cb:1,ap:1,sp:.95,su:1,th:.6,hp:2000,dm:1};
BR.near=(old=>function(f,x,y,dir){const b=old.call(this,f,x,y,dir);if(!G.oni||f.ctl!='cpu')return b;const p=G.f[this.me];if(!p||p===f||!this.al(p)||p===b||!b)return b;const d=o=>Math.abs(o.x-x)+Math.abs(o.y-y)*1.3;return d(p)<d(b)*G.oni.pl?p:b})(BR.near);
BR.pick=(old=>function(tr){const o=!tr&&(this.go_||scr=='res'&&this.oni)?1:0;this.go_=0;old.call(this,tr);this.oni=ONI=o})(BR.pick);
BR.solo=(old=>function(c){if(!this.oni||this.tr_||BN.on)return this.oni=0,old.call(this,c);ONI=1;const s=this.start;this.start=function(o){this.start=s;o.lv=AIO;o.oni=1;return s.call(this,o)};try{return old.call(this,c)}finally{this.start=s}})(BR.solo);
newGame=(old=>o=>{old(o);if(!o.oni||!o.br)return;G.oni={pl:BR.OP};for(const f of G.f)if(f.ctl=='cpu'){f.hp=f.lag=f.max=Math.round(f.max*BR.OH);f.dm=(f.dm||1)*BR.OD}})(newGame);BR.OH=.9;BR.OD=.95;BR.OP=1.4;
