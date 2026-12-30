"""Studio-Cronos: the mark and the letters, grown.
Every form is a set of limbs (a curve with a thickness that changes) or bodies, written as distances; where limbs meet they flow together, as they do in a tree.
The mark: one round earth, parted into six fields by a tree. The tree is only the space between them. Turned half round it is the same: the roots are the crown.
The letters: strokes thin at the waist and broad at the ends, cut flat. One of them carries something: the hole of the last O is a seed, leaning as the trunk leans.
grow.py OUT.json  (needs numpy, contourpy)   -> logo.mjs puts the pieces together"""
import sys, json, numpy as np
from multiprocessing import Pool
U = 56; X = Y = None
def grid(w, h, x0, y0):
    global X, Y; yy, xx = np.mgrid[0:h*U, 0:w*U].astype('f4'); X = (xx+.5)/U-x0; Y = (yy+.5)/U-y0
def smin(ds,k):
    d=ds[0]
    for e in ds[1:]: h=np.clip(.5+.5*(e-d)/k,0,1); d=e*(1-h)+d*h-k*h*(1-h)
    return d
smax=lambda a,b,k:-smin([-a,-b],k)
def ell(cx,cy,a,b,t=0):
    c,s=np.cos(t),np.sin(t); x,y=(X-cx)*c+(Y-cy)*s,-(X-cx)*s+(Y-cy)*c; k0=np.hypot(x/a,y/b); return k0*(k0-1)/(np.hypot(x/a/a,y/b/b)+1e-6)
H=24; C=.45                                     # C: how round a cut end is
band=lambda d,x0=-9,x1=99,y0=0,y1=H: smax(smax(smax(smax(d,y0-Y,C),Y-y1,C),x0-X,C),X-x1,C)
def stem(x, a=2.8, f=.8, y=12, q=12):      # a stem: thinnest at height y, broader by f at the ends
    v = (Y-y)/q; return (np.abs(X-x)-a-f*v*v)/np.sqrt(1+(2*f*v/q)**2)
def bar(y, x, a, f, q):                     # the same lying down
    v = (X-x)/q; return (np.abs(Y-y)-a-f*v*v)/np.sqrt(1+(2*f*v/q)**2)
lean=.30; e=.45
def poly(c,r):
    d=np.full(X.shape,1e9,'f4')
    for i in range(len(c)-1):
        a,b=c[i],c[i+1]; v=b-a; h=np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1])/(v@v+1e-9),0,1); d=np.minimum(d,np.hypot(X-a[0]-h*v[0],Y-a[1]-h*v[1])-(r[i]+h*(r[i+1]-r[i])))
    return d
def bez(segs,n=26):
    out=[]; 
    for k,(a,b,c,d) in enumerate(segs):
        for t in np.linspace(0,1,n,endpoint=k==len(segs)-1): out.append([(1-t)**3*a[q]+3*(1-t)**2*t*b[q]+3*(1-t)*t*t*c[q]+t**3*d[q] for q in(0,1)])
    return np.array(out)
def wid(n,w):
    u=np.linspace(0,1,len(w)); q=np.linspace(0,1,n); j=np.clip(np.searchsorted(u,q,'right')-1,0,len(w)-2); f=(q-u[j])/(u[j+1]-u[j]); f=(1-np.cos(np.pi*f))/2; w=np.array(w,float); return w[j]*(1-f)+w[j+1]*f
def right(cx,cy,a,b,p=2.3):     # a bar that ends in a round bowl to the right
    x=np.maximum(X-cx,0)/a; y=np.abs(Y-cy)/b; f=(x**p+y**p)**(1/p); gx,gy=np.gradient(f,1/U); return np.where(f>.2,(f-1)/(np.hypot(gx,gy)+1e-5),-b)
def down(cx,cy,a,b,p=2.4):
    x=np.abs(X-cx)/a; y=np.maximum(Y-cy,0)/b; f=(x**p+y**p)**(1/p); gx,gy=np.gradient(f,1/U); return np.where(f>.2,(f-1)/(np.hypot(gx,gy)+1e-5),-a)
F=.62
def soft(a,q):
    r=int(3*q*U); k=np.exp(-np.arange(-r,r+1)**2/2/(q*U)**2); k/=k.sum()
    for ax in(0,1): a=np.apply_along_axis(lambda v:np.convolve(np.pad(v,r,mode='edge'),k,'valid'),ax,a)
    return a
def bowl(o,i,x=3.5): st=stem(x,f=F); hole=smax(i,-st,1.3); return np.maximum(smin([band(st),np.maximum(o,x-X)],.9),-Y),hole   # stem and bowl, and the hole that is cut last
def grain(cx,cy,h,w,a):
    c,q=np.cos(a),np.sin(a); x=(X-cx)*c+(Y-cy)*q; y=-(X-cx)*q+(Y-cy)*c; R=(h*h+w*w)/(2*w); d=R-w; return np.maximum(np.hypot(x-d,y)-R,np.hypot(x+d,y)-R)
def O(k=0):
    w=26; o=ell(w/2,12,w/2,12+e)
    if k: h,b,a=11.3,5.5,.36; return w,smax(o,-grain(w/2,12,h,b,a),.25)
    return w,smax(o,-ell(w/2,12,w/2-5.7,12-2.4,lean*.55),.3)
def letter(c,k=0):
    if c=='O': return O(k)
    if c=='I': return 7,band(stem(3.5,f=F))
    if c=='T': w=21; return w,band(smin([smax(stem(w/2,2.75,1.0,7,17),1-Y,.1),bar(1.3,w/2,1.35,1.15,w/2)],2.2),0,w)
    if c=='U':
        w=23; f=np.clip((9-Y)/12,0,1)**2; o=down(w/2,11.5,w/2-.6+f*.55,12.5+e); i=down(w/2+1.45,11.5,w/2-.6-4.2-f*.9,12.5+e-2.9); return w,smax(smax(o,-i,.3),-Y,C)
    if c=='D':
        w=25.4; o=right(11,12,w-11,12); i=right(11,12,w-11-6,12-2.75); d,q=bowl(o,i); return w,np.maximum(np.maximum(d,Y-24),-q)
    if c=='C': w=26; hole=smin([ell(w/2,12,w/2-5.7,12-2.4,lean*.55),ell(21.5,12.1,8.6,6.5)],2.4); return 21.8,smax(smax(ell(w/2,12,w/2,12+e),-hole,.35),X-21.7,C)
    if c=='R':
        hb=14.2; o=right(9.5,hb/2,9.2,hb/2); i=right(9.5,hb/2,9.2-5.6,hb/2-2.65); leg=bez([((9.4,11.6),(13.2,13.4),(17.2,20.4),(22.4,27.4))],60); d,q=bowl(o,i)
        return 22.9,np.maximum(smin([d,smax(smax(poly(leg,wid(len(leg),[1.9,3.0])),Y-24,C),X-22.7,C)],1.2),-q)
    if c=='N': return 24.6,band(smin([stem(1.95,1.35,.6),stem(22.65,1.35,.6),poly(np.array([(-1.6,-4.),(26.2,28.)]),[3.0,3.0])],.9),.5,24.1)
    if c=='S':
        h=[((17.8,5.6),(15.6,2.7),(12.9,1.3),(9.8,1.3)),((9.8,1.3),(6.0,1.3),(3.15,3.4),(3.15,6.5)),((3.15,6.5),(3.15,9.9),(6.0,10.7),(9.3,12))]; r=[tuple((18.6-x,24-y) for x,y in g[::-1]) for g in h[::-1]]; c=bez(h+r,40)
        d=soft(poly(c,wid(len(c),[2.0,1.4,2.45,2.75,2.45,1.4,2.0])),.8); return 18.6,smax(smax(d,np.minimum(X-16.7,9.4-Y),C),np.minimum(1.9-X,Y-14.6),C)
    if c=='-': return 9.5,smax(smax(bar(12.3,4.75,1.5,.75,4.75),-X,C),X-9.5,C)
def limb(p,w,n=90):
    "catmull-rom through the points: one limb from root tip to twig tip"
    p=[np.array(q,float) for q in p]; p=[2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]; c=[]
    for i in range(1,len(p)-2):
        a,b,cc,d=p[i-1:i+3]
        for t in np.linspace(0,1,14,endpoint=i==len(p)-3): c.append(.5*((2*b)+(-a+cc)*t+(2*a-5*b+4*cc-d)*t*t+(-a+3*b-3*cc+d)*t**3))
    c=np.array(c); s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; r=np.interp(s/s[-1],np.linspace(0,1,len(w)),w); d=np.full(X.shape,1e9,'f4')
    for i in range(len(c)-1):
        a,b=c[i],c[i+1]; v=b-a; h=np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1])/(v@v+1e-9),0,1); d=np.minimum(d,np.hypot(X-a[0]-h*v[0],Y-a[1]-h*v[1])-(r[i]+h*(r[i+1]-r[i])))
    return d
# ---- the mark, on -20..20
big, small, twig = [(1.0,-4.2),(4.6,-10),(8.4,-20.5)], [(.9,-3.4),(-1.0,-9),(-5.4,-20.5)], [(.2,.6),(3.8,-3.2),(9,-4.2),(18,-9)]
def mark(wb, ws, wt, r):
    turn = lambda d: d[::-1, ::-1]; s, t = limb(small, ws[::-1]), limb(twig, wt)
    return soft(smax(np.hypot(X, Y)-18, -smin([limb([(-x,-y) for x,y in big[::-1]]+[(0,0)]+big, wb), s, turn(s), t, turn(t)], 2), r), .3)
MARK = {'mark': ((.5,.8,1.6,1.8,1.6,.8,.5),(.5,.8,1.6),(1.6,.95,.6,.45),1.8), 'small': ((.9,1.1,1.8,1.9,1.8,1.1,.9),(.9,1.1,1.75),(1.7,1.2,.95,.9),2.2)}   # small: the same with a stouter tree, for icons
def fit(p, a, b, tol):          # the fewest cubic curves through the points p, leaving along a and arriving along b (Schneider 1990)
    if len(p) < 3: h = np.linalg.norm(p[-1]-p[0])/3; return [(p[0], p[0]+a*h, p[-1]+b*h, p[-1])]
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L = u[-1]; u = u/L
    for k in range(9):
        B = np.stack([(1-u)**3, 3*(1-u)**2*u, 3*(1-u)*u*u, u**3], 1); A1, A2 = B[:, 1:2]*a, B[:, 2:3]*b; q = p-(B[:, :1]+B[:, 1:2])*p[0]-(B[:, 2:3]+B[:, 3:])*p[-1]
        M = np.array([[np.sum(A1*A1), np.sum(A1*A2)], [np.sum(A1*A2), np.sum(A2*A2)]]); D = np.linalg.det(M); h = np.linalg.solve(M, [np.sum(A1*q), np.sum(A2*q)]) if abs(D) > 1e-9 else [L/3, L/3]
        if min(h) < L*.02 or max(h) > L: h = [L/3, L/3]
        c = np.array([p[0], p[0]+a*h[0], p[-1]+b*h[1], p[-1]]); e = B@c-p; E = np.hypot(*e.T); m = int(E.argmax())
        if E[m] < tol: return [tuple(c)]
        d1 = 3*((1-u)**2)[:, None]*(c[1]-c[0])+6*((1-u)*u)[:, None]*(c[2]-c[1])+3*(u**2)[:, None]*(c[3]-c[2]); d2 = 6*(1-u)[:, None]*(c[2]-2*c[1]+c[0])+6*u[:, None]*(c[3]-2*c[2]+c[1])
        u = np.clip(u-np.sum(e*d1, 1)/(np.sum(d1*d1, 1)+np.sum(e*d2, 1)+1e-9), 0, 1); u[0], u[-1] = 0, 1; u = np.maximum.accumulate(u)
    m = min(max(m, 2), len(p)-3) if len(p) > 5 else len(p)//2; r = 4; t = p[max(m-r, 0)]-p[min(m+r, len(p)-1)]; t = t/np.linalg.norm(t); return fit(p[:m+1], a, t, tol)+fit(p[m:], -t, b, tol)
def trace(d, x0, y0, tol=.007):
    from contourpy import contour_generator; f = lambda v: f'{round(float(v[0]), 3):g} {round(float(v[1]), 3):g}'; out = []
    for p in contour_generator(z=d).lines(0):
        p = (p+.5)/U-(x0, y0); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        if s[-1] < 2: continue
        n = int(s[-1]*24); q = np.linspace(0, s[-1], n+1); p = np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])][:-1]; g = np.roll(p, -3, 0)-np.roll(p, 3, 0); g /= np.linalg.norm(g, axis=1)[:, None]
        k = int(np.abs(np.roll(g, 3, 0)[:, 0]*np.roll(g, -3, 0)[:, 1]-np.roll(g, 3, 0)[:, 1]*np.roll(g, -3, 0)[:, 0]).argmax())
        # cut the ring into four, each at the point of strongest turn near it, then fit each part
        c = sorted({(k+n*i//4) % n for i in range(4)}); parts = []
        for a, b in zip(c, c[1:]+[c[0]+n]): i = np.arange(a, b+1) % n; parts += fit(p[i], g[i[0]], -g[i[-1]], tol)
        out.append('M'+f(parts[0][0])+''.join('C'+' '.join(map(f, c[1:])) for c in parts)+'Z')
    return out
def job(k):
    if k in MARK: grid(40, 40, 20, 20); return k, trace(mark(*MARK[k]), 20, 20)
    grid(34, 34, 4, 5); w, d = letter(k[0], len(k)-1); return k, [w, ''.join(trace(d, 4, 5))]
if __name__ == '__main__':
    with Pool(3) as p: json.dump(dict(p.map(job, ['mark', 'small', *'STUDIOCRN-', 'O*'], 1)), open(sys.argv[1], 'w'), indent=0)
