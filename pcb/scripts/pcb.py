"""PCB induk robot sumo: penempatan + autorouter. u = kanan (sisi display), v = belakang, dilihat dari atas. mm."""
import numpy as np, heapq, math, random, pickle, sys
BW,BH=78.6,29.5
DX=8.0   # papan melebar 8 mm ke kiri untuk Mini-360
pads=[]   # ref,pin,net,x,y,dia,drill,shape
parts={}  # ref: (x0,y0,x1,y1,label)
def pad(ref,pin,net,x,y,d=1.7,h=1.0,sh=None): pads.append(dict(ref=ref,pin=str(pin),net=net,x=round(x,3),y=round(y,3),d=d,h=h,sh=sh or('r' if str(pin)=='1' else 'c')))
CU,CV=19.6,17.3
for i,(l,r) in enumerate(zip(["+5V","GND","+3V3","PWMB","VSENSE","NC_IO2","NC_IO1","NC_IO0"],["PWMA","AIN2","AIN1","LED2_K","NC_IO9","STBY","BIN1","BIN2"])):
    y=CV-8.89+2.54*i
    pad("U1",["5V","G","3V3","4","3","2","1","0"][i],l,CU-7.62,y,sh='r' if i==0 else 'c'); pad("U1",["5","6","7","8","9","10","20","21"][i],r,CU+7.62,y)
parts["U1"]=(CU-9,CV-10.39,CU+9,CV+12.13)
TU,TV=41.42,17.3
for i,(l,r) in enumerate(zip(["PWMA","AIN2","AIN1","STBY","BIN1","BIN2","PWMB","GND"],["VBAT","+3V3","GND","MA1","MA2","MB2","MB1","GND"])):
    y=TV-8.89+2.54*i
    pad("U2",["PWMA","AIN2","AIN1","STBY","BIN1","BIN2","PWMB","GND"][i],l,TU-7.62,y,sh='r' if i==0 else 'c'); pad("U2",["VM","VCC","GND2","AO1","AO2","BO2","BO1","GND1"][i],r,TU+7.62,y)
parts["U2"]=(TU-10.16,TV-10.16,TU+10.16,TV+10.16)
# Mini-360 tegak: IN di depan, OUT di belakang, (+) di kanan; pitch 8,89 x 15,24
for n,k,x,y in (("IN+","VBAT",1,-1),("IN-","GND",-1,-1),("OUT+","+5VB",1,1),("OUT-","GND",-1,1)): pad("U3",n,k,6.3-DX+x*4.445,20.2+y*7.62,2.2,1.3,'r' if n=="IN+" else 'c')
parts["U3"]=(.8-DX,11.7,11.8-DX,28.7)
for i,(p,m) in enumerate([("TAP1","GND"),("TAP2","TAP1"),("BAT+","TAP2")]):
    pad(f"B{i+1}","1",p,2.6+3.8*i,1.9,2.5,1.3,'c'); pad(f"B{i+1}","2",m,2.6+3.8*i,5.0,2.5,1.3); parts[f"B{i+1}"]=(.8+3.8*i,.4,4.4+3.8*i,6.5)
def xh(ref,nets,cx,cy,vert=False,flip=1):
    n=len(nets); L=2.5*(n-1)+4.9
    for i,k in enumerate(nets):
        o=(i-(n-1)/2)*2.5
        pad(ref,i+1,k,*((cx,cy+o) if vert else (cx+o,cy)),d=1.75,h=1.0)
    parts[ref]=(cx-2.35,cy-L/2,cx+3.4,cy+L/2) if vert else (cx-L/2,cy-3.4,cx+L/2,cy+2.35)
xh("LED1",["LED1_A","GND"],15.9,3.75); xh("BAL",["GND","TAP1","TAP2","BAT+"],26.2,3.75);
xh("LED2",["LED2_A","LED2_K"],38.5,3.75); xh("SW",["BAT_F","VBAT"],49.5,3.75)
# sekring kaca 5x20: dua klip, kaki 5 mm, jarak klip 20 mm
for i,(n,y) in enumerate((("BAT+",2.25),("BAT+",7.25),("BAT_F",22.25),("BAT_F",27.25))): pad("F1",i+1,n,66.6,y,2.3,1.3)
parts["F1"]=(63.1,.6,70.1,28.9)
xh("VOLT",["VBAT","GND"],7.0,13.6,True); xh("M_A",["MA1","MA2"],54.9,13.8,True); xh("M_B",["MB2","MB1"],54.9,22.0,True)
def ax(ref,a,b,cx,cy,d=1.6,h=.8,p=10.16,w=2.4):
    pad(ref,1,a,cx-p/2,cy,d,h); pad(ref,2,b,cx+p/2,cy,d,h); parts[ref]=(cx-3.2,cy-w/2,cx+3.2,cy+w/2)
ax("D1","+5V","+5VB",CU,9.2,1.9,1.0,w=2.7)     # pin1 = katoda
ax("R3","VBAT","VSENSE",CU,12.6); ax("R4","VSENSE","GND",CU,15.6); ax("R5","STBY","GND",CU,18.6)
pad("C3",1,"VSENSE",CU-2.54-2,21.6,1.6,.8,'c'); pad("C3",2,"GND",CU+.54,21.6,1.6,.8); parts["C3"]=(CU-5,20.4,CU+1,22.8)
pad("C4",1,"+5VB",CU-4.5,25.2,1.6,.8); pad("C4",2,"GND",CU-2.5,25.2,1.6,.8); parts["C4"]=(CU-1.2,22.9,CU+5,27.6)
ax("R1","+5VB","LED1_A",TU,9.2); ax("R2","+3V3","LED2_A",TU,12.2)
pad("C1",1,"VBAT",TU+4.6,16.6,1.7,.8); pad("C1",2,"GND",TU+4.6,19.1,1.7,.8); parts["C1"]=(TU-8+2.2,14.7,TU+3.4,21)
pad("C2",1,"VBAT",TU+2.54,23.4,1.6,.8,'c'); pad("C2",2,"GND",TU-2.54,23.4,1.6,.8); parts["C2"]=(TU-2,22.2,TU+2,24.6)
for p in pads: p['x']=round(p['x']+DX,3)
parts={k:(a+DX,b,c+DX,d) for k,(a,b,c,d) in parts.items()}
CU+=DX; TU+=DX
holes=[(2.6+DX,9.0),(60.4+DX,9.0),(30.5+DX,26.5)]; HD=2.2; KEEP=2.1
width={"GND":1.4,"VBAT":1.4,"BAT+":1.8,"BAT_F":1.8,"MA1":.9,"MA2":.9,"MB1":.9,"MB2":.9,"+5V":.7,"+5VB":.7,"+3V3":.6}
CLR=.25; G=.125; VD,VH=.9,.4
NX,NY=int(BW/G)+1,int(BH/G)+1
X,Y=np.meshgrid(np.arange(NX)*G,np.arange(NY)*G,indexing='ij')
edge=np.minimum(np.minimum(X,BW-X),np.minimum(Y,BH-Y))
hole=np.min([np.hypot(X-a,Y-b) for a,b in holes],axis=0)
def dpad(p):
    if p['sh']=='r':
        q=np.hypot(np.maximum(abs(X-p['x'])-p['d']/2,0),np.maximum(abs(Y-p['y'])-p['d']/2,0)); return q
    return np.hypot(X-p['x'],Y-p['y'])-p['d']/2
def dseg(a,b,w):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy
    t=np.clip(((X-a[0])*dx+(Y-a[1])*dy)/L,0,1) if L else 0
    return np.hypot(X-a[0]-t*dx,Y-a[1]-t*dy)-w/2
nets=sorted({p['net'] for p in pads})
def route(order,seed):
    F={n:[np.full((NX,NY),99.),np.full((NX,NY),99.)] for n in nets}
    for p in pads:
        d=dpad(p)
        for l in(0,1): F[p['net']][l]=np.minimum(F[p['net']][l],d)
    H=np.min([np.hypot(X-p['x'],Y-p['y'])-p['h']/2 for p in pads],axis=0)
    tracks=[];vias=[]
    for n,only,w0 in order:
        ps=[p for p in pads if p['net']==n and (only is None or p['ref']+'.'+p['pin'] in only)]
        if len(ps)<2: continue
        oth=[np.min([F[m][l] for m in nets if m!=n],axis=0) for l in(0,1)]
        vok=(np.minimum(*oth)>=VD/2+CLR)&(edge>=VD/2+.4)&(hole>=KEEP+VD/2)&(H>=VH/2+.4)
        cell=lambda p:(round(p['x']/G),round(p['y']/G))
        tree={(*cell(ps[0]),l) for l in(0,1)}; rest=ps[1:]
        while rest:
            ok=None
            for w in ([w0] if w0<=.4 else [w0,max(.8*w0,.6),.6 if w0>.7 else .5]):
                free=[(oth[l]>=w/2+CLR)&(edge>=w/2+.4)&(hole>=KEEP+w/2) for l in(0,1)]
                goal={}
                for p in rest: goal[cell(p)]=p
                gx=[c[0] for c in goal]; gy=[c[1] for c in goal]
                def h(x,y): return min(max(abs(x-a),abs(y-b))+.414*min(abs(x-a),abs(y-b)) for a,b in goal)
                dist={s:0 for s in tree}; prev={}; q=[(h(s[0],s[1]),s) for s in tree]; heapq.heapify(q); done=set(); end=None
                while q:
                    f,s=heapq.heappop(q)
                    if s in done: continue
                    done.add(s); x,y,l=s
                    if (x,y) in goal: end=s;break
                    g=dist[s]; pd=prev.get(s)
                    for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                        a,b=x+dx,y+dy
                        if 0<=a<NX and 0<=b<NY and free[l][a,b]:
                            turn=0 if pd is None or (x-pd[0],y-pd[1])==(dx,dy) else .6
                            c=g+(1.414 if dx and dy else 1)*(1.25 if l else 1)+turn; t=(a,b,l)
                            if c<dist.get(t,1e9): dist[t]=c;prev[t]=s;heapq.heappush(q,(c+h(a,b),t))
                    if vok[x,y]:
                        t=(x,y,1-l); c=g+25
                        if c<dist.get(t,1e9): dist[t]=c;prev[t]=s;heapq.heappush(q,(c+h(x,y),t))
                if end: ok=w;break
            if not ok: return None,(n,only,w0)
            path=[end]
            while path[-1] in prev: path.append(prev[path[-1]])
            tree|=set(path); rest.remove(goal[end[:2]]); tree|={(*end[:2],0),(*end[:2],1)}
            i=0
            while i<len(path)-1:
                a=path[i]; b=path[i+1]
                if a[2]!=b[2]:
                    v=(a[0]*G,a[1]*G); vias.append((n,*v)); tree.add((a[0],a[1],0));tree.add((a[0],a[1],1))
                    d=np.hypot(X-v[0],Y-v[1])
                    for l in(0,1): F[n][l]=np.minimum(F[n][l],d-VD/2)
                    H=np.minimum(H,d-VH/2); i+=1; continue
                j=i+1; D=(b[0]-a[0],b[1]-a[1])
                while j<len(path)-1 and path[j+1][2]==a[2] and (path[j+1][0]-path[j][0],path[j+1][1]-path[j][1])==D: j+=1
                A=(a[0]*G,a[1]*G);B=(path[j][0]*G,path[j][1]*G)
                tracks.append((n,a[2],A,B,ok)); F[n][a[2]]=np.minimum(F[n][a[2]],dseg(A,B,ok)); i=j
            # ujung grid ke pusat pad tertutup oleh pad itu sendiri (selisih < G)
    return (tracks,vias,F),None
def pour_ok(F):
    """GND menyatu? label 8-tetangga pada dua lapis"""
    from collections import deque
    g=[]
    for l in(0,1):
        o=np.min([F[m][l] for m in nets if m!="GND"],axis=0)
        g.append((o>=.3)&(edge>=.4)&(hole>=HD/2+.4))
    # erosi: leher tembaga minimal ~0,25 mm
    e=[a&np.roll(a,1,0)&np.roll(a,-1,0)&np.roll(a,1,1)&np.roll(a,-1,1) for a in g]
    G0=[p for p in pads if p['net']=="GND"]
    near=lambda p,l:[(i,j,l) for i in range(max(0,round((p['x']-p['d']/2-.5)/G)),round((p['x']+p['d']/2+.5)/G)+1) for j in range(max(0,round((p['y']-p['d']/2-.5)/G)),round((p['y']+p['d']/2+.5)/G)+1) if i<NX and j<NY and e[l][i,j]]
    pc=[near(p,0)+near(p,1) for p in G0]; own={}
    for k,c in enumerate(pc):
        for t in c: own.setdefault(t,[]).append(k)
    seen=set(pc[0]);q=deque(pc[0]);got={0}
    while q:
        x,y,l=q.popleft()
        for k in own.get((x,y,l),()):
            if k not in got:
                got.add(k)
                for t in pc[k]:
                    if t not in seen: seen.add(t);q.append(t)
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            t=(x+dx,y+dy,l)
            if 0<=t[0]<NX and 0<=t[1]<NY and e[l][t[0],t[1]] and t not in seen: seen.add(t);q.append(t)
    return [G0[k] for k in range(len(G0)) if k not in got]
if __name__=="__main__":
    for a in pads:
        for b in pads:
            if a is not b and a['net']!=b['net']:
                assert math.hypot(a['x']-b['x'],a['y']-b['y'])-(a['d']+b['d'])/2>=.25,(a,b)
        for h in holes: assert math.hypot(a['x']-h[0],a['y']-h[1])-a['d']/2-1.1>=.35,(a,h)
    order=[("TAP1",["B1.1","B2.2"],1.5),("TAP2",["B2.1","B3.2"],1.5),("BAT+",["B3.1","F1.1"],1.5),("BAT_F",["F1.3","SW.1"],1.5),("BAT+",["F1.1","F1.2"],1.5),("BAT_F",["F1.3","F1.4"],1.5),("VBAT",["SW.2","C1.1","U2.VM"],1.4),("GND",["B1.2","U2.GND1","U2.GND2"],1.4),
      ("MA1",None,.9),("MA2",None,.9),("MB1",None,.9),("MB2",None,.9),("VBAT",["U2.VM","U3.IN+"],.8),("VBAT",["C1.1","C2.1"],.8),("VBAT",["U3.IN+","VOLT.1"],.5),("VBAT",["U3.IN+","R3.1"],.4),
      ("TAP1",["B2.2","BAL.2"],.5),("TAP2",["B3.2","BAL.3"],.5),("BAT+",["B3.1","BAL.4"],.5),
      ("GND",["B1.2","LED1.2","BAL.1"],.6),("GND",["R4.2","R5.2","C3.2","U2.GND"],.5),("PWMA",None,.35),("AIN2",None,.35),("AIN1",None,.35),("STBY",None,.35),("BIN1",None,.35),("BIN2",None,.35),("+5V",["U1.5V","D1.1"],.7),("+5VB",None,.6),
      ("LED2_K",None,.35),("VSENSE",None,.35),("LED1_A",None,.35),("LED2_A",None,.35),("PWMB",None,.35),("+3V3",None,.5)]
    have={n for n,_,_ in order}; assert {p['net'] for p in pads if not p['net'].startswith("NC")}==have
    sig=sorted(have)
    random.seed(4)
    for k in range(400):
        r,bad=route(order,k)
        if r:
            miss=pour_ok(r[2]); print(k,"OK vias",len(r[1]),"GND terputus:",[(p['ref'],p['pin']) for p in miss],flush=True)
            if not miss: break
            [order.insert(random.randrange(2,len(order)),order.pop(random.randrange(2,len(order)))) for _ in range(4)]; r=None
        else:
            print(k,"gagal",bad[0],flush=True); order.remove(bad); order.insert(random.randrange(0,8),bad)
    if not r: sys.exit("belum berhasil")
    pickle.dump((r[0],r[1]),open(sys.argv[1],"wb"))
    for n in sig: print(n,"panjang",round(sum(math.dist(t[2],t[3]) for t in r[0] if t[0]==n),1),"lebar",sorted({t[4] for t in r[0] if t[0]==n}))
