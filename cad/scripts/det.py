# detail komponen (bukan untuk dicetak): TemporaryBRep + satu base feature per komponen. Satuan mm.
import adsk.core, adsk.fusion, math, json
_t=adsk.fusion.TemporaryBRepManager.get(); _P=adsk.core.Point3D.create; _V=adsk.core.Vector3D.create
UN,DI,IN_=adsk.fusion.BooleanTypes.UnionBooleanType,adsk.fusion.BooleanTypes.DifferenceBooleanType,adsk.fusion.BooleanTypes.IntersectionBooleanType
def bx(x0,x1,y0,y1,z0,z1,rot=0,ax='x'):
    c=_P((x0+x1)/20,(y0+y1)/20,(z0+z1)/20); a=math.radians(rot); u,v=_V(1,0,0),_V(0,1,0)
    if ax=='x' and rot: v=_V(0,math.cos(a),math.sin(a))
    if ax=='z' and rot: u,v=_V(math.cos(a),math.sin(a),0),_V(-math.sin(a),math.cos(a),0)
    return _t.createBox(adsk.core.OrientedBoundingBox3D.create(c,u,v,abs(x1-x0)/10,abs(y1-y0)/10,abs(z1-z0)/10))
def cy(p,q,r,r2=None): return _t.createCylinderOrCone(_P(*[k/10 for k in p]),r/10,_P(*[k/10 for k in q]),(r if r2 is None else r2)/10)
def sp(p,r): return _t.createSphere(_P(*[k/10 for k in p]),r/10)
def op(a,*bs,o=UN):
    for b in bs: _t.booleanOperation(a,b,o)
    return a
sub=lambda a,*b:op(a,*b,o=DI)
def hexa(x,y,z0,z1,af):
    h=bx(x-af/2,x+af/2,y-af,y+af,z0,z1)
    for r in(60,120): op(h,bx(x-af/2,x+af/2,y-af,y+af,z0,z1,r,'z'),o=IN_)
    return h
def screw(x,y,zh,up,L,rs,rh,hh,af):
    """zh = bidang bawah kepala; up=+1 kepala di atas, ulir ke bawah"""
    h=cy((x,y,zh),(x,y,zh+up*hh),rh); e=cy((x,y,zh+up*(hh-.25)),(x,y,zh+up*(hh+.01)),rh+.01,rh-.24)
    a,b=sorted((zh+up*hh*.4,zh+up*(hh+.1))); sub(h,hexa(x,y,a,b,af)); return op(h,cy((x,y,zh),(x,y,zh-up*L),rs))
def seg7(ch,y0,x0,h,w,z0,z1,t=1.05):
    S={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abfgcd'}[ch]; m=h/2; g=.15
    R={'a':(0,t,g,w-g),'d':(h-t,h,g,w-g),'g':(m-t/2,m+t/2,g,w-g),'f':(g,m-g,0,t),'b':(g,m-g,w-t,w),'e':(m+g,h-g,0,t),'c':(m+g,h-g,w-t,w)}
    return [bx(x0+R[s][0],x0+R[s][1],y0+R[s][2],y0+R[s][3],z0,z1) for s in S]
def build(R,mk,d,AY,AZ,ZP,ZD,ZT,J,wb,wt):
    """hasil: {nama komponen: [(body,warna)]}"""
    L={}
    add=lambda n,c,*b:L.setdefault(n,[]).extend((x,c) for x in b)
    zt=ZP+1.6; PX=lambda p:p-39.5; PY=lambda p:p+54.9
    P={}
    for p in J['pads']: P.setdefault(p['ref'],[]).append((PX(p['x']),PY(p['y']),p['net']))
    # motor
    for s,n in((-1,"kiri"),(1,"kanan")):
        N="Motor N20 "+n; sg=lambda a,b:(s*a,s*b) if s>0 else (s*b,s*a)
        B=lambda a,b,h,z:bx(*sg(a,b),AY-h,AY+h,AZ-z,AZ+z); C=lambda a,b,r,y=0,z=0:cy((s*a,AY+y,AZ+z),(s*b,AY+y,AZ+z),r)
        add(N,'putih',op(op(C(11.6,12.6,5.95),B(11.6,12.6,6,4.95),o=IN_),C(11,11.6,2.2)))
        for y in(-3.2,3.2): add(N,'kuning',B(11,11.6,.7,1.6) if 0 else bx(*sg(11,11.6),AY+y-.4,AY+y+.4,AZ-1.2,AZ+1.2))
        add(N,'baja',op(C(12.6,26,5.95),B(12.6,26,6,4.95),o=IN_))
        for a,b in((26,27),(30,31),(34,35)): add(N,'kuning',B(a,b,5.95,4.95))
        for y in(-4.5,4.5): add(N,'baja',C(27,30,.9,y,-3.4),C(31,34,.9,y,3.4))
        add(N,'kuning',C(27.6,29.6,3.4,1.5),C(31.6,33.4,3.8,-.8)); add(N,'baja',C(27,27.6,1.5),C(33.4,34,1.2))
        add(N,'baja',op(C(35,36.2,1.95),sub(C(36.2,45,1.5),bx(*sg(36.2,45.1),AY-2,AY+2,AZ+1.0,AZ+2))))
        T="Ban silikon "+n
        add(T,'ban',sub(op(C(18.5+.8,45.5-.8,19),cy((s*18.5,AY,AZ),(s*19.3,AY,AZ),18.2,19),cy((s*44.7,AY,AZ),(s*45.5,AY,AZ),19,18.2)),C(18,46,15.5)))
    # sel LiPo
    for n,x0,y0 in((1,-43,34.1),(2,3,34.1),(3,-20,42)):
        N=f"Sel 1S {n}"; m=y0+3.75
        add(N,'lipo',op(bx(x0,x0+40,y0+.9,y0+6.6,11,33),bx(x0+.9,x0+39.1,y0,y0+7.5,11,33)))
        add(N,'pita',bx(x0+.3,x0+39.7,y0+.2,y0+7.3,33,36)); add(N,'putih',bx(x0+8,x0+32,y0-.0,y0+.02,15,29))
    # papan
    add("PCB induk",'pcb',bx(PX(0),PX(78.6),PY(0),PY(29.5),zt-.02,zt),bx(PX(0),PX(78.6),PY(0),PY(29.5),ZP,ZP+.02)); z=sub(bx(PX(0),PX(78.6),PY(0),PY(29.5),ZP+.02,zt-.02),*[cy((PX(a),PY(b),ZP-1),(PX(a),PY(b),zt+1),1.1) for a,b in J['holes']]); add("PCB induk",'pcb',z)
    for p in J['pads']:
        x,y=PX(p['x']),PY(p['y']); add("PCB induk",'solder',cy((x,y,ZP),(x,y,ZP-.9),p['d']/2*.82,.45))
    for a,b in J['holes']: add("Sekrup M2 PCB",'sekrup',screw(PX(a),PY(b),zt,1,5.5,.78,1.9,1.4,1.5))
    # soket 1x8
    for r in("U1","U2"):
        xs=sorted({p[0] for p in P[r]})
        for x in xs:
            ys=sorted(p[1] for p in P[r] if p[0]==x); h=bx(x-1.25,x+1.25,ys[0]-1.27,ys[-1]+1.27,zt,zt+8.5)
            sub(h,*[bx(x-.4,x+.4,y-.4,y+.4,zt+5.5,zt+8.6) for y in ys]); add("Soket dan konektor",'hitam',h)
    # modul di atas soket
    zi,zm=zt+8.5,zt+11
    for r,N in(("U1","ESP32-C3"),("U2","TB6612")):
        for x in sorted({p[0] for p in P[r]}):
            ys=sorted(p[1] for p in P[r] if p[0]==x); add(N,'hitam',bx(x-1.25,x+1.25,ys[0]-1.2,ys[-1]+1.2,zi,zm))
            add(N,'emas',*[bx(x-.32,x+.32,y-.32,y+.32,zi-2.8,zi) for y in ys])
    cx,cyy=PX(27.6),PY(17.3); x0,x1,y0,y1=cx-9,cx+9,cyy-10.39,cyy+12.13
    xs=[p for p in P["U1"]]; add("ESP32-C3",'pcbhitam',sub(bx(x0,x1,y0+.01,y1,zm,zm+1),*[cy((p[0],p[1],zm-.1),(p[0],p[1],zm+1.1),.5) for p in xs]))
    add("ESP32-C3",'emas',*[sub(cy((p[0],p[1],zm+1),(p[0],p[1],zm+1.05),.85),cy((p[0],p[1],zm+.9),(p[0],p[1],zm+1.2),.5)) for p in xs]); add("ESP32-C3",'solder',*[cy((p[0],p[1],zm+.2),(p[0],p[1],zm+1.7),.5,.3) for p in xs])
    u=op(bx(cx-4.47+1.6,cx+4.47-1.6,y0,y0+7.3,zm+1,zm+4.2),bx(cx-4.47,cx+4.47,y0,y0+7.3,zm+2.6-.01,zm+2.61)) ; u=op(bx(cx-2.87,cx+2.87,y0,y0+7.3,zm+1,zm+4.2),cy((cx-2.87,y0,zm+2.6),(cx-2.87,y0+7.3,zm+2.6),1.6),cy((cx+2.87,y0,zm+2.6),(cx+2.87,y0+7.3,zm+2.6),1.6))
    sub(u,op(bx(cx-2.87,cx+2.87,y0-.1,y0+6,zm+1.3,zm+3.9),cy((cx-2.87,y0-.1,zm+2.6),(cx-2.87,y0+6,zm+2.6),1.3),cy((cx+2.87,y0-.1,zm+2.6),(cx+2.87,y0+6,zm+2.6),1.3)))
    add("ESP32-C3",'baja',u); add("ESP32-C3",'hitam',bx(cx-3.2,cx+3.2,y0+.8,y0+6,zm+2.25,zm+2.95))
    add("ESP32-C3",'ic',bx(cx-2.5,cx+2.5,cyy+.5,cyy+5.5,zm+1,zm+1.85,0)); add("ESP32-C3",'merahk',bx(cx-3.6,cx+3.6,cyy+9.6,cyy+11.4,zm+1,zm+2.1))
    add("ESP32-C3",'baja',bx(cx-1.6,cx+1.6,cyy+6.5,cyy+8.5,zm+1,zm+1.8))
    for o in(-4.6,4.6):
        add("ESP32-C3",'baja',bx(cx+o-1.5,cx+o+1.5,cyy-1.8,cyy+.2,zm+1,zm+2.2)); add("ESP32-C3",'putih',cy((cx+o,cyy-.8,zm+2.2),(cx+o,cyy-.8,zm+2.6),.6))
    for o in(-4.6,-3.4,3.4,4.6): add("ESP32-C3",'smd',bx(cx+o-.25,cx+o+.25,cyy+2,cyy+3,zm+1,zm+1.5))
    cx=PX(49.42); x0,x1,y0,y1=cx-10.16,cx+10.16,cyy-10.16,cyy+10.16; xs=P["U2"]
    add("TB6612",'pcbmerah',sub(bx(x0,x1,y0,y1,zm,zm+1.2),*[cy((p[0],p[1],zm-.1),(p[0],p[1],zm+1.3),.5) for p in xs]))
    add("TB6612",'emas',*[sub(cy((p[0],p[1],zm+1.2),(p[0],p[1],zm+1.25),.85),cy((p[0],p[1],zm+1),(p[0],p[1],zm+1.4),.5)) for p in xs]); add("TB6612",'solder',*[cy((p[0],p[1],zm+.3),(p[0],p[1],zm+1.9),.5,.3) for p in xs])
    add("TB6612",'ic',bx(cx-2.8,cx+2.8,cyy-4.2,cyy+4.2,zm+1.3,zm+2.5))
    for i in range(12):
        y=cyy-3.6+.65*i
        for s in(1,-1): a,b=sorted((cx+s*2.8,cx+s*3.8)); add("TB6612",'solder',bx(a,b,y-.11,y+.11,zm+1.21,zm+1.4))
    for o,v in((-4.6,7),(0,7.2),(4.2,7),(-2.6,-7)): add("TB6612",'kapas',bx(cx+o-.8,cx+o+.8,cyy+v-.45,cyy+v+.45,zm+1.2,zm+2))
    # Mini-360
    ps=P["U3"]; xa,xb,ya,yb=PX(.8),PX(11.8),PY(11.7),PY(28.7); zb=ZP+4.1; N="Step-down Mini-360"; xm,ym=(xa+xb)/2,(ya+yb)/2
    for p in ps: add(N,'hitam',bx(p[0]-1.25,p[0]+1.25,p[1]-1.0,p[1]+1.0,zt,zb)) ; add(N,'solder',cy((p[0],p[1],zb+1),(p[0],p[1],zb+1.7),.8,.35))
    add(N,'pcbbiru',bx(xa,xb,ya,yb,zb,zb+1)); add(N,'ic',op(bx(xm-2.9,xm+2.9,ym-1.2,ym+4.6,zb+1,zb+3.9),bx(xm-2.3,xm+2.3,ym-1.8,ym+5.2,zb+1,zb+3.9)),bx(xm-1.9,xm+1.9,ym-6.6,ym-2.9,zb+1,zb+2.5))
    add(N,'baja',cy((xm-3.8,ym-3.6,zb+1),(xm-3.8,ym-3.6,zb+2.2),1.2)); add(N,'kapas',bx(xm+2.7,xm+4.6,ym-4.6,ym-3.2,zb+1,zb+2.2),bx(xm+3.3,xm+4.8,ym+1,ym+2.8,zb+1,zb+2.2))
    # JST-XH
    for k,(a,b,c,e) in J['parts'].items():
        if k not in("LED1","BAL","LED2","SW","VOLT","M_A","M_B"): continue
        x0,x1,y0,y1=PX(a),PX(c),PY(b),PY(e); h=sub(bx(x0,x1,y0,y1,zt,zt+9.8),bx(x0+.9,x1-.9,y0+.9,y1-.9,zt+3,zt+10))
        if x1-x0<y1-y0 and k in("VOLT","M_A","M_B"): sub(h,*[bx(x1-1,x1+.1,(y0+y1)/2+o-.6,(y0+y1)/2+o+.6,zt+4.5,zt+10) for o in(-1.6,1.6)])
        else: sub(h,*[bx((x0+x1)/2+o-.6,(x0+x1)/2+o+.6,y0-.1,y0+1,zt+4.5,zt+10) for o in(-1.6,1.6)])
        add("Soket dan konektor",'xh',h); add("Soket dan konektor",'solder',*[bx(p[0]-.32,p[0]+.32,p[1]-.32,p[1]+.32,zt+2.9,zt+7.6) for p in P[k]])
    # sekring
    N="Sekring 5x20"; x=P["F1"][0][0]; zc=zt+5; y0,y1=PY(4.75),PY(24.75)
    add(N,'kaca',sub(cy((x,y0+5,zc),(x,y1-5,zc),2.5),cy((x,y0+5,zc),(x,y1-5,zc),2.0))); add(N,'solder',cy((x,y0+5,zc),(x,y1-5,zc),.15)); add(N,'nikel',cy((x,y0,zc),(x,y0+5,zc),2.6),cy((x,y1-5,zc),(x,y1,zc),2.6))
    for m in(y0+2.4,y1-2.4):
        c=op(sub(cy((x,m-2.4,zc),(x,m+2.4,zc),3.05),cy((x,m-3,zc),(x,m+3,zc),2.62),bx(x-1.7,x+1.7,m-3,m+3,zc,zc+4)),bx(x-2.6,x+2.6,m-2.4,m+2.4,zt,zt+.5),bx(x-3.0,x-2.62,m-2.4,m+2.4,zt,zc),bx(x+2.62,x+3.0,m-2.4,m+2.4,zt,zc))
        add(N,'nikel',c)
    # komponen pasif
    N="Komponen pasif"; rr=lambda k:[PX(J['parts'][k][0]),PY(J['parts'][k][1]),PX(J['parts'][k][2]),PY(J['parts'][k][3])]
    BD={'R1':('cokelat','hitam','merahk'),'R2':('oranye','oranye','cokelat'),'R3':('cokelat','hitam','kuningp'),'R4':('merahk','merahk','oranye'),'R5':('cokelat','hitam','oranye')}
    for k,b in list(BD.items())+[('D1',())]:
        x0,y0,x1,y1=rr(k); y=(y0+y1)/2; rd=(y1-y0)/2-.1; zc=zt+rd; pa,pb=sorted(p[0] for p in P[k])
        add(N,'solder',op(cy((pa,y,zc),(pb,y,zc),.28),cy((pa,y,zt),(pa,y,zc+.1),.28),cy((pb,y,zt),(pb,y,zc+.1),.28)))
        if b:
            add(N,'resistor',op(cy((x0+1.2,y,zc),(x1-1.2,y,zc),rd-.2),cy((x0,y,zc),(x0+1.4,y,zc),rd),cy((x1-1.4,y,zc),(x1,y,zc),rd)))
            for i,c in enumerate(b+('emas',)): q=x0+(.5,2,3.1,5.6)[i]; add(N,c,cy((q,y,zc),(q+.5,y,zc),rd+.03 if i in(0,3) else rd-.17))
        else: add(N,'ic',cy((x0,y,zc),(x1,y,zc),rd)); add(N,'baja',cy((x0+.6,y,zc),(x0+1.5,y,zc),rd+.03))
    for k in("C1","C4"):
        x0,y0,x1,y1=rr(k); y=(y0+y1)/2; rd=(y1-y0)/2-.02; zc=zt+rd; s=1 if P[k][0][0]>x1-1 else -1
        e0,e1=(x0,x1) if s>0 else (x1,x0)
        add(N,'elko',cy((e0+s*.6,y,zc),(e1,y,zc),rd)); add(N,'baja',cy((e0,y,zc),(e0+s*.6,y,zc),rd-.35)); add(N,'smd',bx(*sorted((e0+s*.8,e1-s*.4)),y-1,y+1,zc+rd-.05,zc+rd+.02))
        for p in P[k]: add(N,'solder',op(cy((e1,p[1],zc),(p[0],p[1],zc),.25),cy((p[0],p[1],zt),(p[0],p[1],zc+.1),.25)))
    for k in("C2","C3"):
        x0,y0,x1,y1=rr(k); m=(x0+x1)/2; y=(y0+y1)/2; add(N,'kapas',op(cy((m,y-1,zt+3.6),(m,y+1,zt+3.6),2.2)))
        for p in P[k]: add(N,'solder',op(cy((p[0],p[1],zt),(p[0],p[1],zt+2.2),.22),cy((p[0],p[1],zt+2.1),(m,p[1],zt+2.6),.22)))
    # saklar, voltmeter, LED, stiker
    N="Saklar KCD11"; add(N,'hitam',sub(op(bx(-42.6,-29.4,45,53.4,ZD-13,ZD),bx(-43.5,-28.5,44.2,54.2,ZD,ZD+1.6)),bx(-41.6,-30.4,45.7,52.7,ZD-5,ZD+3)))
    add(N,'emas',*[bx(v-.4,v+.4,47,51.4,ZD-18,ZD-13) for v in(-39,-33)])
    r=op(bx(-41.4,-35.9,45.9,52.5,ZD-4,ZD+2.0),bx(-36.1,-30.6,45.9,52.5,ZD-4,ZD+.6)); add(N,'saklar',r); add(N,'putih',bx(-39.4,-39.0,47.6,50.8,ZD+2,ZD+2.03))
    N="Voltmeter"; add(N,'hitam',sub(bx(32.2,41.8,45.2,67.2,ZD-7,ZD),bx(32.9,41.1,46,66.4,ZD-1.2,ZD+1))); add(N,'kacagelap',bx(32.9,41.1,46,66.4,ZD-1.2,ZD-.35))
    for i,ch in enumerate("124"): add(N,'nyala',*seg7(ch,48.4+5.7*i,33.9,6.2,4,ZD-.35,ZD-.25))
    add(N,'nyala',bx(39.5,40.2,58.5,59.2,ZD-.35,ZD-.25))
    for n,x in(("kanan",34),("kiri",-34)): add("LED 3 mm "+n,'led',op(cy((x,86.3,ZD-5),(x,86.3,ZD+.4),1.5),sp((x,86.3,ZD+.4),1.5),cy((x,86.3,ZD-4.6),(x,86.3,ZD-3.6),1.9))); add("LED 3 mm "+n,'solder',cy((x-1.0,86.3,ZD-8),(x-1.0,86.3,ZD-5),.25),cy((x+1.0,86.3,ZD-8),(x+1.0,86.3,ZD-5),.25))
    add("Stiker tim",'stiker',bx(-9.8,9.8,56.2,75.8,ZT-.4,ZT-.2))
    # baut dan insert
    for n,x in(("kanan",41.5),("kiri",-41.5)):
        add("Baut kap M3 "+n,'sekrup',screw(x,87,ZD-1.8,1,8,1.5,2.85,1.65,2)); add("Insert M3 kap "+n,'kuning',sub(cy((x,87,53.8),(x,87,58.8),1.98),cy((x,87,53),(x,87,59),1.5)))
    for n,x in(("kanan",6.7),("kiri",-6.7)):
        add("Baut motor M3 "+n,'sekrup',screw(x,83.5,5.6,-1,8,1.5,2.85,1.65,2))
        add("Insert motor M3 "+n,'kuning',sub(cy((x,83.5,8.5),(x,83.5,13.5),1.98),cy((x,83.5,8),(x,83.5,14),1.5)))
    for x,y in wb: add("Sekrup M2 wedge",'sekrup',screw(x,y,8,-1,10,.78,1.9,1.4,1.5))
    for x,y in wt: add("Sekrup M2 tutup timbal",'sekrup',screw(x,y,4.2,-1,5,.78,1.9,1.1,1.5))
    return L
