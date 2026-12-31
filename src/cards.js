// ---------- the clock everybody shares: the one of the server the page came from, so a phone set wrong opens nothing early and misses nothing
const CLK={o:0,at:-1e9,now(){return Date.now()+this.o},
 async see(){if(!/^http/.test(location.protocol)||performance.now()-this.at<6e5)return;this.at=performance.now();try{const t=Date.now(),r=await fetch('ver.txt?t='+t,{cache:'no-store'}),d=Date.parse(r.headers.get('date')||'');if(d){const o=d+500-(t+Date.now())/2;this.o=Math.abs(o)>9e4?o:0}}catch(e){}}};
CLK.see();
const JST=(y,m,d,h=0,n=0)=>Date.UTC(y,m-1,d,h-9,n),NYA=JST(2027,1,1),NYZ=JST(2027,1,4),ALZ=JST(2027,1,8),NYIN=()=>{const t=CLK.now();return t>=NYA&&t<NYZ},ALIN=()=>{const t=CLK.now();return t>=NYA&&t<ALZ};
// ---------- the figures one owns. every one is a thing of its own, with its own level and training, even when two have the same name.
// store.d.cd: id -> [who + series, when (minutes), where it went, {phone: experience}]. where: '' here, 'x' stock experience, 'e' eggplants, else the id of the one it trained.
// nothing is ever taken off the list: what somebody gave or got is counted from it again each time, so two phones of one account can not lose or double anything
const SRS={1:{t:'Series1',k:1},a:{t:'Series1α',k:1.2},n:{t:'Series2027正月',k:1.1}},
 NYC={m:'E',D:'I'},NYB={E:'m',I:'D'}, // the two of the new year have pictures and moves of their own
 ALPHA=['m','k','a','i','e','o'],
 ABL={m:['追い風','歩きとダッシュが15%速い'],k:['燃える闘魂','体力が半分以下になると、攻撃力20%アップ'],a:['鉄のからだ','体力の減りが10%遅い'],i:['冷静','必殺ゲージが25%たまりやすい'],e:['あやつり上手','技と必殺の威力が12%アップ'],o:['見切り','相手のスキに当てると、威力25%アップ']},
 CLV=100,CTR=10;
const CD={
 all(){return store.d.cd||(store.d.cd={})},
 // the ones that are here, as something handy
 of(id){const a=this.all()[id];return a&&{id,c:a[0][0],s:a[0][1],t:a[1],g:a[2]||'',x:Object.values(a[3]||{}).reduce((p,q)=>p+q,0)}},
 list(f){const o=[];for(const id in this.all()){const q=this.of(id);if(!q.g&&(!f||f(q)))o.push(q)}return o},
 fig:q=>q.s=='n'?NYC[q.c]&&INFO[NYC[q.c]]&&DATA.sp[NYC[q.c]+'00']?NYC[q.c]:q.c:q.c,
 lv(q){let l=1,x=q.x;while(l<CLV&&x>=GROW.need(l))x-=GROW.need(l++);return{l,x:l<CLV?x:0,m:l<CLV?GROW.need(l):0}},
 tr(id){let n=0;for(const k in this.all())if(this.all()[k][2]==id)n++;return Math.min(CTR,n)},
 aw(id){return this.tr(id)>=CTR},
 // the word that travels with a fighter into a fight: series, level, awake
 tag(q){return q?`${q.s}:${this.lv(q).l}:${this.aw(q.id)?1:0}`:''},
 read(t){const m=/^([1an]):(\d{1,3}):([01])$/.exec(t||'');if(!m)return null;const l=cl(+m[2],1,CLV);return{s:m[1],l,a:+m[3],k:SRS[m[1]].k*(1+(l-1)/100)*(+m[3]?1.15:1)}},
 pow(q){return this.read(this.tag(q)).k},
 name(q,b='small'){return`${CH[q.c].name}<${b}>${SRS[q.s].t}${this.aw(q.id)?'覚醒':''}</${b}>`},
 plain(q){return CH[q.c].name+SRS[q.s].t+(this.aw(q.id)?'覚醒':'')},
 id(){let i;do i=Array.from(crypto.getRandomValues(new Uint8Array(6)),b=>B32[b&31]).join('');while(this.all()[i]);return i},
 min:()=>CLK.now()/6e4|0,
 give(c,s,id=this.id()){if(this.all()[id])return id;this.all()[id]=[c+s,this.min()];return id},
 had(c,s){return Object.values(this.all()).some(a=>a[0]==c+s)},
 // everybody who could be used before the gacha came is owned once. the number is always the same, so it is given only once
 fix(){let n=0;const a=this.all();for(const c of HERO)if(!NEWC.includes(c)&&!a['0'+c]&&(!LOCKS.includes(c)||GROW.n('u'+c)>0)){a['0'+c]=[c+'1',0];n=1}if(n)store.save()},
 // the one that goes out for this name: the chosen one, else the strongest
 best(c,s,w){const l=this.list(q=>q.c==c&&(!s||q.s==s)&&(!w||this.fig(q)==w)),u=(store.d.cu||{})[c];return l.find(q=>q.id==u)||l.sort((a,b)=>this.pow(b)-this.pow(a)||b.x-a.x||a.t-b.t)[0]||null},
 use(q){(store.d.cu=store.d.cu||{})[q.c]=q.id},
 // favourites: three at the most
 fav(){return(store.d.cf||[]).filter(id=>{const q=this.of(id);return q&&!q.g})},
 like(id){const f=this.fav();if(f.includes(id))store.d.cf=f.filter(i=>i!=id);else{if(f.length>2)return 0;store.d.cf=[...f,id]}this.put();return 1},
 // ---- stock experience and what comes of giving one away
 gone(w){let n=0;for(const a of Object.values(this.all()))if(a[2]==w)n++;return n},
 stock(){return Math.max(0,this.gone('x')*50-GROW.n('sx'))},
 put(){store.save();clearTimeout(this.sy);this.sy=setTimeout(()=>ACC.sync(1),1500)},
 // may this one leave? never the last of its name, never a favourite
 may(q){return q&&!q.g&&!this.fav().includes(q.id)&&this.list(o=>o.c==q.c).length>1},
 turn(ids,w){let n=0;for(const id of ids){const q=this.of(id);if(this.may(q)){this.all()[id][2]=w;n++}}if(n)this.put();return n},
 train(base,id){const b=this.of(base),q=this.of(id);if(!b||b.g||base==id||!this.may(q)||q.c!=b.c||this.tr(base)>=CTR)return 0;this.all()[id][2]=base;this.put();return 1},
 grow(id,v){const a=this.all()[id];if(!a||a[2]||!(v>0))return;const d=ONR.dev(),x=a[3]=a[3]||{};x[d]=(x[d]||0)+Math.round(v)},
 feed(id,v){v=Math.min(v|0,this.stock());if(v<=0)return 0;GROW.add('sx',v);if(id)this.grow(id,v);else GROW.add('xp',v);this.put();return v},
 // ---- the copies of one account
 good(o){const r={};if(o&&typeof o=='object')for(const id of Object.keys(o).slice(0,6000)){const a=o[id];if(!/^[0-9a-zA-Z]{2,6}$/.test(id)||!Array.isArray(a)||typeof a[0]!='string'||a[0].length!=2||!SRS[a[0][1]]||!HERO.includes(a[0][0])||!Number.isInteger(a[1])||a[1]<0||a[1]>1e8)continue;const e=[a[0],a[1]];if(typeof a[2]=='string'&&/^[0-9a-zA-Z]{1,6}$/.test(a[2])||a[3])e[2]=typeof a[2]=='string'&&/^[0-9a-zA-Z]{0,6}$/.test(a[2])?a[2]:'';if(a[3]&&typeof a[3]=='object'){const x={};for(const d of Object.keys(a[3]).slice(0,12))if(/^[0-9a-z]{6}$/.test(d)&&Number.isInteger(a[3][d])&&a[3][d]>0&&a[3][d]<1e8)x[d]=a[3][d];e[3]=x}r[id]=e}return r},
 merge(a,b){const r={...(a||{})};for(const id in b||{}){const q=r[id],w=b[id];if(!q){r[id]=w;continue}const x={...(q[3]||{})};for(const d in w[3]||{})x[d]=Math.max(x[d]||0,w[3][d]);const g=[q[2]||'',w[2]||''].sort().pop(),e=[q[0],Math.min(q[1],w[1])];if(g||Object.keys(x).length)e[2]=g;if(Object.keys(x).length)e[3]=x;r[id]=e}return r}};
RECK.push('cd','cu','cf','lk','gh');
ACC.good=(old=>function(o){const r=old.call(this,o);if(!o)return r;if(o.cd)r.cd=CD.good(o.cd);const I=s=>typeof s=='string'&&/^[0-9a-zA-Z]{2,6}$/.test(s);if(o.cu&&typeof o.cu=='object'){r.cu={};for(const c of HERO)if(I(o.cu[c]))r.cu[c]=o.cu[c]}if(Array.isArray(o.cf))r.cf=o.cf.filter(I).slice(0,3);if(I(o.lk))r.lk=o.lk;if(Array.isArray(o.gh))r.gh=GHI.good(o.gh);return r})(ACC.good);
ACC.merge=(old=>function(a,b){const r=old.call(this,a,b);if(a.cd||b.cd)r.cd=CD.merge(a.cd,b.cd);if(a.gh||b.gh)r.gh=GHI.merge(a.gh,b.gh);return r})(ACC.merge);
ACC.put=(old=>function(o){old.call(this,o);CD.fix()})(ACC.put);
GROW.eggs=(old=>function(){return old.call(this)+5*CD.gone('e')})(GROW.eggs);
// whoever is there in any form may be used
GROW.open=c=>c=='n'||CD.list(q=>CD.fig(q)==c||q.c==c&&q.s!='n').length>0;
// ---------- into the fight
{const CK=['1','a','n'],SPDK=k=>1+cl((k-1)*.25,0,.25);
 // the body stays the same for everybody; life, blows and pace are what grows
 CD.wear=(f,t)=>{const r=CD.read(t);if(!r||f.ch=='n'||f.c.sh)return;f.cd_=r;f.cs_=t;const A=r.s=='a'?NYB[f.ch]||f.ch:'';f.al_=ABL[A]?A:'';const w=SPDK(r.k)*(f.al_=='m'?1.15:1);if(w!=1)f.c=Object.assign(Object.create(f.c),{walk:f.c.walk*w,back:f.c.back*w,dash:f.c.dash*(1+(w-1)*.7)})};
 CD.full=f=>{const r=f.cd_;if(!r)return;f.max=Math.round(f.max*r.k);f.hp=f.lag=Math.round(f.hp*r.k)};
 F.prototype.reset=(old=>function(){old.call(this);CD.full(this)})(F.prototype.reset);
 newGame=(old=>o=>{old(o);if(!o.cs||DAY.on)return;G.f.forEach((f,i)=>{if(o.cs[i]){CD.wear(f,o.cs[i]);if(!f.ab)CD.full(f)}})})(newGame);
 AB.mul=(old=>(a,d,h,o)=>{let m=old(a,d,h,o);const r=a.cd_;if(r){m*=r.k;if(a.al_=='k'&&a.hp<=a.max/2)m*=1.2;if(a.al_=='e'&&/^s/.test(a.mv||''))m*=1.12;if(a.al_=='o'&&d.st=='atk')m*=1.25}if(d.al_=='a')m*=.9;return m})(AB.mul);
 AB.gain=(old=>f=>old(f)*(f.al_=='i'?1.25:1))(AB.gain)}
// who goes out, and with what: only my own side, and the friend's as they tell it. the shadow of the day is the same for everybody
CD.mine=c=>{if(DAY.on||c=='n')return'';const q=CD.pick(c);return CD.tag(q)};
CD.pick=c=>{const q=CD.of(store.d.lk);return q&&!q.g&&CD.fig(q)==c?q:CD.best(NYB[c]||c,NYB[c]?'n':'',c)||null};
title=(old=>()=>{CD.fix();old()})(title);

// the limited ones carry their colour with them in a fight too: thin tongues that climb from the ground behind the feet and a quiet ring under them.
// all of it stays behind the figure and below the shoulders, so no outline and no face is ever covered
const APL=f=>f.apl||(f.apl=(()=>{const c=el(f.ch)[2],m=[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)/255);return[m.map(v=>.45+v*.55),m,m.map(v=>v*.5)]})());
// the aura itself: tongues that climb round the figure, painted behind it in one go. dense at the edge, almost nothing where the body stands
const pAU=prog(VSH,HP+`varying vec2 v;varying vec4 k;uniform float T;uniform vec3 p0,p1;
float H(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.3);}
float N(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(H(i),H(i+vec2(1,0)),f.x),mix(H(i+vec2(0,1)),H(i+vec2(1,1)),f.x),f.y);}
float F(vec2 p){return N(p)*.55+N(p*2.1+7.)*.29+N(p*4.3+3.)*.16;}
void main(){float h=1.-v.y,s=(v.x-.5)*2.,m=abs(s);
 float w=F(vec2(s*1.7+4.,h*2.2-T*1.15))-.5;s+=w*.34*h;m=abs(s);
 float t=F(vec2(s*5.5+11.,h*1.55-T*2.3)),W=.60*sqrt(clamp(h*9.,0.,1.))*(1.-pow(h,2.6))+(t-.5)*(.16+.62*h);
 float d=m/max(W,.001),e=smoothstep(1.02,.62,d),a=e*mix(.30,1.,smoothstep(.15,.78,d));
 a*=.42+.95*smoothstep(.32,.72,t);a*=smoothstep(0.,.05,h)*smoothstep(1.,.80,h)*step(W,2.)*step(.0,W);
 float c=smoothstep(.55,1.05,a*(.55+t));vec3 q=mix(p1,p0,c)+c*.10;a=clamp(a,0.,1.)*k.a;gl_FragColor=vec4(q*a,a*.55);}`),
AUS=(f,D)=>{if(G.fin||f.alpha<.3||f.wth>0||Q.parts<.3)return;const p=APL(f),z=(f.sc||1)*(f.c.H||560)/560,flat=f.st=='down'||f.st=='launch',w=(flat?860:640)*z,h=(flat?520:860)*z,y=GY-f.y+30-h/2,U=pAU.U;flush();vquad(f.x-f.vx*1.2,y,w,h,0,.86*f.alpha);gl.useProgram(pAU.p);gl.uniform4fv(U.cam,camU());gl.uniform1f(U.T,G.tick/60+f.side*3.7);gl.uniform3f(U.p0,...p[0]);gl.uniform3f(U.p1,...p[1]);gl.bindBuffer(gl.ARRAY_BUFFER,vB);gl.bufferData(gl.ARRAY_BUFFER,vD,gl.STREAM_DRAW);for(let i=0;i<3;i++)gl.enableVertexAttribArray(i);gl.vertexAttribPointer(0,2,gl.FLOAT,false,32,0);gl.vertexAttribPointer(1,2,gl.FLOAT,false,32,8);gl.vertexAttribPointer(2,4,gl.FLOAT,false,32,16);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);curT=null};
const AUF=()=>{if(!G||!G.f||G.fin||Q.parts<.3||G.phase=='intro'&&G.t<40)return;const T=G.tick;for(const f of G.f){if(!f.al_||f.gone||f.out||f.alpha<.5||f.st=='down'||f.wth>0)continue;const p=APL(f),n=T+f.side*5,k=f.sc||1;
 if(n%6==0)P({x:f.x+rnd(-190,190)*k,y:GY-f.y-rnd(10,260),vx:rnd(-.3,.3),vy:-rnd(3,6),l:rnd(30,52),s0:rnd(14,28),s1:2,k:STAR,pal:p,a:.8,back:1})}};
stepV=(old=>sp=>{old(sp);if(sp>.5)AUF()})(stepV);
