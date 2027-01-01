// ---------- the hidden one above the hidden one. the word itself stands nowhere in here, only its print
const NGOLD={};
function SUPER(v){SUP=v?1:0;document.body.classList.toggle('sup10',!!v);CH.n.name=v?'スーパーなすびボーイ':'なすびボーイ';const b=$('#nslot');if(b){b.querySelector('b').textContent=CH.n.name;b.querySelector('img').src=pic('bn');b.style.setProperty('--sc',v?'#ffd23f':'#9a3cf0');b.style.setProperty('--sd',v?'#6b3d00':'#210542')}}
Object.assign(SUPER,{K:'7e80432c13f8ac494df9fece7099911e82571a00c6f212479ac0a111a5086d52',
 // his pictures in gold: light and shade stay, the colour is poured in anew
 async gold(){for(const k of['A_n','bn'])if(!NGOLD[k]&&DATA.im[k]){const i=new Image;i.src=DATA.im[k];await i.decode();const c=document.createElement('canvas');c.width=i.naturalWidth;c.height=i.naturalHeight;const x=c.getContext('2d');x.drawImage(i,0,0);const d=x.getImageData(0,0,c.width,c.height),a=d.data;for(let j=0;j<a.length;j+=4){const l=Math.min(1,(.3*a[j]+.45*a[j+1]+.35*a[j+2])/255*1.5),m=.86;a[j]=mix(a[j],255*Math.min(1,l*1.5+.05),m);a[j+1]=mix(a[j+1],255*Math.min(1,l*1.12),m);a[j+2]=mix(a[j+2],255*l*l*.55,m)}x.putImageData(d,0,0);NGOLD[k]=c.toDataURL('image/webp',.92)}},
 async ask(v,no){let ok=0;try{ok=SIG.hx(await SIG.sha(SIG.te.encode('orekaku-code:'+v)))==this.K}catch(e){}if(scr!='cod')return;if(!ok)return no();await this.gold().catch(()=>{});if(scr!='cod')return;this.go()},
 go(){if(unlocked&&SUP){SND.play('grav',.6);return nasuGo()}SUPER(1);unlocked=false;twoP=false;select('cpu');SL.sec=1;SL.cmd=3;cmdKey('KeyU')}});
// ten times the life
F.prototype.reset=(old=>function(){old.call(this);if(this.sx)this.hp=this.lag=this.max=Math.round(this.max*(G&&G.opt.eq?22:10))})(F.prototype.reset);
newGame=(old=>o=>{old(o);G.f.forEach((f,i)=>{if(f.ch!='n'||f.sx||!(o.sx?o.sx[i]:SUP&&unlocked&&o.ctl[i]=='p'&&o.mode!='net'&&!o.bn))return;f.sx=1;f.hp=f.lag=f.max=Math.round(f.max*(o.eq?22:10))})})(newGame);
// the button is made only when the wall of faces is opened for the first time
select=(old=>m=>{old(m);SUPER(SUP)})(select);
// for the one who runs the game. it stands on no list and in no count. only a slow print of it is kept here, so the source tells nothing
const OWNB={K:'698da3ca0cdacf715c943deb801f6225c9e8abe5cdbcfae877bc247a93e11d00',n:8000,z:0,
 async see(v){if(v.length!=12)return 0;try{const k=await crypto.subtle.importKey('raw',SIG.te.encode(v),'PBKDF2',false,['deriveBits']);return SIG.hx(new Uint8Array(await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:SIG.te.encode('orekaku-box-1'),iterations:600000},k,256)))==this.K}catch(e){return 0}},
 give(){GROW.add('eg',this.n);store.save();ACC.sync(1);SND.coin(.9,1.2);buzz(60)}};
SUPER.ask=(old=>async function(v,no){if(OWNB.z)return;OWNB.z=1;try{const y=await OWNB.see(v);if(scr!='cod')return;if(!y)return await old.call(this,v,no);OWNB.give();no();document.querySelector('#cod .msg').innerHTML=`${egg(OWNB.n)} をもらった`}finally{OWNB.z=0}})(SUPER.ask);
