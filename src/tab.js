// ---------- the game may be open twice on one phone, and every page keeps the whole record in its head: the older one, writing it down, wiped out what the newer one had spent and won.
// so before writing, and whenever another page has written, the counts of both are laid together. they only ever go up, so nothing is counted twice and nothing comes back
const TAB={K:'kakuge1',s:null,k:null,F:['ct','cd','bx','gh','dq','pl','on','fr','hs','hsk','hsi','hsc','max','guard','wins'],
 rd(k){try{return localStorage.getItem(k)}catch(e){return null}},
 who(){try{return(JSON.parse(this.rd('kakuge_acc')||'null')||{}).k||''}catch(e){return''}},
 // whose record it is, written into it. a page learns a moment late that another one has changed the account, and what it writes in that moment is not for the new one
 mk(k=(ACC.a||{}).k||''){let h=2166136261;for(const c of k)h=Math.imul(h^c.charCodeAt(0),16777619);return k?(h>>>0).toString(36):'-'},
 own(){this.s=this.rd(this.K);this.k=this.who()},
 take(o){const a=ACC.good(o),b=ACC.good(ACC.pick()),m=ACC.merge(a,b);for(const k of this.F)if(m[k]!==undefined)store.d[k]=m[k]},
 // another page has written. 1 = laid together, 0 = it belongs to somebody else by now, so this page has nothing more to say
 look(){const t=this.rd(this.K);if(t===this.s)return 1;if(this.who()!==this.k){this.away();return 0}let o;try{o=JSON.parse(t)}catch(e){}if(o&&typeof o=='object'){if(o.ow&&o.ow!=this.mk()){this.s=t;if(!this.fx_){this.fx_=setTimeout(()=>{this.fx_=0;store.save()},60)}return 1}this.take(o)}this.s=t;return 1},
 away(){if(this.gone)return;this.gone=1;const t=setInterval(()=>{if(scr=='game'||scr=='vs')return;clearInterval(t);location.reload()},400)}};
store.save=(old=>function(){if(TAB.s!==null&&!TAB.look())return;store.d.ow=TAB.mk();old.call(this);TAB.s=TAB.rd(TAB.K)})(store.save);
ACC.keep=(old=>function(){old.call(this);TAB.k=TAB.who()})(ACC.keep);
ACC.load=(old=>function(){const r=old.call(this);TAB.k=TAB.who();TAB.s='';if(TAB.rd(TAB.K)===null)TAB.s=null;else TAB.look();return r})(ACC.load);
addEventListener('storage',e=>{if(TAB.s===null||e.key!=TAB.K&&e.key!='kakuge_acc'&&e.key!==null)return;if(e.key=='kakuge_acc'&&TAB.who()===TAB.k)return;TAB.look();if(scr=='ttl')GIFT.mark()});
// a new edition is looked for once a minute as well while the first screen stands there
setInterval(()=>{if(scr=='ttl'&&!document.hidden)fresh()},6e4);
// ---------- the purse. everything is added up first and only then kept from falling under nothing: with the floor put in too early, presents stayed there however much was spent.
// who has spent too much because of that owes nothing: fg lifts the purse back to nothing. the highest fg of all phones counts, so two phones do not lift it twice
GROW.fg=()=>Object.values(store.d.ct||{}).reduce((a,o)=>Math.max(a,o.fg||0),0);
GROW.raw=(old=>function(){return old.call(this)+this.fg()})(GROW.eggs);
GROW.eggs=function(){return Math.max(0,this.raw())};
GROW.even=function(){const r=this.raw();if(r>=0||CLK.now()>=JST(2027,1,9))return;const w=this.fg()-r;this.add('fg',w-((this.ct()[ONR.dev()]||{}).fg||0));store.save()};
title=(old=>()=>{GROW.even();old()})(title);
