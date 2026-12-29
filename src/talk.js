// ---------- words between friends. everything is locked with a secret only the two can work out, so the relays (which anybody may read) carry nothing legible.
// what is said goes out twice: as a word nobody keeps, for somebody who is here now, and in a note with my last twenty, for whoever comes later
let CTAG='orekaku-ch-1';
const TALKX=20,talkOk=s=>typeof s=='string'?s.replace(/[^ぁ-んァ-ヴー一-龠々0-9A-Z！？☆★♪・〜＆＋＝。、　]/g,'').replace(/^　+|　+$/g,'').slice(0,40):'',
TALKQ=['今から対戦しよ！','ちょっと待って','おつかれ！','強すぎ！','もう1回！','またあとで'];
const TALK={M:null,me:'',K:new Map(),W:new Map(),op:null,
 // [when, 1 mine / 0 theirs, words], and how far I have read
 all(){const me=SOC.can()?SOC.me_():'';if(this.M&&this.me==me)return this.M;this.me=me;this.K.clear();const M=this.M={};if(me)try{const q=JSON.parse(localStorage.getItem('kakuge_ch')||'0');if(q&&q[0]==me)for(const k in q[1])if(PUBR.test(k))M[k]={m:this.good(q[1][k].m.map(a=>[a[0],a[2]])).map((a,i)=>[a[0],q[1][k].m[i][1]?1:0,a[1]]),r:+q[1][k].r||0}}catch(e){}return M},
 of(k){const M=this.all();return M[k]||(M[k]={m:[],r:0})},
 save(){try{localStorage.setItem('kakuge_ch',JSON.stringify([this.me,this.M]))}catch(e){}},
 good:l=>(Array.isArray(l)?l:[]).slice(-20).filter(a=>Array.isArray(a)&&Number.isInteger(a[0])&&a[0]>16e11&&a[0]<Date.now()+9e5&&talkOk(a[1])).map(a=>[a[0],talkOk(a[1])]),
 // one more or many: the same words are never there twice
 put(k,who,l){const o=this.of(k);let n=0;for(const[t,w]of l)if(!o.m.some(a=>a[0]==t&&a[1]==who)){o.m.push([t,who,w]);n++}if(n){o.m.sort((a,b)=>a[0]-b[0]);o.m=o.m.slice(-60);this.save()}return n},
 new_(k){if(!SOC.can())return 0;const M=this.all();return(k?[k]:SOC.list('f')).reduce((s,p)=>s+(M[p]?M[p].m.filter(a=>!a[1]&&a[0]>M[p].r).length:0),0)},
 async key(k){this.all();let q=this.K.get(k);if(!q){const b=await SIG.dh(ACC.a.k,k);q=await crypto.subtle.importKey('raw',b,'AES-GCM',false,['encrypt','decrypt']);this.K.set(k,q)}return q},
 async lock(k,l){const iv=crypto.getRandomValues(new Uint8Array(12)),c=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},await this.key(k),SIG.te.encode(JSON.stringify(l))));return btoa(String.fromCharCode(...iv,...c))},
 async unlock(k,s){try{const b=Uint8Array.from(atob(s),c=>c.charCodeAt(0));return this.good(JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:b.slice(0,12)},await this.key(k),b.slice(12)))))}catch(e){return[]}},
 async hear(k,e){if(typeof e!='string'||e.length>800)return;const l=await this.unlock(k,e);if(!l.length||SOC.st(k)!='f'||!this.put(k,0,l))return;if(this.op==k&&this.on())return this.dr();SOC.mark();SOC.fn&&SOC.fn();if(scr!='game'&&!document.hidden)toast(`<b>${SOC.name(k)}</b>　${esc_(l[l.length-1][1])}`,0,null,'talk')},
 // the notes: what my friends left for me, and with one of them open, what I said from another phone
 async pull(k){if(!SOC.can())return;const me=SOC.me_(),F=k?[k]:SOC.list('f').slice(0,100);if(!F.length)return SOC.mark();const l=await SOC.ask({'#d':k?[CTAG+':'+me,CTAG+':'+k]:[CTAG+':'+me],authors:k?[k,me]:F,limit:300},9000);if(!l||!SOC.can()||SOC.me_()!=me)return;let n=0;for(const r of l){const p=r.k==me?k:r.k;if(!p||!r.c||typeof r.c.e!='string'||r.d!=CTAG+':'+(r.k==me?k:me))continue;n+=this.put(p,r.k==me?1:0,await this.unlock(p,r.c.e))}if(n){SOC.mark();SOC.fn&&SOC.fn();if(k&&this.op==k&&this.on())this.dr()}},
 async send(k,w){w=talkOk(w);const n=Date.now();if(!w||n-(this.lt||0)<700)return;this.lt=n;this.put(k,1,[[n,w]]);SND.play('ok',.8,1.2);this.dr();SOC.up();SOC.say([k],{a:'m',e:await this.lock(k,[[n,w]])});clearTimeout(this.W.get(k));this.W.set(k,setTimeout(()=>this.leave(k),900))},
 async leave(k){this.W.delete(k);if(!SOC.can())return;const l=this.of(k).m.filter(a=>a[1]).slice(-20).map(a=>[a[0],a[2]]),ok=await SOC.leave(CTAG+':'+k,{e:await this.lock(k,l)}).catch(()=>0);if(!ok)toast('とどいてないかも。電波を見て、もう1回送って',0,'mnu')},
 on:()=>scr=='mnu'&&!!document.querySelector('#hub .tlk'),
 open(k,back){this.op=k;this.bk_=back;MYP.frame(SOC.name(k),'CHAT');SHOP.tap=e=>{const b=e.closest('[data-q]');if(b)this.send(k,TALKQ[b.dataset.q])};SOC.fn=()=>{if(this.on()&&this.op==k&&M&&M.items)paint()};
  menu('#mnu',[{t:'書く',s:`${TALKX}文字まで`,f:()=>TYPE({h:'チャット',e:SOC.name(k),v:'',max:TALKX,tip:'本名・学校・連絡先は書かんとこう',ok:v=>talkOk(v)?'':'1文字は入れて',back:()=>this.open(k,back),then:v=>{this.open(k,back);this.send(k,v)}})},{t:'対戦にさそう',s:()=>{const o=SOC.live(k);return o?o.g?'試合中':'オンライン':'いまはいない'},f:()=>SOC.live(k)?SOC.call(k,()=>this.open(k,back)):toast('いまはいない。チャットは、次に開いた時に届く',0,'mnu','talk')},{t:'もどる',f:back}],{back});this.dr();SOC.up();SOC.ping([k]);this.pull(k)},
 dr(){const k=this.op,o=this.of(k),d=t=>{const x=new Date(t),n=new Date;return(x.toDateString()==n.toDateString()?'':`${x.getMonth()+1}/${x.getDate()} `)+`${x.getHours()}:${String(x.getMinutes()).padStart(2,'0')}`};$('#hub').innerHTML=`<div class="myp oth tlk"><div class="scw"><ul class="tk_">${o.m.map(a=>`<li class="${a[1]?'me':''}"><q>${esc_(a[2])}</q><small>${d(a[0])}</small></li>`).join('')||'<p class="nt">まだ何も話してない。ふたりにしか読めないようにして送る</p>'}</ul></div><div class="tq">${TALKQ.map((t,i)=>`<button data-q="${i}">${t}</button>`).join('')}</div></div>`;LGL.go(1e6,1);if(o.m.length){o.r=Math.max(o.r,o.m[o.m.length-1][0]);this.save()}SOC.mark()}};
setInterval(()=>SOC.kept(),1000);
