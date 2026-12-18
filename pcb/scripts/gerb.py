import pickle,sys,math,os,zipfile,re
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
import pcb
from pcb import pads,parts,holes,HD,BW,BH
tracks,vias=pickle.load(open('route.pkl','rb')); out=sys.argv[1]; os.makedirs(out,exist_ok=True)
PWR={"GND","VBAT","BAT+","BAT_F","TAP1","TAP2"}
def gap(x,y,r,n,l):
    """jarak tembaga net lain ke lingkaran r"""
    m=99
    for p in pads:
        if p['net']!=n: m=min(m,(math.hypot(max(abs(x-p['x'])-p['d']/2,0),max(abs(y-p['y'])-p['d']/2,0)) if p['sh']=='r' else math.hypot(x-p['x'],y-p['y'])-p['d']/2)-r)
    for t in tracks:
        if t[0]!=n and t[1]==l:
            (a,b),(c,d)=t[2],t[3]; L=(c-a)**2+(d-b)**2; k=max(0,min(1,((x-a)*(c-a)+(y-b)*(d-b))/L))
            m=min(m,math.hypot(x-a-k*(c-a),y-b-k*(d-b))-t[4]/2-r)
    for v in vias:
        if v[0]!=n: m=min(m,math.hypot(x-v[1],y-v[2])-.45-r)
    return m
V=[]
for n,x,y in vias:
    d,h=.9,.4
    if n in PWR:
        for D,Hh in((1.6,1.0),(1.4,.8),(1.2,.7)):
            if min(gap(x,y,D/2,n,0),gap(x,y,D/2,n,1))>=.25: d,h=D,Hh;break
    V.append((n,x,y,d,h))
pickle.dump(V,open("v.pkl","wb"))
print("via daya:",[(v[0],round(v[1],1),round(v[2],1),v[3],v[4]) for v in V if v[0] in PWR])
class Ger:
    def __init__(s): s.ap={};s.b=[];s.pol='D';s.cur=None
    def use(s,k):
        if k not in s.ap: s.ap[k]=len(s.ap)+10
        if s.cur!=k: s.b.append(f"D{s.ap[k]}*"); s.cur=k
    c=staticmethod(lambda x,y:f"X{round(x*1e6)}Y{round(y*1e6)}")
    def lp(s,p):
        if p!=s.pol: s.b.append(f"%LP{p}*%"); s.pol=p
    def circ(s,x,y,d): s.use(f"C,{d:.4f}"); s.b.append(s.c(x,y)+"D03*")
    def rect(s,x,y,w,h): s.use(f"R,{w:.4f}X{h:.4f}"); s.b.append(s.c(x,y)+"D03*")
    def line(s,a,b,w): s.use(f"C,{w:.4f}"); s.b+= [s.c(*a)+"D02*",s.c(*b)+"D01*"]
    def poly(s,P): s.b.append("G36*"); s.b.append(s.c(*P[0])+"D02*"); s.b+= [s.c(*q)+"D01*" for q in P[1:]+P[:1]]; s.b.append("G37*")
    def text(s,x,y,t,h=1.0,rot=0):
        tp=TextPath((0,0),t,size=h*1.37,prop=FontProperties(family='DejaVu Sans',weight='bold')); e=tp.get_extents(); cx,cy=(e.x0+e.x1)/2,(e.y0+e.y1)/2
        c_,s_=math.cos(math.radians(rot)),math.sin(math.radians(rot))
        for P in sorted(tp.to_polygons(),key=lambda P:-abs(area(P))):
            Q=[((px-cx)*c_-(py-cy)*s_+x,(px-cx)*s_+(py-cy)*c_+y) for px,py in P[:-1]]
            s.lp('D' if area(P)<0 else 'C'); s.poly(Q)
        s.lp('D')
    def save(s,fn,fun):
        o=[f"%TF.FileFunction,{fun}*%","%FSLAX46Y46*%","%MOMM*%","G01*","G75*"]+[f"%ADD{i}{k}*%" for k,i in s.ap.items()]+["%LPD*%"]+s.b+["M02*"]
        open(os.path.join(out,fn),'w',newline='\n').write("\n".join(o)+"\n")
def area(P): return sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))/2
S=50; IW,IH=int(BW*S)+1,int(BH*S)+1
def render(fn):
    im=Image.new('L',(IW,IH),0); d=ImageDraw.Draw(im); ap={};col=255;cur=None;pos=(0,0);reg=None
    xy=lambda a,b:(a*S,(BH-b)*S)
    for ln in open(fn):
        ln=ln.strip()
        if m:=re.match(r"%ADD(\d+)([CR]),([\d.X]+)\*%",ln): ap[int(m[1])]=(m[2],[float(q) for q in m[3].split('X')]);continue
        if ln.startswith("%LP"): col=255 if ln[3]=='D' else 0;continue
        if ln=="G36*": reg=[];continue
        if ln=="G37*": d.polygon([xy(*q) for q in reg],fill=col);reg=None;continue
        if m:=re.match(r"D(\d+)\*$",ln): cur=ap[int(m[1])];continue
        m=re.match(r"X(-?\d+)Y(-?\d+)D0([123])\*",ln)
        if not m: continue
        p=(int(m[1])/1e6,int(m[2])/1e6)
        if reg is not None: reg.append(p);continue
        x,y=xy(*p)
        if m[3]=='1':
            w=cur[1][0]*S; a=xy(*pos); d.line([a,(x,y)],fill=col,width=max(1,round(w)))
            for q in(a,(x,y)): d.ellipse([q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2],fill=col)
        if m[3]=='3':
            w=cur[1][0]*S/2;h=cur[1][-1]*S/2
            (d.ellipse if cur[0]=='C' else d.rectangle)([x-w,y-h,x+w,y+h],fill=col)
        pos=p
    return im
def label(a):
    """label 4-tetangga dengan run-length union-find"""
    par=[];lab=np.zeros(a.shape,int)-1
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for r in range(a.shape[0]):
        z=np.flatnonzero(np.diff(np.concatenate([[0],a[r].astype(int),[0]])))
        for s,e in zip(z[::2],z[1::2]):
            k=len(par);par.append(k);lab[r,s:e]=k
            if r:
                for u in np.unique(lab[r-1,s:e]):
                    if u>=0:
                        x,y=f(k),f(u)
                        if x!=y: par[x]=y
    R=np.array([f(i) for i in range(len(par))]+[-1]); return R[lab]
def copper(l,isl=None):
    g=Ger(); g.poly([(.4,.4),(BW-.4,.4),(BW-.4,BH-.4),(.4,BH-.4)])
    g.lp('C')
    for p in pads:
        if p['net']=="GND": g.circ(p['x'],p['y'],p['d']+.7)
    g.lp('D')
    for p in pads:
        if p['net']=="GND":
            r=p['d']/2+.55; w=1.2 if p['ref'] in('B1','U2','U3') else .6
            for a,b in((r,0),(0,r)): g.line((p['x']-a,p['y']-b),(p['x']+a,p['y']+b),w)
    g.lp('C')
    for p in pads:
        if p['net']!="GND": (g.rect(p['x'],p['y'],p['d']+.6,p['d']+.6) if p['sh']=='r' else g.circ(p['x'],p['y'],p['d']+.6))
    for t in tracks:
        if t[0]!="GND" and t[1]==l: g.line(t[2],t[3],t[4]+.6)
    for v in V:
        if v[0]!="GND": g.circ(v[1],v[2],v[3]+.6)
    for h in holes: g.circ(*h,HD+1)
    if isl is not None:
        for r in range(0,isl.shape[0],2):
            z=np.flatnonzero(np.diff(np.concatenate([[0],isl[r].astype(int),[0]])))
            for s,e in zip(z[::2],z[1::2]): g.line((s/S,BH-r/S),((e-1)/S+.001,BH-r/S),.06)
    g.lp('D')
    for p in pads: (g.rect(p['x'],p['y'],p['d'],p['d']) if p['sh']=='r' else g.circ(p['x'],p['y'],p['d']))
    for t in tracks:
        if t[1]==l: g.line(t[2],t[3],t[4])
    for v in V: g.circ(v[1],v[2],v[3])
    return g
FN=["robot-sumo.GTL","robot-sumo.GBL"]
px=lambda x,y:(min(IH-1,round((BH-y)*S)),min(IW-1,round(x*S)))
def anal(grow=0):
    A=[]
    for l in(0,1):
        im=render(os.path.join(out,FN[l]));
        if grow: im=im.filter(ImageFilter.MaxFilter(2*grow+1))
        A.append(np.array(im)>127)
    L=[label(a) for a in A]; off=L[0].max()+1; L[1]=np.where(L[1]>=0,L[1]+off,-1)
    par={}
    def f(i):
        par.setdefault(i,i)
        while par[i]!=i: i=par[i]
        return i
    for x,y in [(p['x'],p['y']) for p in pads]+[(v[1],v[2]) for v in V]:
        q=px(x,y); a,b=f(L[0][q]),f(L[1][q]); par[a]=b
    return A,L,f
for l in(0,1): copper(l).save(FN[l],f"Copper,L{l+1},{'Top' if l==0 else 'Bot'}")
A,L,f=anal(); gnd={f(L[0][px(p['x'],p['y'])]) for p in pads if p['net']=="GND"}; assert len(gnd)==1,gnd
used={f(L[l][px(p['x'],p['y'])]) for p in pads for l in(0,1)}|{f(L[0][px(t[2][0],t[2][1])]) for t in tracks if t[1]==0}|{f(L[1][px(t[2][0],t[2][1])]) for t in tracks if t[1]==1}
for l in(0,1):
    mn=lambda a,k:np.array(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.MinFilter(k)))>127
    mx=lambda a,k:np.array(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(k)))>127
    thin=A[l]&~mx(mn(A[l],11),13)                 # leher/serpihan < ~0,2 mm
    core=A[l]&~thin; LL=label(core); seeds=set()
    for q in [(p['x'],p['y']) for p in pads]+[(v[1],v[2]) for v in V]+[((t[2][0]+t[3][0])/2,(t[2][1]+t[3][1])/2) for t in tracks if t[1]==l]: seeds.add(LL[px(*q)])
    isl=mx((core&~np.isin(LL,list(seeds)))|thin,5)
    print("lapis",l,"tembaga sisa dibuang mm2",round(isl.sum()/S/S,1)); copper(l,isl).save(FN[l],f"Copper,L{l+1},{'Top' if l==0 else 'Bot'}")
# ---- uji akhir dari file Gerber ----
def nettest(grow):
    A,L,f=anal(grow); g={}
    for p in pads: g.setdefault(f(L[0][px(p['x'],p['y'])]),set()).add(p['net'])
    n={}
    for k,v in g.items():
        for q in v: n.setdefault(q,set()).add(k)
    return [v for v in g.values() if len(v)>1],[q for q,k in n.items() if len(k)>1]
s,o=nettest(0); print("korslet:",s,"| putus:",o); assert not s and not o
s2,_=nettest(3); print("uji piksel >=0,12 mm, korslet:",s2); assert not s2
# ---- mask, silk, outline, bor ----
for fn,fu in(("robot-sumo.GTS","Soldermask,Top"),("robot-sumo.GBS","Soldermask,Bot")):
    g=Ger()
    for p in pads: (g.rect(p['x'],p['y'],p['d']+.1,p['d']+.1) if p['sh']=='r' else g.circ(p['x'],p['y'],p['d']+.1))
    for h in holes: g.circ(*h,HD+.2)
    g.save(fn,fu)
g=Ger(); box=lambda x0,y0,x1,y1:[g.line(a,b,.15) for a,b in zip([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(x1,y0),(x1,y1),(x0,y1),(x0,y0)])]
for k,(x0,y0,x1,y1) in parts.items():
    if k[0]=="B" and k!="BAL": continue
    if k in("U1","U2"):
        y1=min(y1,BH-.2)
        for x,a in((x0,1),(x1,-1)): g.line((x,y0),(x,y1),.15)
        g.line((x0,y1),(x1,y1),.15)
    else: box(max(x0,.2),max(y0,.25),x1,min(y1,BH-.2))
T0=g.text; T=lambda x,y,t,h=1.0,rot=0:T0(x+8,y,t,h,rot)
for x,t in((15.9,"LED1"),(26.2,"BALANCE 3S"),(38.5,"LED2"),(49.5,"SAKLAR"),(6.4,"BATERAI 3x1S")): T(x,7.1,t,.8)
for x in(15.9,38.5): T(x-1.25,1.5,"+",1.1); T(x+1.25,1.5,"-",1.1)
for i,t in enumerate(("-","1","2","+")): T(26.2+(i-1.5)*2.5,1.5,t,1.0)
box(8.3,.25,20.4,6.5)
for i in range(3): T(.8+3.8*i,1.9,"+",.9); T(.8+3.8*i,5.0,"-",.9); T(2.6+3.8*i+1.25,3.45,str(i+1),.8)
T0(74.6,14.75,"SEKRING 3A",1.0,90); T(31,20,"SUMO 3S R4",.8,90)
T0(15.5,18.3,"VOLT",.9); T(9.2,12.35,"+",1.0); T(9.2,14.85,"-",1.0); T(59.6,14,"M.KIRI",1.0,90); T(59.6,22,"M.KANAN",.95,90)
T0(6.3,20.2,"U3 MINI-360",.95,90); T0(6.3,12.9,"- IN +",.85);T0(6.3,27.6,"- OUT +",.85)
[T0(4.1,8.2-1.6*i,t,.8) for i,t in enumerate(("SETEL","5.0V DULU","BARU","COLOK","ESP32"))]
T(19.6,28.3,"ESP32-C3",.9); T(29.9,9,"USB",.85,90); T(41.4,28.2,"TB6612",.9)
for r in("R1","R2","R3","R4","R5","D1"):
    x0,y0,x1,y1=parts[r]; T0((x0+x1)/2+(1.2 if r=="D1" else 0),(y0+y1)/2,{"R1":"R1 1K","R2":"R2 330","R3":"R3 100K","R4":"R4 22K","R5":"R5 10K","D1":"5819"}[r],.95)
g.line((parts["D1"][0]+.5,parts["D1"][1]),(parts["D1"][0]+.5,parts["D1"][3]),.3)
T(17.6,21.6,"C3",.9);T(21.6,25.2,"C4 10U",.9);T(39.8,17.8,"C1 100U",1.0);T(41.4,23.4,"C2",.9)
for p in pads:
    if p['ref'] in("C1","C4") and p['pin']=='1': T0(p['x']-(0 if p['ref']=="C1" else 1.4),p['y']-(1.5 if p['ref']=="C1" else 0),"+",1)
g.lp('C')
for p in pads: (g.rect(p['x'],p['y'],p['d']+.3,p['d']+.3) if p['sh']=='r' else g.circ(p['x'],p['y'],p['d']+.3))
for h in holes: g.circ(*h,HD+.4)
g.lp('D'); g.save("robot-sumo.GTO","Legend,Top")
g=Ger(); [g.line(a,b,.1) for a,b in zip([(0,0),(BW,0),(BW,BH),(0,BH)],[(BW,0),(BW,BH),(0,BH),(0,0)])]; g.save("robot-sumo.GKO","Profile,NP")
D={}
for p in pads: D.setdefault(p['h'],[]).append((p['x'],p['y']))
for v in V: D.setdefault(v[4],[]).append((v[1],v[2]))
D[HD]=list(holes)
o=["M48","METRIC,TZ","FMAT,2"]+[f"T{i+1}C{d:.3f}" for i,d in enumerate(sorted(D))]+["%","G90","G05"]
for i,d in enumerate(sorted(D)): o+= [f"T{i+1}"]+[f"X{x:.3f}Y{y:.3f}" for x,y in D[d]]
open(os.path.join(out,"robot-sumo.DRL"),'w',newline='\n').write("\n".join(o+["T0","M30"])+"\n")
print("bor:",{d:len(v) for d,v in sorted(D.items())})
# jarak antar lubang
H=[(x,y,d) for d,v in D.items() for x,y in v]; print("jarak lubang min",round(min(math.hypot(a[0]-b[0],a[1]-b[1])-(a[2]+b[2])/2 for i,a in enumerate(H) for b in H[:i]),2))
# gambar papan
def board(l):
    cu=np.array(render(os.path.join(out,FN[l])))>127; mk=np.array(render(os.path.join(out,"robot-sumo.GTS")))>127
    im=np.zeros((IH,IW,3),np.uint8); im[:]=(18,74,48); im[cu]=(34,112,72); im[mk&cu]=(222,184,92)
    if l==0: im[np.array(render(os.path.join(out,"robot-sumo.GTO")))>127]=(245,245,245)
    i=Image.fromarray(im); d=ImageDraw.Draw(i)
    for x,y,h in H: q=(x*S,(BH-y)*S); d.ellipse([q[0]-h*S/2,q[1]-h*S/2,q[0]+h*S/2,q[1]+h*S/2],fill=(255,255,255))
    return i
board(0).save("top.png"); board(1).save("bot.png")
with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as z:
    for fn in sorted(os.listdir(out)): z.write(os.path.join(out,fn),fn)
