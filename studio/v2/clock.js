/* Studio-Cronos - the clock you can turn. Plain WebGL2, no library.
   One number runs everything: `th`, the angle of the great ring. The finger moves it, and light, shadow, fog, water, rings, cloak and sound follow.
   Only the red hand never moves. The same world is also what the opening film is shot in (film/): `opt.view` then holds the camera and the light.
   World: x right, y away from the viewer, z up, still water at z = 0. */
'use strict';
const TAU = Math.PI * 2, TOOTH = TAU / 60, HUB = [0, 40, 7.5];
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, ease = (r, dt) => 1 - Math.exp(-r * dt);
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

/* ---------- matrices (column major) and vectors ---------- */
const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
const look = (e, t, roll = 0) => { const f = norm(sub(t, e)); let r = norm(cross(f, [Math.sin(roll), 0, Math.cos(roll)])); const u = cross(r, f); return new Float32Array([r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, -dot(r, e), -dot(u, e), dot(f, e), 1]); };
const persp = (t, asp, n, f, sx) => new Float32Array([1 / (t * asp), 0, 0, 0, 0, 1 / t, 0, 0, sx, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]);
const ortho = (s, n, f) => new Float32Array([1 / s, 0, 0, 0, 0, 1 / s, 0, 0, 0, 0, -2 / (f - n), 0, 0, 0, -(f + n) / (f - n), 1]);
const rotX = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]); };
const rotY = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]); };
const rotZ = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); };
const move = v => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, ...v, 1]);
const point = (m, p) => [0, 1, 2, 3].map(r => m[r] * p[0] + m[4 + r] * p[1] + m[8 + r] * p[2] + m[12 + r]);

/* ---------- shapes: every edge is cut, because an edge that catches the light is what makes a thing look made ---------- */
class Mesh {
  v = []; i = [];
  quad(p, n, uv) { const b = this.v.length / 8; p.forEach((q, k) => this.v.push(...q, ...(n[k].length ? n[k] : n), ...uv[k])); this.i.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  flat(p, out, uv) { let n = norm(cross(sub(p[1], p[0]), sub(p[3], p[0]))); if (!n[0] && !n[1] && !n[2]) return; if (dot(n, out) < 0) n = n.map(x => -x); this.quad(p, [n, n, n, n], uv || p.map(q => [q[0] * .25 + q[1] * .13, q[2] * .25 + q[1] * .21])); }
  box(size, at, rot = [0, 0, 0], b = .06) {
    const h = size.map(x => x / 2), m = mul(mul(rotZ(rot[2]), rotY(rot[1])), rotX(rot[0])), T = p => { const q = point(m, p); return [q[0] + at[0], q[1] + at[1], q[2] + at[2]]; }, D = p => point(m, p).slice(0, 3);
    const P = (ax, s, a, c, A, C) => { const p = [0, 0, 0]; p[ax] = s * h[ax]; p[a] = A * (h[a] - b); p[c] = C * (h[c] - b); return p; };
    for (let ax = 0; ax < 3; ax++) { const a = (ax + 1) % 3, c = (ax + 2) % 3; for (const s of [-1, 1]) {
      const n = [0, 0, 0]; n[ax] = s; this.flat([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([A, C]) => T(P(ax, s, a, c, A, C))), D(n));
      for (const t of [-1, 1]) { const q = [0, 0, 0]; q[ax] = s; q[a] = t; this.flat([T(P(ax, s, a, c, t, -1)), T(P(ax, s, a, c, t, 1)), T(P(a, t, c, ax, 1, s)), T(P(a, t, c, ax, -1, s))], D(q)); }
    } }
  }
  /* a gear standing upright, its axis along y, with a sunk channel in both faces */
  gear(ri, ro, thick, teeth, h, b = .06, seg = 200) {
    const L = [], w = ro - ri, y = thick / 2, g = Math.min(.12, w * .1), n = teeth || seg;
    for (let i = 0; i < n; i++) for (const [f, k] of teeth ? [[0, 0], [.2, 0], [.285, h - b], [.315, h], [.585, h], [.615, h - b], [.7, 0]] : [[0, 0]]) L.push([(i + f) / n * TAU, ro + k]);
    const half = R => [[R, y - b], [R - b, y], [ro - w * .24, y], [ro - w * .24 - g, y - g], [ri + w * .2 + g, y - g], [ri + w * .2, y], [ri + b, y], [ri, y - b]];
    for (let i = 0; i < L.length; i++) {
      const [a0, r0] = L[i], [a1, r1] = L[(i + 1) % L.length], a2 = a1 < a0 ? a1 + TAU : a1, A = half(r0), B = half(r1), am = (a0 + a2) / 2, c0 = [Math.cos(a0), Math.sin(a0)], c1 = [Math.cos(a2), Math.sin(a2)];
      const at = (c, p, s) => [c[0] * p[0], p[1] * s, c[1] * p[0]], U = (a, p) => [a * ro * .25, p[0] * .3 + p[1] * .3];
      for (const s of [1, -1]) for (let k = 0; k < 7; k++) {
        const e = A[k + 1], f = A[k], up = f[1] == e[1] ? [0, s, 0] : k == 0 ? [Math.cos(am), s, Math.sin(am)] : k == 6 ? [-Math.cos(am), s, -Math.sin(am)] : [Math.cos(am) * (k == 2 ? -1 : 1), s, Math.sin(am) * (k == 2 ? -1 : 1)];
        this.flat([at(c0, A[k], s), at(c1, B[k], s), at(c1, B[k + 1], s), at(c0, A[k + 1], s)], up, [U(a0, A[k]), U(a2, B[k]), U(a2, B[k + 1]), U(a0, A[k + 1])]);
      }
      this.flat([at(c0, A[0], 1), at(c1, B[0], 1), at(c1, B[0], -1), at(c0, A[0], -1)], [Math.cos(am), 0, Math.sin(am)], [[a0 * ro * .25, 0], [a2 * ro * .25, 0], [a2 * ro * .25, thick * .3], [a0 * ro * .25, thick * .3]]);
      const q0 = A[7], n0 = [-c0[0], 0, -c0[1]], n1 = [-c1[0], 0, -c1[1]];
      this.quad([at(c0, q0, 1), at(c1, q0, 1), at(c1, q0, -1), at(c0, q0, -1)], [n0, n1, n1, n0], [[a0 * ri * .25, 0], [a2 * ri * .25, 0], [a2 * ri * .25, thick * .3], [a0 * ri * .25, thick * .3]]);
    }
  }
  /* a body of stacked ovals: [height, width, depth, how deep the folds are, shift] */
  body(at, rows, seg = 40) {
    const P = (k, i) => { const [z, w, d, f, s = 0] = rows[k], a = i / seg * TAU, r = 1 + f * (Math.sin(a * 7 + 1.3) * .6 + Math.sin(a * 11) * .4); return [at[0] + Math.cos(a) * w * r, at[1] + Math.sin(a) * d * r + s, at[2] + z]; };
    const N = (k, i) => { const a = P(k, i + 1), b = P(k, i - 1), c = P(Math.min(k + 1, rows.length - 1), i), d = P(Math.max(k - 1, 0), i); return norm(cross(sub(a, b), sub(c, d))); };
    for (let k = 0; k + 1 < rows.length; k++) for (let i = 0; i < seg; i++) this.quad([P(k, i), P(k, i + 1), P(k + 1, i + 1), P(k + 1, i)], [N(k, i), N(k, i + 1), N(k + 1, i + 1), N(k + 1, i)], [[0, 0], [1, 0], [1, 1], [0, 1]]);
  }
  /* a blade with a ridge */
  blade(z0, z1, w0, w1) { for (const s of [1, -1]) for (const t of [1, -1]) this.flat([[s * w0, 0, z0], [0, t * w0 * .6, z0], [0, t * w1 * .6, z1], [s * w1, 0, z1]], [s, t, 0]); }
}

/* turn a ring part of the way from how it stands to facing us */
function facing(a, b, k) { if (k >= 1) return b; const c = i => norm([0, 1, 2].map(r => lerp(a[i * 4 + r], b[i * 4 + r], k))), y = c(1), x0 = c(0), d = dot(x0, y), x = norm(x0.map((q, i) => q - y[i] * d)), z = cross(x, y); return new Float32Array([...x, 0, ...y, 0, ...z, 0, 0, 0, 0, 1]); }

/* rings: how each stands, how it leans and turns as time goes, and how heavily it follows the great one */
const RINGS = [
  { r: 16, stiff: 0, m: a => mul(rotZ(.2), rotY(a)) },
  { r: 12.2, stiff: 46, m: a => mul(mul(rotZ(-.62 + a * .42), rotX(.16)), rotY(-a * .8)) },
  { r: 9.8, stiff: 30, m: a => mul(mul(rotZ(.2 - a * .16), rotX(1.02 + a * .5)), rotY(a * .9)) },
  { r: 7.4, stiff: 20, m: a => mul(mul(rotZ(.95 + a * .7), rotX(.25 - a * .34)), rotY(-a)) },
  { r: 4.85, stiff: 12, m: a => mul(mul(mul(rotY(-.62), rotZ(.4 - a * .55)), rotX(1.2 + a * .95)), rotY(a * 1.4)) },
];
function shapes() {
  const R = RINGS.map(() => new Mesh()), stone = new Mesh(), red = new Mesh(), hub = new Mesh(), man = new Mesh();
  R[0].gear(14.75, 17.4, 1.7, 60, 1.15, .08); R[0].gear(14.55, 14.95, 2.5, 0, 0, .08, 240);
  for (let i = 0; i < 60; i++) { const a = i / 60 * TAU; if (i % 5) R[0].box([.62, 1.72, .1], [Math.cos(a) * 16.3, 0, Math.sin(a) * 16.3], [0, -a, 0], .03); }
  // the twelve hours, raised in the sunk channel on the side that faces us
  ['III', 'II', 'I', 'XII', 'XI', 'X', 'IX', 'VIII', 'VII', 'VI', 'V', 'IV'].forEach((t, h) => {
    const a = h / 12 * TAU, W = { I: .2, V: .62, X: .66 }, all = [...t].reduce((p, c) => p + W[c] + .1, -.1); let x = -all / 2;
    const put = (px, tilt, w) => { const c = Math.cos(a), s = Math.sin(a), ex = [s, -c], r = 16.02; R[0].box([w, .3, 1.12], [c * r + ex[0] * px, -.80, s * r + ex[1] * px], [0, Math.PI / 2 - a + tilt, 0], .035); };
    for (const c of t) { const m = x + W[c] / 2; if (c == 'I') put(m, 0, .13); if (c == 'V') { put(m - .14, -.24, .14); put(m + .14, .24, .09); } if (c == 'X') { put(m, .42, .14); put(m, -.42, .09); } x += W[c] + .1; }
  });
  for (let i = 0; i < 12; i++) { const a = (i + .5) / 12 * TAU; for (const s of [1, -1]) R[0].box([.42, .3, .42], [Math.cos(a) * 17, s * .85, Math.sin(a) * 17], [0, -a + .78, 0], .1); }
  R[1].gear(11.6, 12.7, 1.1, 48, .62); R[2].gear(9.5, 10.05, 2.2, 72, .28, .05); R[3].gear(7, 7.75, .8, 36, .55, .05); R[4].gear(4.65, 5, 1.3, 40, .2, .04);
  red.blade(0, 14, .36, .05); red.blade(0, -4.9, .36, .2); red.blade(14, 14.02, .05, 0);
  hub.gear(.42, 1.15, 1.5, 0, 0, .1, 48); red.gear(.02, .36, 2.1, 0, 0, .06, 32);
  let s = 11; const rnd = (a, b) => (s = s * 16807 % 2147483647, a + (b - a) * (s / 2147483647));
  for (let i = 0; i < 9; i++) stone.box([2.5 - i * .02, 1.9, .5], [rnd(-.1, .1), 5.5 + i * 2.5, -.12], [rnd(-.02, .02), rnd(-.03, .03), rnd(-.06, .06)], .06);
  for (const [x, y, z, r] of [[-19, 50, 16, 1.5], [-25, 64, 25, 1.9], [24, 58, 21, 1.8], [31, 80, 34, 2.4], [-40, 92, 40, 3], [17, 34, 4.2, 1.1], [-13.5, 27, 2.6, .9], [52, 112, 50, 4], [-66, 130, 60, 5]]) {
    stone.box([r * 1.5, r * 1.5, z * 2], [x, y, 0], [rnd(-.05, .05), rnd(-.06, .06), rnd(0, 1)], .12); stone.box([r * 2, r * 2, r * .5], [x, y, z], [rnd(-.05, .05), rnd(-.06, .06), rnd(0, 1)], .1);
  }
  man.body([.1, 20.4, .13], [[0, .40, .30, .17], [.12, .385, .29, .16], [.5, .30, .235, .11], [.9, .235, .185, .06], [1.14, .245, .165, .03], [1.27, .235, .15, .015], [1.36, .15, .12, .01], [1.4, .105, .11, 0], [1.44, .125, .14, 0], [1.52, .145, .165, 0], [1.6, .14, .16, 0], [1.67, .105, .125, 0], [1.71, .05, .06, 0], [1.72, .001, .001, 0]]);
  return { R, stone, red, hub, man };
}

/* ---------- a day: what the light is like at each point of one full turn ---------- */
const DAY = [ // at, light, dark, sun left-right, sun height, stars, lamp of the hand
  [0, [1.06, .69, .375], [.013, .015, .016], 0, 4.4, 0, 1],
  [.13, [1.12, .60, .27], [.015, .013, .016], 9, 5, 0, 1],
  [.24, [1.20, .33, .09], [.020, .009, .014], 17, .8, 0, 1.15],
  [.34, [.34, .10, .10], [.009, .007, .013], 22, -4, .3, 1.5],
  [.42, [.075, .10, .155], [.003, .0045, .008], -14, 5, .9, 1.9],
  [.52, [.15, .205, .30], [.003, .005, .0095], 0, 6.5, 1, 1.9],
  [.64, [.10, .135, .215], [.0035, .005, .010], 13, 6, .9, 1.8],
  [.73, [.27, .16, .20], [.008, .009, .016], -20, -3, .3, 1.4],
  [.82, [.80, .46, .36], [.014, .013, .019], -15, 2, 0, 1.1],
  [.92, [.98, .68, .45], [.013, .015, .018], -6, 4.2, 0, 1],
];
function dayAt(p) {
  p = ((p % 1) + 1) % 1; let i = DAY.length - 1; while (DAY[i][0] > p) i--;
  const a = DAY[i], b = DAY[(i + 1) % DAY.length], t = (p - a[0]) / ((b[0] || 1) - a[0]), k = t * t * (3 - 2 * t), mix = j => Array.isArray(a[j]) ? a[j].map((v, n) => lerp(v, b[j][n], k)) : lerp(a[j], b[j], k);
  // where sun and moon change places the light has sunk below the water: it jumps there, unseen
  const swap = (i == 3 || i == 6), q = swap ? (t < .5 ? a : b) : null;
  const d = { lit: mix(1), dark: mix(2), x: swap ? q[3] : mix(3), z: swap ? q[4] : mix(4), stars: mix(5), hand: mix(6), sun: 1 };
  d.sun = swap ? Math.abs(t - .5) * 2 : 1; return d;
}

/* ---------- shaders ---------- */
const HEAD = `#version 300 es
precision highp float;precision highp sampler2DShadow;
uniform vec3 uLit,uDark,uGlow,uSun,uEye;uniform float uTau,uSunK,uStars,uHand,uPulse,uEx,uFar,uTight;uniform sampler2D uNoise;
vec3 tone(vec3 c){c*=1.02*uEx;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);return pow(clamp(c,0.,1.),vec3(.4545));}
vec3 air(vec3 d){float c=max(dot(d,uGlow),0.);return mix(uDark,uLit,pow(c,uTight));}
float haze(float d){return pow(clamp((d-26.-uFar)/226.,0.,1.),1.12);}
`;
const SKY = `
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec3 sky(vec3 d){vec3 c=air(d);float s=max(dot(d,uSun),0.);c+=uLit*uSunK*(pow(s,1500.)*1.1+pow(s,120.)*.42);
 if(uStars>0.&&d.z>.02){vec2 q=d.xz/max(d.y,.1)*95.;vec2 g=floor(q);float h=hash(g);vec2 o=fract(q)-.5-(vec2(hash(g+7.),hash(g+3.))-.5)*.6;c+=uStars*step(.955,h)*smoothstep(.11,.0,length(o))*vec3(.75,.85,1.)*(h-.94)*16.*smoothstep(.02,.3,d.z);}
 return c;}
`;
const SOLID_V = `#version 300 es
precision highp float;layout(location=0)in vec3 p;layout(location=1)in vec3 n;layout(location=2)in vec2 u;
uniform mat4 uM,uVP,uLVP;uniform float uCloth,uWind,uTau;out vec3 vP,vN;out vec2 vU;out vec4 vL;
#ifdef FILM
out vec3 vO,vM;
#endif

void main(){vec4 w=uM*vec4(p,1.);if(uCloth>0.){float k=1.-smoothstep(.1,1.35,w.z);k*=k;w.x+=k*(uWind*.55+sin(uTau*2.1+w.z*4.+w.y*3.)*(.02+abs(uWind)*.09));w.y-=k*abs(uWind)*.12;w.z+=k*abs(uWind)*.10;}
 
#ifdef FILM
 vO=p;vM=n;
#endif
 vP=w.xyz;vN=mat3(uM)*n;vU=u;vL=uLVP*w;gl_Position=uVP*w;}`;
const SOLID_F = HEAD + `
in vec3 vP,vN;in vec2 vU;in vec4 vL;out vec4 o;
#ifdef FILM
in vec3 vO,vM;
#endif
uniform sampler2DShadow uShadow;uniform int uMat;uniform float uSpin;
float ggx(float nh,float a){float a2=a*a,d=nh*nh*(a2-1.)+1.;return a2/(3.1416*d*d);}
void main(){if(vP.z<-.02)discard;vec3 V=normalize(uEye-vP),N=normalize(vN);if(dot(N,V)<0.)N=-N;float dist=length(uEye-vP);
 vec3 g=air(-V);float f=haze(dist);
 if(uMat==2){float e=.62+.38*abs(N.x)+.25*pow(max(dot(N,V),0.),3.);vec3 c=vec3(1.05,.034,.012)*e*uHand*(1.+uPulse*1.6);o=vec4(tone(mix(c,g,f*.55)),f*.5);return;}
 vec2 vT=vU;
#ifdef FILM
 vec3 an=abs(vM);vT=(an.y>max(an.x,an.z)?vO.xz:an.x>an.z?vO.yz:vO.xy)*.25+vec2(.37,.11)*floor(an.x*3.);
#endif
 float n1=texture(uNoise,vT*vec2(.17,.55)).r,n2=texture(uNoise,vT*vec2(.9,3.1)).g;
 vec3 T=normalize(cross(N,vec3(.31,.2,.93))),B=cross(N,T);float amp=uMat==1?.34:uMat==3?.1:.13;
 vec2 e=(texture(uNoise,vT*vec2(.6,1.7)).gb-.5)*amp;N=normalize(N+T*e.x+B*e.y);
 
#ifdef FILM
 n1=texture(uNoise,vT*vec2(.43,.61)).r;n2=texture(uNoise,vT*vec2(2.1,2.9)).g;vec2 fu=vT*vec2(6.1,8.3);float f1=texture(uNoise,fu).r,f2=texture(uNoise,vT*vec2(17.,23.)).g;vec2 fe=(texture(uNoise,fu*1.7).gb-.5)*.10+(texture(uNoise,vT*23.).gb-.5)*.07;N=normalize(N+T*fe.x+B*fe.y);n1=clamp(n1+(f1-.5)*.22,0.,1.);n2=mix(n2,f2,.5);
#endif
 float rough=uMat==1?.86:uMat==3?.9:clamp(.30+n1*.34+n2*.10,.2,.8);
 vec3 al=uMat==1?vec3(.075,.070,.064)*(.65+n1*.7):uMat==3?vec3(.018):vec3(.03,.026,.021),F0=uMat==0?mix(vec3(.27,.23,.185),vec3(.15,.10,.066),smoothstep(.52,.75,n1)):vec3(.04);
#ifdef FILM
 if(uMat==0){F0=mix(vec3(.33,.30,.26),vec3(.13,.085,.055),smoothstep(.60,.80,n1));al*=.45;rough=clamp(.26+n1*.30+(n2-.5)*.24,.17,.72);}
#endif

 float nv=max(dot(N,V),.02);vec3 F=F0+(1.-F0)*pow(1.-nv,5.)*(1.-rough*.7);
 float sh=1.;vec3 L=vL.xyz/vL.w*.5+.5;if(all(greaterThan(L,vec3(0.)))&&all(lessThan(L,vec3(1.)))){sh=0.;for(int i=0;i<4;i++){vec2 q=vec2(i&1,i>>1)*2.-1.;sh+=texture(uShadow,vec3(L.xy+q*.00075,L.z-.0016));}sh*=.25;}
 // the light behind, a cool one over the left shoulder, and the sky itself in the metal
 vec3 Ls=normalize(uSun+vec3(0.,-.12,.42)),H=normalize(Ls+V);float nl=max(dot(N,Ls),0.);vec3 sun=uLit*uSunK*4.6;
 vec3 c=sun*nl*sh*(al+F*ggx(max(dot(N,H),0.),max(rough*rough,.03))*.55);
 vec3 L2=normalize(vec3(-.62,-.60,.50)),H2=normalize(L2+V);float n2l=max(dot(N,L2),0.);vec3 cool=mix(vec3(.62,.66,.70),vec3(.34,.42,.58),uStars)*(.20+1.1*dot(uLit,vec3(.33)));
 c+=cool*n2l*(al*.9+F*ggx(max(dot(N,H2),0.),max(rough*rough,.05))*.34);
 vec3 R=reflect(-V,N);R.z=abs(R.z);vec3 en=mix(air(R),mix(uDark,uLit,.10+.16*max(R.z,0.)),rough*.75);c+=en*F*.95*smoothstep(-.05,.34,nv)+mix(uDark,uLit,.07)*al*2.;
 // the still hand lights what comes near it
 vec2 hd=vec2(vP.x,vP.y-40.);float hz=clamp(vP.z,2.6,21.5)-vP.z,h2=dot(hd,hd)+hz*hz;vec3 hl=normalize(vec3(-hd,hz));c+=vec3(1.,.07,.02)*uHand*(.25+uPulse*2.)*(.35+.65*max(dot(N,hl),0.))*(al*4.+F*2.2)/(1.+h2*.22);
 // the mark that passes the top of the dial takes the light for a moment
 if(uSpin>0.){vec2 q=vP.xz-vec2(0.,7.5);float r=length(q),a=atan(q.x,q.y);c+=uLit*uSpin*exp(-a*a*90.)*smoothstep(14.7,15.4,r)*.13*(.4+.6*nv);}
 c*=mix(.55,1.,smoothstep(0.,1.6,vP.z));
 o=vec4(tone(mix(c,g,f)),f*f*.9);}`;
const FULL_V = `#version 300 es
precision highp float;out vec2 v;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);v=p*.5+.5;gl_Position=vec4(p,1.,1.);}`;
const BACK_F = HEAD + SKY + `
in vec2 v;out vec4 o;uniform mat4 uInv;uniform sampler2D uRefl;uniform vec4 uFeet[8];uniform vec4 uDrop[4];uniform int uFlat;
void main(){vec4 a=uInv*vec4(v*2.-1.,1.,1.);vec3 d=normalize(a.xyz/a.w-uEye);
 if(uFlat==1){d.z=abs(d.z);o=vec4(tone(sky(d)),1.);return;}
 if(d.z>-.0004){o=vec4(tone(sky(d)),1.);return;}
 float t=-uEye.z/d.z;vec3 p=uEye+d*t;float near=1./(1.+t*.035);vec2 sl=vec2(0.);
 if(t<240.){vec2 q=p.xy*vec2(1.,.55);sl=(texture(uNoise,q*.021+vec2(uTau*.0042,uTau*.0062)).gb-.5)*.62+(texture(uNoise,q*.073-vec2(uTau*.009,-uTau*.006)).gb-.5)*.20;sl*=.15;
  for(int i=0;i<8;i++){vec4 s=uFeet[i];if(s.w<.002)continue;vec2 r=p.xy-s.xy;float l=length(r)+.001;sl+=r/l*sin(l*2.4-uTau*4.2)*s.w*exp(-l*.17)*.12;}
  for(int i=0;i<4;i++){vec4 s=uDrop[i];if(s.w<.002)continue;vec2 r=p.xy-s.xy;float l=length(r)+.001,k=l-s.z;sl+=r/l*cos(k*2.6)*exp(-k*k*.16)*s.w*.22;}}
 sl*=near;vec2 u=v+vec2(sl.x*.55,sl.y*.95);float bl=(.004+.030*near)*(1.-exp(-t*.02));vec3 c=vec3(0.);
 for(int i=0;i<7;i++){float k=(float(i)-3.)/3.;c+=texture(uRefl,vec2(u.x+k*k*k*bl*.12,clamp(u.y+k*bl,.002,.998))).rgb;}c/=7.;c=pow(c,vec3(2.2));
 float fr=.10+.90*pow(1.-max(-d.z,0.),4.2);vec3 N=normalize(vec3(-sl*1.6,1.)),R=reflect(d,N);float s=max(dot(R,normalize(uSun+vec3(0.,0.,.02))),0.);
 c=c*fr*.86+uDark*.35+uLit*uSunK*(pow(s,420.)*1.3+pow(s,40.)*.07)*fr;
 float f=haze(t);o=vec4(tone(mix(c,air(normalize(vec3(d.xy,0.001))),f)),.10+.8*f);}`;
const DEPTH_V = `#version 300 es
precision highp float;layout(location=0)in vec3 p;uniform mat4 uM,uVP;void main(){gl_Position=uVP*uM*vec4(p,1.);}`;
const DEPTH_F = `#version 300 es
precision mediump float;void main(){}`;
/* dust hanging in the light: it goes on, stands still or goes back with time */
const DUST_V = HEAD.replace('sampler2DShadow;', 'sampler2DShadow;layout(location=0)in vec4 s;') + `
uniform mat4 uVP;uniform float uPx,uSwirl;out float vA;
void main(){vec3 p=vec3((s.x-.5)*36.,8.+s.y*40.,s.z*22.);p.x+=sin(uTau*.21*(.4+s.w)+s.y*40.)*1.6+uTau*.12*(s.w-.3);p.z+=sin(uTau*.17+s.x*50.)*.9+uTau*.06*(.2+s.w);p.x=mod(p.x+18.,36.)-18.;p.z=mod(p.z,22.);
 vec2 q=p.xz-vec2(0.,7.5);float a=uSwirl*(.5+s.w)*exp(-dot(q,q)*.006);p.xz=vec2(0.,7.5)+mat2(cos(a),-sin(a),sin(a),cos(a))*q;
 vec4 c=uVP*vec4(p,1.);gl_Position=c;float d=length(p-uEye);gl_PointSize=clamp(uPx*(.018+.05*s.w*s.w)/d*10.,1.,uPx*.012);vec3 v=normalize(p-uEye);vA=pow(max(dot(v,uGlow),0.),22.)*smoothstep(5.,13.,d)*(.25+.75*s.w)*smoothstep(0.,1.2,p.z);}`;
const DUST_F = HEAD + `in float vA;out vec4 o;void main(){float r=length(gl_PointCoord-.5)*2.;o=vec4(tone(uLit)*vA*.55*smoothstep(1.,.1,r),0.);}`;
/* fog that a finger can push: a small field of speed (xy) and of how far the fog has been carried (zw) */
const FIELD_F = `#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform sampler2D uT;uniform vec4 uTouch,uHub;uniform vec2 uPush;uniform float uDt,uTurn;
void main(){vec4 a=texture(uT,v);vec2 b=v-a.xy*uDt;a=texture(uT,b);a.zw+=a.xy*uDt;
 vec2 asp=vec2(uHub.z,1.),d=(v-uTouch.xy)*asp;float g=exp(-dot(d,d)*uTouch.z);a.xy=mix(a.xy,uPush,g*uTouch.w);
 vec2 h=(v-uHub.xy)*asp;float r=length(h)/uHub.w;a.xy+=vec2(h.y,-h.x)/asp*uTurn*uDt*3.2*exp(-(r-.75)*(r-.75)*4.);
 a.xy*=exp(-uDt*1.5);a.zw*=exp(-uDt*.55);o=clamp(a,-4.,4.);}`;
/* shafts: what is bright behind the rings is drawn out away from the sun, in three short passes */
const MASK_F = `#version 300 es
precision mediump float;in vec2 v;out vec4 o;uniform sampler2D uT;uniform vec2 uAsp;uniform vec2 uS;
void main(){vec4 c=texture(uT,v);vec2 d=(v-uS)*uAsp;float g=exp(-dot(d,d)*17.);float r=max(c.r-max(c.g,c.b)*1.25-.18,0.);o=vec4(c.a*c.a*g,r,0.,1.);}`;
const RAY_F = `#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform sampler2D uT;uniform vec2 uS;uniform float uStep;
void main(){vec2 d=(uS-v)*uStep;float s=0.,w=0.,k=1.;for(int i=0;i<8;i++){s+=texture(uT,v+d*float(i)).r*k;w+=k;k*=.93;}o=vec4(s/w,texture(uT,v).g,0.,1.);}`;
const BLUR_F = `#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform sampler2D uT;uniform vec2 uD;
void main(){float s=texture(uT,v).g*.2;for(int i=1;i<6;i++){float k=.16*exp(-float(i*i)*.09);s+=(texture(uT,v+uD*float(i)).g+texture(uT,v-uD*float(i)).g)*k;}o=vec4(texture(uT,v).r,s,0.,1.);}`;
const LAST_F = HEAD + `
in vec2 v;out vec4 o;uniform sampler2D uT,uRay,uField;uniform vec2 uAsp,uS;uniform vec4 uHub;uniform float uHor,uSeed,uMist;
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){vec4 f=texture(uField,v);vec2 q=(v-vec2(.5,uHor))*uAsp;vec4 s=texture(uT,v);vec2 r=texture(uRay,v).rg;vec3 c=s.rgb,warm=tone(uLit*.8);
 vec2 w=(v-f.zw)*uAsp;float n=texture(uNoise,w*vec2(.34,.62)+vec2(uTau*.0050,-uTau*.0012)).r*.6+texture(uNoise,w*vec2(.83,1.6)+vec2(uTau*.011,uTau*.002)+f.zw*.1).r*.4;
 float y=v.y-uHor,band=exp(-y*y*(y>0.?26.:120.)),g=exp(-dot((v-uS)*uAsp,(v-uS)*uAsp)*3.6),st=length(f.xy);
 float m=smoothstep(.40,.74,n+min(st*.05,.1))*(band*.62+.16)*(.30+.70*s.a)*uMist;vec3 fogc=mix(tone(uDark*2.2),warm,clamp(g*.9+r.r*.5,0.,1.));
 c=mix(c,fogc,m*.62);float ray=r.r*(.62+.6*n)*uSunK;
 // where a ring stands in the way of the light the air behind it stays dark: that is what makes the shafts
 c*=mix(1.,.70+.52*smoothstep(.0,.62,ray),uSunK*.9);c=1.-(1.-c)*(1.-warm*clamp(ray*.40,0.,1.)*(1.-.6*s.a));
 c+=vec3(1.,.16,.06)*r.g*(.55+uPulse*1.3)*(.6+.4*uHand);
 float vg=dot((v-.5)*vec2(.9,1.),(v-.5)*vec2(.9,1.));c*=1.-vg*.42;c+=(hash(gl_FragCoord.xy+uSeed)-.5)*.016;o=vec4(c,1.);}`;

/* ---------- the clock itself ---------- */
function Clock(canvas, opt = {}) {
  const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!opt.keep });
  if (!gl) return null;
  const half = gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'); gl.getExtension('OES_texture_float_linear');
  const timer = gl.getExtension('EXT_disjoint_timer_query_webgl2');
  const prog = (vs, fs) => {
    if (opt.view) [vs, fs] = [vs, fs].map(s => s.replace('#version 300 es', '#version 300 es\n#define FILM'));
    const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); p[t] = h; }
    gl.linkProgram(p); return p;
  };
  const P = { solid: prog(SOLID_V, SOLID_F), depth: prog(DEPTH_V, DEPTH_F), back: prog(FULL_V, BACK_F), dust: prog(DUST_V, DUST_F), field: prog(FULL_V, FIELD_F), mask: prog(FULL_V, MASK_F), ray: prog(FULL_V, RAY_F), blur: prog(FULL_V, BLUR_F), last: prog(FULL_V, LAST_F) };
  for (const k in P) {
    const p = P[k]; if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { const e = [gl.getProgramInfoLog(p), gl.getShaderInfoLog(p[gl.VERTEX_SHADER]), gl.getShaderInfoLog(p[gl.FRAGMENT_SHADER])].join('\n'); if (!gl.isContextLost()) console.error('clock ' + k + ': ' + e); return null; }
    p.u = {}; for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i--;) { const a = gl.getActiveUniform(p, i), n = a.name.replace('[0]', ''); p.u[n] = [gl.getUniformLocation(p, a.name), a.type]; }
  }
  const set = (p, o) => { for (const k in o) { const u = p.u[k]; if (!u) continue; const [l, t] = u, x = o[k]; t == gl.FLOAT_MAT4 ? gl.uniformMatrix4fv(l, false, x) : t == gl.FLOAT ? gl.uniform1f(l, x) : t == gl.FLOAT_VEC2 ? gl.uniform2fv(l, x) : t == gl.FLOAT_VEC3 ? gl.uniform3fv(l, x) : t == gl.FLOAT_VEC4 ? gl.uniform4fv(l, x) : gl.uniform1i(l, x); } };
  const tex = (n, t, target = gl.TEXTURE_2D) => { gl.activeTexture(gl.TEXTURE0 + n); gl.bindTexture(target, t); return n; };

  /* meshes on the card */
  const up = m => { const a = gl.createVertexArray(); gl.bindVertexArray(a); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(m.v), gl.STATIC_DRAW); [[3, 0], [3, 12], [2, 24]].forEach(([n, o], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 32, o); }); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(m.i), gl.STATIC_DRAW); return { a, n: m.i.length }; };
  const S = shapes(), I = move([0, 0, 0]), atHub = move(HUB);
  const parts = [...S.R.map((m, i) => ({ g: up(m), mat: 0, ring: i, m: I })), { g: up(S.hub), mat: 0, m: atHub }, { g: up(S.red), mat: 2, m: atHub }, { g: up(S.man), mat: 3, m: I }, { g: up(S.stone), mat: 1, m: I }];
  const none = gl.createVertexArray(), DUST = 170, dust = gl.createVertexArray(); gl.bindVertexArray(dust); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, Float32Array.from({ length: DUST * 4 }, (_, i) => (Math.sin(i * 127.1 + 3.7) * 43758.5453 % 1 + 1) % 1), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0);

  /* one tiling cloud picture: r = cloud, gb = its slope */
  const noise = (() => {
    const n = opt.view ? 1024 : 256, h = new Float32Array(n * n), rnd = (x, y, s) => { let q = Math.imul(x * 374761393 + y * 668265263 + s * 69069 | 0, 1274126177); q ^= q >>> 13; q = Math.imul(q, 1103515245); return ((q ^ q >>> 16) >>> 0) / 4294967295; };
    for (let o = 0, f = 4, a = .5; o < (opt.view ? 8 : 6); o++, f *= 2, a *= .52) for (let y = 0; y < n; y++) { const fy = y / n * f, y0 = fy | 0, ty = fy - y0, v = ty * ty * (3 - 2 * ty), y1 = (y0 + 1) % f; for (let x = 0; x < n; x++) { const fx = x / n * f, x0 = fx | 0, tx = fx - x0, u = tx * tx * (3 - 2 * tx), x1 = (x0 + 1) % f; h[y * n + x] += a * lerp(lerp(rnd(x0, y0, o), rnd(x1, y0, o), u), lerp(rnd(x0, y1, o), rnd(x1, y1, o), u), v); } }
    const d = new Uint8Array(n * n * 4), H = (x, y) => h[((y + n) % n) * n + (x + n) % n];
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = (y * n + x) * 4; d[i] = clamp((H(x, y) - .2) / .62, 0, 1) * 255; d[i + 1] = clamp(.5 + (H(x + 1, y) - H(x - 1, y)) * (n / 51), 0, 1) * 255; d[i + 2] = clamp(.5 + (H(x, y + 1) - H(x, y - 1)) * (n / 51), 0, 1) * 255; d[i + 3] = 255; }
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, n, n, 0, gl.RGBA, gl.UNSIGNED_BYTE, d); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); return t;
  })();

  /* where pictures are drawn to */
  const target = (w, h, fmt = gl.RGBA8, depth) => {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, fmt, w, h); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); let d; if (depth) { d = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, d); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, d); }
    return { t, f, d, w, h };
  };
  const drop = o => { if (!o) return; gl.deleteFramebuffer(o.f); o.t && gl.deleteTexture(o.t); for (const r of [o.d, o.c]) r && gl.deleteRenderbuffer(r); };
  const SH = opt.view ? 2048 : 1024, sh = (() => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SH, SH); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D, k, v); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, t, 0); gl.drawBuffers([gl.NONE]); return { t, f }; })();
  let W = 0, H = 0, B = {}, scale = opt.scale || Math.min(devicePixelRatio || 1, 2.25), cssW = 1, cssH = 1;
  const F = half ? [0, 1].map(() => target(72, 128, gl.RGBA16F)) : null, blank = target(1, 1);
  if (F) for (const f of F) { gl.bindFramebuffer(gl.FRAMEBUFFER, f.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
  function size() {
    cssW = canvas.clientWidth || 1; cssH = canvas.clientHeight || 1; const k = Math.min(scale, Math.sqrt((opt.view ? 1e8 : 3.2e6) / (cssW * cssH))), w = Math.max(2, Math.round(cssW * k)), h = Math.max(2, Math.round(cssH * k)); if (w == W && h == H) return;
    W = canvas.width = w; H = canvas.height = h; for (const k in B) drop(B[k]);
    const ms = { f: gl.createFramebuffer(), c: gl.createRenderbuffer(), d: gl.createRenderbuffer() }, n = opt.view ? 0 : Math.min(4, gl.getParameter(gl.MAX_SAMPLES)); gl.bindFramebuffer(gl.FRAMEBUFFER, ms.f);
    gl.bindRenderbuffer(gl.RENDERBUFFER, ms.c); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.RGBA8, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, ms.c);
    gl.bindRenderbuffer(gl.RENDERBUFFER, ms.d); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, ms.d);
    const q = Math.max(2, Math.ceil(w / 4)), e = Math.max(2, Math.ceil(h / 4)); B = { ms, main: target(w, h), refl: target(Math.ceil(w * (opt.view ? .7 : .45)), Math.ceil(h * (opt.view ? .7 : .45)), gl.RGBA8, true), a: target(q, e), b: target(q, e) };
  }

  /* ---------- state ---------- */
  const st = { th: 0, om: 0, tau: 0, day: 0, held: false, hold: 0, follow: RINGS.map(() => 0), fv: RINGS.map(() => 0), cam: [0, 0], push: 0, roll: 0, swirl: 0, pulse: 0, rest: 0, drops: [], back: null, wind: 0, calm: !!opt.calm, seen: false };
  let finger = null, tooth = 0, sec = -1, tick = null, hubPx = [0, 0], ringPx = 100, VP, eye, horizon = .5, live = false, raf = 0, last = 0, frames = [], gpu = 0, query = null;
  const wave = () => { st.drops.unshift({ x: 0, y: 31, r: 0, a: 1 }); st.drops.length = Math.min(4, st.drops.length); };
  const angle = (x, y) => Math.atan2(x - hubPx[0], hubPx[1] - y); // clockwise from the top, like a dial

  function step(dt) {
    const was = st.th;
    if (st.back) { // the hand was touched: time runs home
      const b = st.back; b.t += dt / b.d; const k = b.t >= 1 ? 1 : 1 - Math.pow(1 - b.t, 3) * (1 + 2.2 * b.t * (1 - b.t)); st.th = lerp(b.th, 0, k); st.day = lerp(b.day, 0, k); st.om = (st.th - was) / dt; if (b.t >= 1) { st.back = null; st.om = 0; st.th = 0; st.day = 0; st.follow.fill(0, 0, 1); }
    } else if (finger) {
      st.th += (finger.goal - st.th) * ease(finger.moved ? 34 : 18, dt); st.om = lerp(st.om, (st.th - was) / dt, ease(26, dt)); st.rest = 0; st.day += (st.th - was) / TAU;
    } else {
      st.om *= Math.exp(-dt * (.62 + .5 / (1 + Math.abs(st.om)))); const slow = 1 - smooth(.10, .75, Math.abs(st.om)), snap = Math.round(st.th / TOOTH) * TOOTH;
      if (tick != null && !st.calm) { st.om += ((tick - st.th) * 420 - st.om * 30) * dt; if (Math.abs(st.om) < .002 && Math.abs(tick - st.th) < .0005) { st.th = tick; st.om = 0; } }
      else { st.om += (snap - st.th) * 150 * slow * dt; st.om *= Math.exp(-dt * 9 * slow); st.day += st.om * dt / TAU; }
      st.th += st.om * dt; st.rest = Math.abs(st.om) < .02 || tick != null ? st.rest + dt : 0;
      // left alone it is a real clock: sixty teeth, one for every second
      const now = Math.floor(Date.now() / 1000); if (now != sec) { if (st.rest > 2.6 && sec >= 0) { tick = Math.round(st.th / TOOTH) * TOOTH + TOOTH; } sec = now; }
    }
    const n = Math.round(st.th / TOOTH); if (n != tooth) { tooth = n; opt.onTooth?.(Math.abs(st.om), !!finger, tick != null && !finger); }
    st.hold = lerp(st.hold, finger && !finger.drift ? 1 : 0, ease(finger ? 10 : 2.4, dt));
    const idle = tick != null && !finger ? 0 : 1, turn = (st.th - was) * idle;
    st.tau += dt * (1 - st.hold) * (st.calm ? 0 : 1) + turn * 3.4; // everything that drifts runs on this clock, backwards too
    for (let i = 1; i < RINGS.length; i++) { const k = RINGS[i].stiff, h = dt / 2; for (let j = 0; j < 2; j++) { st.fv[i] += ((st.th - st.follow[i]) * k - st.fv[i] * Math.sqrt(k) * 1.25) * h; st.follow[i] += st.fv[i] * h; } }
    st.follow[0] = st.th - Math.sin(st.th / TOOTH * TAU) * TOOTH / TAU * .55 * (1 - smooth(.4, 2.2, Math.abs(st.om)));
    const fast = st.calm ? 0 : clamp(st.om * idle, -7, 7); st.wind = lerp(st.wind, clamp(fast / 3.2, -1, 1), ease(3.2, dt)); st.swirl += fast * dt * .22; st.swirl *= Math.exp(-dt * .35);
    st.push = lerp(st.push, smooth(.3, 6, Math.abs(fast)), ease(2, dt)); st.roll = lerp(st.roll, st.calm ? 0 : fast * .0045, ease(2.6, dt));
    const c = finger && !st.calm ? [finger.x / cssW - .5, finger.y / cssH - .5] : [0, 0]; for (const i of [0, 1]) st.cam[i] = lerp(st.cam[i], c[i], ease(2.2, dt));
    st.pulse *= Math.exp(-dt * 1.7); for (const d of st.drops) { d.r += dt * 7.5; d.a = Math.exp(-d.r * .075); }
    if (finger) { finger.vx *= Math.exp(-dt * 12); finger.vy *= Math.exp(-dt * 12); }
  }

  const pass = (p, to, o) => { gl.useProgram(p); gl.bindFramebuffer(gl.FRAMEBUFFER, to ? to.f : null); gl.viewport(0, 0, to ? to.w : W, to ? to.h : H); set(p, o); gl.drawArrays(gl.TRIANGLES, 0, 3); };
  function draw(dt) {
    size(); const asp = W / H, tall = asp < 1, v = opt.view, D = v?.D || dayAt(st.day);
    const base = tall ? [0, -13.5, 2.5] : [0, -4.5, 1.7], aim = tall ? [0, 40, 11.4] : [0, 40, 8.6], tv = tall ? clamp(.236 / asp, .36, .62) : clamp(.571 * Math.max(1, 1.62 / asp), .4, .8), sx = tall ? 0 : -.2;
    eye = [base[0] + st.cam[0] * 5.2, base[1] + st.push * 5.5, base[2] + st.cam[1] * -1.5 + st.push * .3]; let V = look(eye, [aim[0] + st.cam[0] * .8, aim[1], aim[2]], st.roll), Pm = persp(tv, asp, 1, 600, -sx); if (v) { eye = v.eye; V = look(eye, v.aim, v.roll || 0); Pm = persp(v.tv, asp, .12, 700, 0); Pm[8] = -(v.jx || 0) - (v.sx || 0); Pm[9] = -(v.jy || 0) - (v.sy || 0); } VP = mul(Pm, V);
    const px = q => { const c = point(VP, q); return [c[0] / c[3] * .5 + .5, c[1] / c[3] * .5 + .5]; }, hub = px(HUB), rim = px([17.6, 40, 7.5]); hubPx = [hub[0] * cssW, (1 - hub[1]) * cssH]; ringPx = (rim[0] - hub[0]) * cssW; horizon = px([eye[0], eye[1] + 5000, 0])[1];
    const from = [D.x, 44, D.z], sun = norm(from), glow = norm([D.x * .8, 44, Math.max(D.z, 1.5)]), sunPx = px([eye[0] + sun[0] * 900, eye[1] + sun[1] * 900, eye[2] + sun[2] * 900]);
    const Ls = norm([sun[0], sun[1] - .12, sun[2] + .42]), lvp = mul(ortho(24, 10, 130), look([HUB[0] + Ls[0] * 60, 34 + Ls[1] * 60, 6 + Ls[2] * 60], [0, 34, 6]));
    const common = { uLit: D.lit, uDark: D.dark, uGlow: glow, uSun: sun, uEye: eye, uTau: st.tau, uSunK: D.sun, uStars: D.stars, uHand: D.hand, uPulse: st.pulse, uNoise: 0, uEx: v?.ex ?? 1, uFar: v?.far ?? 0, uTight: v?.tight ?? 15 };
    parts.forEach(p => { if (p.ring != null) p.m = mul(atHub, v?.align ? facing(RINGS[p.ring].m(st.follow[p.ring]), rotY(st.follow[p.ring] * (p.ring % 2 ? -1 : 1)), v.align) : RINGS[p.ring].m(st.follow[p.ring])); });
    tex(0, noise); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.depthFunc(gl.LEQUAL);
    // 1 shadows
    gl.bindFramebuffer(gl.FRAMEBUFFER, sh.f); gl.viewport(0, 0, SH, SH); gl.clear(gl.DEPTH_BUFFER_BIT); gl.useProgram(P.depth); set(P.depth, { uVP: lvp }); for (const p of parts) { set(P.depth, { uM: p.m }); gl.bindVertexArray(p.g.a); gl.drawElements(gl.TRIANGLES, p.g.n, gl.UNSIGNED_INT, 0); }
    const solids = vp => { gl.useProgram(P.solid); tex(1, sh.t); set(P.solid, { ...common, uVP: vp, uLVP: lvp, uShadow: 1, uWind: st.wind }); for (const p of parts) { set(P.solid, { uM: p.m, uMat: p.mat, uCloth: p.mat == 3 ? 1 : 0, uSpin: p.ring === 0 ? clamp(Math.abs(st.om) * .8, 0, 1) : 0 }); gl.bindVertexArray(p.g.a); gl.drawElements(gl.TRIANGLES, p.g.n, gl.UNSIGNED_INT, 0); } };
    // 2 the world upside down, for the water
    const flip = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1]), inv = invert(VP);
    gl.bindFramebuffer(gl.FRAMEBUFFER, B.refl.f); gl.viewport(0, 0, B.refl.w, B.refl.h); gl.clear(gl.DEPTH_BUFFER_BIT | gl.COLOR_BUFFER_BIT); tex(2, blank.t); solids(mul(VP, flip)); gl.bindVertexArray(none); gl.useProgram(P.back); set(P.back, { ...common, uInv: inv, uFlat: 1, uRefl: 2 }); gl.drawArrays(gl.TRIANGLES, 0, 3);
    // 3 the world
    gl.bindFramebuffer(gl.FRAMEBUFFER, B.ms.f); gl.viewport(0, 0, W, H); gl.clear(gl.DEPTH_BUFFER_BIT | gl.COLOR_BUFFER_BIT); solids(VP);
    const feet = []; RINGS.forEach((r, i) => { const m = parts[i].m, a = m[2] * r.r, b = m[10] * r.r, l = Math.hypot(a, b), k = -HUB[2] / l; if (Math.abs(k) >= 1) return; const c = Math.atan2(b, a), w = Math.acos(k), v = i ? st.fv[i] : st.om; for (const s of [1, -1]) { const t = c + s * w, x = Math.cos(t) * r.r, z = Math.sin(t) * r.r; feet.push(HUB[0] + m[0] * x + m[8] * z, HUB[1] + m[1] * x + m[9] * z, 0, clamp(Math.abs(v) * .3, .03, 1) * (i ? .7 : 1)); } });
    const F8 = new Float32Array(32); F8.set(feet.slice(0, 32)); const D4 = new Float32Array(16); st.drops.forEach((d, i) => D4.set([d.x, d.y, d.r, d.a], i * 4));
    gl.bindVertexArray(none); gl.depthMask(false); tex(2, B.refl.t); gl.useProgram(P.back); set(P.back, { ...common, uInv: inv, uFlat: 0, uRefl: 2, uFeet: F8, uDrop: D4 }); gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.colorMask(true, true, true, false); gl.useProgram(P.dust); set(P.dust, { ...common, uVP: VP, uPx: Math.min(W, H) * 1.4, uSwirl: st.swirl }); gl.bindVertexArray(dust); gl.drawArrays(gl.POINTS, 0, DUST); gl.colorMask(true, true, true, true); gl.disable(gl.BLEND); gl.bindVertexArray(none);
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, B.ms.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, B.main.f); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT]); gl.disable(gl.DEPTH_TEST);
    // 4 shafts and the glow of the hand
    const A = [asp, 1]; tex(3, B.main.t); pass(P.mask, B.a, { uT: 3, uAsp: A, uS: sunPx }); for (const [s, a, b] of [[.115, B.a, B.b], [.030, B.b, B.a], [.008, B.a, B.b]]) { tex(3, a.t); pass(P.ray, b, { uT: 3, uS: sunPx, uStep: s }); }
    tex(3, B.b.t); pass(P.blur, B.a, { uT: 3, uD: [1.5 / B.a.w, 0] }); tex(3, B.a.t); pass(P.blur, B.b, { uT: 3, uD: [0, 1.5 / B.a.h] });
    // 5 the fog the finger pushes
    if (F) { tex(4, F[0].t); const u = finger ? [finger.x / cssW, 1 - finger.y / cssH, 90, clamp(Math.hypot(finger.vx, finger.vy) * 3, 0, .5)] : [0, 0, 1, 0]; pass(P.field, F[1], { uT: 4, uDt: Math.min(dt, .034), uTouch: u, uPush: finger ? [clamp(finger.vx, -2.2, 2.2) * .8, clamp(finger.vy, -2.2, 2.2) * .8] : [0, 0], uHub: [...hub, asp, ringPx / cssH], uTurn: st.calm ? 0 : st.om * (tick != null && !finger ? 0 : 1) }); F.reverse(); }
    // 6 all together
    tex(3, B.main.t); tex(4, F ? F[0].t : blank.t); tex(5, B.b.t); pass(P.last, null, { ...common, uT: 3, uField: 4, uRay: 5, uAsp: A, uS: sunPx, uHor: horizon, uSeed: st.calm ? 1 : (st.tau * 61) % 97, uMist: 1 });
  }

  /* frames, and what they cost */
  function frame(t) {
    raf = requestAnimationFrame(frame); const ms = last ? t - last : 16.7; last = t; const dt = clamp(ms / 1000, .001, .05);
    let q = null; if (timer && opt.measure && !query) { q = query = gl.createQuery(); gl.beginQuery(timer.TIME_ELAPSED_EXT, q); }
    step(dt); draw(dt); if (q) gl.endQuery(timer.TIME_ELAPSED_EXT); else if (query && gl.getQueryParameter(query, gl.QUERY_RESULT_AVAILABLE)) { if (!gl.getParameter(timer.GPU_DISJOINT_EXT)) gpu = gl.getQueryParameter(query, gl.QUERY_RESULT) / 1e6; gl.deleteQuery(query); query = null; }
    opt.onFrame?.(ms, gpu); if (!st.seen) { st.seen = true; opt.onReady?.(); }
    // if the phone cannot keep up, give up a little sharpness rather than smoothness
    if (ms < 200) frames.push(ms); if (frames.length >= 45) { const m = frames.slice().sort((a, b) => a - b)[33]; frames = []; if (m > 18.8 && scale > 1 && !opt.fixed) { scale = Math.max(1, scale * (m > 26 ? .76 : .88)); } }
    if (st.rest > 2.6 && st.calm) stop();
  }
  const stop = () => { cancelAnimationFrame(raf); raf = 0; last = 0; frames = []; }, go = () => { if (live && !raf && !document.hidden) raf = requestAnimationFrame(frame); };
  document.addEventListener('visibilitychange', () => document.hidden ? stop() : go());
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); live = false; stop(); opt.onLost?.(); }); canvas.addEventListener('webglcontextrestored', () => opt.onBack?.());

  return {
    gl, st, start() { live = true; go(); }, stop() { live = false; stop(); }, draw, step,
    down(x, y) { st.back = null; tick = null; st.rest = 0; finger = { x, y, a: angle(x, y), goal: st.th, vx: 0, vy: 0, t: performance.now(), at: performance.now(), moved: 0, far: 0, drift: false }; go(); },
    move(x, y) { const f = finger; if (!f) return; const n = performance.now(), dt = Math.max(4, n - f.t) / 1000, dx = x - f.x, dy = y - f.y; f.far += Math.hypot(dx, dy); if (f.far > 5) f.moved = 1;
      // near the middle a small step is a big angle, so there the finger counts as if it were further out
      const R = Math.max(Math.hypot(x - hubPx[0], y - hubPx[1]), ringPx * .34), nx = (x - hubPx[0]) / R, ny = (y - hubPx[1]) / R; f.goal += clamp((dx * -ny + dy * nx) / R, -1.2, 1.2);
      f.vx = lerp(f.vx, dx / cssW / dt, .5); f.vy = lerp(f.vy, -dy / cssH / dt, .5); f.x = x; f.y = y; f.t = n; },
    up() { const f = finger; if (!f) return; const n = performance.now(), tap = !f.moved && n - f.at < 320, onHand = Math.abs(f.x - hubPx[0]) < 34 && f.y > hubPx[1] - ringPx * .95 && f.y < hubPx[1] + ringPx * .5; finger = null; st.rest = 0; if (n - f.t > 90) st.om *= .15; st.om = clamp(st.om, -9, 9); if (tap && onHand) this.home(); },
    home() { st.pulse = 1; wave(); const far = Math.abs(st.th); st.day -= Math.round(st.day - st.th / TAU) ; if (far > .001) st.back = { t: 0, d: clamp(.9 + Math.sqrt(far) * .35, 1, 2.6), th: st.th, day: st.day }; tick = null; opt.onHand?.(); go(); },
    turn(n) { tick = null; st.rest = 0; st.back = null; st.om += n * TOOTH * 3.1; go(); },
    get zone() { return { x: hubPx[0], y: hubPx[1], r: ringPx * 1.06 }; }, get info() { return { W, H, scale, gpu, fog: !!F, timer: !!timer }; },
    name() { const e = gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); },
  };
}
function invert(m) {
  const o = new Float32Array(16), a = Array.from({ length: 4 }, (_, r) => Array.from({ length: 8 }, (_, c) => c < 4 ? m[c * 4 + r] : +(c - 4 == r)));
  for (let i = 0; i < 4; i++) { let p = i; for (let r = i; r < 4; r++) if (Math.abs(a[r][i]) > Math.abs(a[p][i])) p = r; [a[i], a[p]] = [a[p], a[i]]; const k = a[i][i]; for (let c = 0; c < 8; c++) a[i][c] /= k; for (let r = 0; r < 4; r++) if (r != i) { const f = a[r][i]; for (let c = 0; c < 8; c++) a[r][c] -= f * a[i][c]; } }
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) o[c * 4 + r] = a[r][c + 4]; return o;
}

/* ---------- sound: made here, nothing is loaded. It starts only when asked ---------- */
function Sound() {
  let ac, out, roll, rollF, low, lastTick = 0;
  const hit = (freqs, dur, vol, q = 1) => { const t = ac.currentTime; freqs.forEach(([f, v, d]) => { const o = ac.createOscillator(), g = ac.createGain(); o.frequency.value = f * (1 + (Math.random() - .5) * .012 * q); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol * v, t + .002); g.gain.exponentialRampToValueAtTime(.0001, t + dur * d); o.connect(g).connect(out); o.start(t); o.stop(t + dur * d + .05); }); };
  return {
    on: false,
    toggle() {
      if (!ac) {
        ac = new (window.AudioContext || window.webkitAudioContext)(); out = ac.createGain(); out.gain.value = 0; const c = ac.createDynamicsCompressor(); out.connect(c).connect(ac.destination);
        const n = ac.sampleRate * 4, b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); let x = 0; for (let i = 0; i < n; i++) { x = (x + (Math.random() * 2 - 1) * .03) * .996; d[i] = x * 2.2; } for (let i = 0; i < 4000; i++) d[i] = lerp(d[n - 4000 + i], d[i], i / 4000);
        const s = ac.createBufferSource(); s.buffer = b; s.loop = true; s.loopEnd = (n - 4000) / ac.sampleRate; rollF = ac.createBiquadFilter(); rollF.type = 'lowpass'; rollF.frequency.value = 120; roll = ac.createGain(); roll.gain.value = 0; s.connect(rollF).connect(roll).connect(out); s.start();
        low = ac.createGain(); low.gain.value = .05; for (const f of [55, 82.6]) { const o = ac.createOscillator(); o.frequency.value = f; o.connect(low); o.start(); } low.connect(out);
      }
      this.on = !this.on; ac.resume(); out.gain.setTargetAtTime(this.on ? .8 : 0, ac.currentTime, .12); return this.on;
    },
    tooth(speed, held, idle) { if (!this.on) return; const t = ac.currentTime; if (t - lastTick < .028) return; lastTick = t; const v = idle ? .05 : clamp(.07 + speed * .02, 0, .16); hit([[1870, 1, .5], [3120, .5, .3], [742, .8, 1], [96, held ? 1.8 : 1.1, .8]], .09, v); },
    hand() { if (this.on) hit([[110, 1, 1], [220.6, .5, .8], [303, .35, .6], [442, .22, .5], [611, .12, .35]], 5, .22, 0); },
    move(speed, hold) { if (!this.on) return; const t = ac.currentTime, s = clamp(speed / 6, 0, 1); roll.gain.setTargetAtTime(.05 + s * .7, t, .08); rollF.frequency.setTargetAtTime(110 + s * 620, t, .1); low.gain.setTargetAtTime(.05 * (1 - hold * .9), t, .15); },
  };
}
