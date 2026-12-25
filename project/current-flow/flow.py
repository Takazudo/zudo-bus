"""Solve DC current on the copper of zudo-bus.kicad_pcb and write scene.json for the 3D explainer.

Each net is rasterised on both layers, joined at vias and plated pads, and solved as a resistor
grid. Current lines are then sampled from the solution. Needs numpy, scipy and pillow, not KiCad.
"""
import json, re, sys, math, collections
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu
from scipy.ndimage import gaussian_filter1d
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; sys.path.insert(0,str(ROOT/'project/bus-preview'))
import extract as X
from kicad_pcb import read_board
H=.2; X0,Y0,X1,Y1=0,-2,220,44; W=int(round((X1-X0)/H)); HH=int(round((Y1-Y0)/H))
RS=1.72e-8*(1+.00393*40)/63e-6   # 60 C, 2 oz less tolerance: same basis as docs power budget
raw=(ROOT/'zudo-bus.kicad_pcb').read_text()
items=re.split(r'\n\t(?=\()',raw)
num=r'(-?[\d.]+)'
nets=collections.defaultdict(lambda:dict(F=[],B=[],via=[],svgF=[],svgB=[]))
f=X.fmt
for it in items:
    kind=re.match(r'\(([a-z_]+)',it); kind=kind and kind[1]
    if kind not in('segment','via','zone'): continue
    n=re.search(r'\(net "([^"]*)"\)',it)
    if not n: continue
    N=nets[n[1]]
    if kind=='segment':
        a=[float(v) for v in re.search(rf'\(start {num} {num}\)',it).groups()+re.search(rf'\(end {num} {num}\)',it).groups()]
        w=float(re.search(rf'\(width {num}\)',it)[1]); L=re.search(r'\(layer "(.)',it)[1]
        N[L].append(('s',a,w)); N['svg'+L].append(f'<path d="M{f(a[0])} {f(a[1])}L{f(a[2])} {f(a[3])}" fill="none" stroke-width="{f(w)}"/>')
    elif kind=='via':
        x,y=map(float,re.search(rf'\(at {num} {num}\)',it).groups()); s=float(re.search(rf'\(size {num}\)',it)[1])
        N['via'].append((x,y,s/2))
        for L in 'FB': N['svg'+L].append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s/2)}"/>')
    else:
        for part in it.split('(filled_polygon')[1:]:
            L=re.search(r'\(layer "(.)',part)[1]
            pts=[(round(float(a),2),round(float(b),2)) for a,b in re.findall(rf'\(xy {num} {num}\)',part)]
            N[L].append(('z',pts)); N['svg'+L].append('<path d="M'+'L'.join(f'{f(a)} {f(b)}' for a,b in pts)+'Z"/>')
pads={}
for g in json.loads((ROOT/'components/placements.json').read_text()).values():
    for c in g:
        for p in c['pads']:
            pads[c['reference'],p['pin']]=(p['net'],*p['xy_mm'],p['drill_mm']>0)
board=read_board(ROOT/'zudo-bus.kicad_pcb')
for fp in board.footprints:
    ref=fp.props['Reference']
    for p in fp.pads:
        key=(ref,p.number)
        if key not in pads: continue
        x,y=X.pad_position(fp,p); n=pads[key][0]; ang=p.angle%180
        w,h=(p.h,p.w) if 45<ang<135 else (p.w,p.h)
        for L in ('FB' if p.drill else 'F'):
            nets[n][L].append(('r',x,y,w,h))
            r=min(w,h)/2 if p.shape in('oval','circle') else min(w,h)*p.rratio if p.shape=='roundrect' else 0
            nets[n]['svg'+L].append(f'<rect x="{f(x-w/2)}" y="{f(y-h/2)}" width="{f(w)}" height="{f(h)}" rx="{f(r)}"/>')
        if p.drill: nets[n]['via'].append((x,y,min(w,h)/2*.8))
P=lambda x,y:((x-X0)/H-.5,(y-Y0)/H-.5)
class Net:
    def __init__(s,name):
        N=nets[name]; s.mask=np.zeros((2,HH,W),bool)
        for l,L in enumerate('FB'):
            im=Image.new('1',(W,HH)); d=ImageDraw.Draw(im)
            for it in N[L]:
                if it[0]=='z': d.polygon([P(*p) for p in it[1]],fill=1)
                elif it[0]=='s': d.line([P(*it[1][:2]),P(*it[1][2:])],fill=1,width=max(2,round(it[2]/H)))
                else:
                    _,x,y,w,h=it; d.rectangle([P(x-w/2,y-h/2),P(x+w/2,y+h/2)],fill=1)
            s.mask[l]=np.array(im)
        s.idx=-np.ones(s.mask.shape,int); s.idx[s.mask]=np.arange(s.mask.sum()); s.n=s.mask.sum()
        a=[];b=[];g=[]
        for A,B in((s.idx[:,:,:-1],s.idx[:,:,1:]),(s.idx[:,:-1],s.idx[:,1:])):
            m=(A>=0)&(B>=0); a.append(A[m]);b.append(B[m]);g.append(np.full(m.sum(),1/RS))
        for x,y,r in N['via']:
            i,j=int((x-X0)/H),int((y-Y0)/H); k=max(1,int(r/H))
            A=s.idx[0,j-k:j+k+1,i-k:i+k+1];B=s.idx[1,j-k:j+k+1,i-k:i+k+1];m=(A>=0)&(B>=0)
            if m.sum(): a.append(A[m]);b.append(B[m]);g.append(np.full(m.sum(),1/(.6e-3*m.sum())))
        s.a,s.b,s.g=map(np.concatenate,(a,b,g))
        s.pos=np.argwhere(s.mask)
    def cell(s,ref,pin):
        n,x,y,_=pads[ref,pin]; i,j=int((x-X0)/H),int((y-Y0)/H)
        A=s.idx[0,j-2:j+3,i-2:i+3]; return A[A>=0]
    def solve(s,src,dst):
        """src/dst: list of (ref,pin,weight); returns drop per dst (V at 1A) and walker."""
        I=np.zeros(s.n)
        for sign,L in((1,src),(-1,dst)):
            T=sum(w for *_,w in L)
            for r,p,w in L: c=s.cell(r,p); I[c]+=sign*w/T/len(c)
        # factor once per connected component; every load case reuses it
        if not hasattr(s,'lab'):
            G=coo_matrix((s.g,(s.a,s.b)),shape=(s.n,s.n)); s.lab=connected_components(G,False)[1]; s.lu={}
        c0=s.lab[s.cell(*src[0][:2])[0]]; keep=s.lab==c0
        assert abs(I[~keep]).sum()==0,('disconnected',src,dst)
        n=keep.sum()
        if c0 not in s.lu:
            new=np.cumsum(keep)-1; m=keep[s.a]; a,b,g=new[s.a[m]],new[s.b[m]],s.g[m]
            L=coo_matrix((np.r_[g,g,-g,-g],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(n,n)).tocsr()
            s.lu[c0]=splu(L[1:,1:].tocsc(),permc_spec='MMD_AT_PLUS_A',options=dict(SymmetricMode=True),diag_pivot_thresh=0.)
        v=np.zeros(n); v[1:]=s.lu[c0].solve(I[keep][1:])
        V=np.zeros(s.n); V[keep]=v
        out=collections.defaultdict(list); f=(V[s.a]-V[s.b])*s.g
        for x,y,c in zip(s.a,s.b,f):
            if c>1e-7: out[x].append([y,c])
            elif c<-1e-7: out[y].append([x,-c])
        return V,out,I
    def trace(s,src,dst,count):
        V,out,I=s.solve(src,dst); quota={}; paths=[]
        srcs=[(c,w) for r,p,w in src for c in s.cell(r,p)]
        T=sum(w for _,w in srcs); starts=np.interp((np.arange(count)+.5)/count,np.cumsum([w for _,w in srcs])/T,np.arange(len(srcs)))
        snk={}
        for r,p,w in dst:
            for c in s.cell(r,p): snk[c]=(r,p)
        for k in range(count):
            c=srcs[min(len(srcs)-1,int(math.ceil(starts[k])))][0]; walk=[c]
            while True:
                # sample the next cell by its share of the current; a random phase per cell plus a
                # golden-ratio step keeps repeated visits evenly spread
                opts=out[c]; tot=sum(o[1] for o in opts)+max(0,-I[c])
                if tot<=0 or len(walk)>20000: c=srcs[rng.integers(len(srcs))][0]; walk=[c]; continue
                if c not in quota: quota[c]=rng.random()
                quota[c]=(quota[c]+.618034)%1; u=quota[c]*tot
                if u<max(0,-I[c]): break
                u-=max(0,-I[c])
                for o,q in opts:
                    u-=q
                    if u<=0: break
                c=o; walk.append(c)
            assert c in snk,(len(walk),c)
            paths.append((snk[c][0],s.line(walk)))
        return paths,V
    def line(s,walk):
        p=s.pos[walk]; runs=np.split(p,np.where(np.diff(p[:,0]))[0]+1); o=[]
        for r in runs:
            q=np.c_[(r[:,2]+.5)*H+X0,(r[:,1]+.5)*H+Y0].astype(float)
            if len(q)>4:
                e0,e1=q[0].copy(),q[-1].copy(); q=gaussian_filter1d(q,min(7,len(q)/6),axis=0,mode='nearest'); q[0],q[-1]=e0,e1
            q=rdp(q,.06); o.append([int(r[0,0]),[[round(a,2),round(b,2)] for a,b in q]])
        return o
def rdp(p,e):
    if len(p)<3: return p
    d=p[-1]-p[0]; L=np.hypot(*d); r=p-p[0]
    dist=abs(d[0]*r[:,1]-d[1]*r[:,0])/L if L>1e-9 else np.hypot(*r.T)
    i=dist.argmax()
    return np.vstack([rdp(p[:i+1],e)[:-1],rdp(p[i:],e)]) if dist[i]>e else p[[0,-1]]
J=[f'J{101+i}' for i in range(12)]
rng=np.random.default_rng(6)
RAIL={'p12':('+12V in','+12V rail','Q1','P2','P8','2',('9','10'),5),'n12':('-12V in','-12V rail','Q2','P1','P7','2',('1','2'),3),'p5':('+5V in','+5V rail','Q3','P2','P8','1',('11','12'),2)}
res={'in':{},'rail':{},'gnd':{},'side':{}}; check={}
D=[(q,1) for q in'5678']; S=[(q,1) for q in'123']
for k,(ni,nr,q,pl,pr,pin,jp,m) in RAIL.items():
    A=Net(ni); R=Net(nr); d=[(q,p,1) for p,_ in D]; src=[(q,p,1) for p,_ in S]
    for side,t in(('L',pl),('R',pr)):
        ps,V=A.trace([(t,pin,1)],d,m*12); res['in'][k+side]=[p for _,p in ps]
        check[k+side]=[V[A.cell(t,pin)].mean()-np.mean([V[A.cell(q,p)].mean() for p,_ in D])]
    ps=[q for j in J for q in R.trace(src,[(j,p,1) for p in jp],m)[0]]; res['rail'][k]=ps
    print(k,collections.Counter(r for r,_ in ps),flush=True)
    for j in('J101','J106','J112'):
        V,_,_=R.solve(src,[(j,p,1) for p in jp]); check[k,j]=V[R.cell(q,'2')].mean()-V[R.cell(j,jp[0])].mean()
print('ohm(milli)',{k:round(float(np.ravel(v)[0])*1e3,2) for k,v in check.items()})
G=Net('GND')
for side,t in(('L','P1'),('R','P7')):
    ps=[q for j in J for q in G.trace([(j,str(p),1) for p in range(3,9)],[(t,'1',1)],4)[0]]
    res['gnd'][side]=[p for _,p in ps]
V,_,_=G.solve([('J106',str(p),1) for p in range(3,9)],[('P1','1',1)]); print('gnd J106 mohm',1e3*(V[G.cell('J106','5')].mean()-V[G.cell('P1','1')].mean()))
cache={'GND':G}
def net_of(n): return cache.setdefault(n,None) or cache.__setitem__(n,Net(n)) or cache[n]
def side(name,net,src,dst,c): res['side'][name]=[p for _,p in net_of(net).trace([(*a,1) for a in src],[(*a,1) for a in dst],c)[0]]
s3=lambda q:[(q,p) for p in'123']
side('led2a','+12V rail',s3('Q1'),[('LED2','1')],2); side('led2b','Net-(LED2-K)',[('LED2','2')],[('R2','1')],2); side('led2c','GND',[('R2','2')],[('P1','1')],2)
side('led1c','GND',[('P1','1')],[('R1','2')],2); side('led1b','Net-(LED1-A)',[('R1','1')],[('LED1','2')],2); side('led1a','-12V rail',[('LED1','1')],s3('Q2'),2)
side('led3a','+5V rail',s3('Q3'),[('LED3','2')],2); side('led3b','Net-(LED3--)',[('LED3','1')],[('R3','1')],2); side('led3c','GND',[('R3','2')],[('P1','1')],2)
side('tvsa','+12V rail',s3('Q1'),[('D1','1')],5); side('tvsb','GND',[('D1','2')],[('P1','1')],5)
side('capa','+12V rail',[('C203','1')],[('J103','9'),('J103','10')],3); side('capb','GND',[('J103',str(p)) for p in range(3,9)],[('C203','2')],3)
side('bulka','+12V rail',[('C1','1')],[('J103','9'),('J103','10')],3); side('bulkb','GND',[('J103',str(p)) for p in range(3,9)],[('C1','2')],3)
x=X.extract()
scene=dict(parts=x['parts'],models=x['models'],outline=x['outline'],holes=x['holes'],silk=x['silkscreen'],
  copper={n:[''.join(v['svgF']),''.join(v['svgB'])] for n,v in nets.items()},flow=res,
  pads={f'{r}.{p}':v[1:3] for (r,p),v in pads.items()},revision=x['revision'])
(HERE/'scene.json').write_text(json.dumps(scene,separators=(',',':')))
print({k:len(json.dumps(v))//1000 for k,v in scene.items()})
