import os
D=globals().get('SUMO_DIR') or os.path.dirname(os.path.abspath(globals().get('__file__','.')))
exec(open(os.path.join(D,'lib.py'),encoding='utf-8').read())
ZD,ZT=62.5,65.5; ZL=ZD-3.5; AY,AZ=75.5,19; K=18/(ZT-15); OFF=4*math.hypot(18,ZT-15)/(ZT-15); ZP=43.5; RB=3; YB=92.5; YA=89.3; ZS=45
yp=lambda z:22+(z-15)*K
TS=.8                                   # tebal pelat
SC,SY=7.86,2.95; CH=2.5; KZ=9; KY=22+(KZ-15)*K; AF=22+(11-15)*K+OFF   # lipatan pelat lebih rendah: bilah landai
L1=math.hypot(KY,KZ); L2=math.hypot(18,ZT-15)
d1=(KY/L1,KZ/L1); n1=(KZ/L1,-KY/L1); d2=(18/L2,(ZT-15)/L2); n2=((ZT-15)/L2,-18/L2)
TG=1.0; TA=TS+TG                        # busa 1 mm
iy1=lambda z,t=TA:t*n1[0]+(z-t*n1[1])*KY/KZ
iy2=lambda z,t=TA:22+t*n2[0]+(z-15-t*n2[1])*K
_c=1+n1[0]*n2[0]+n1[1]*n2[1]; bd=lambda t:(KY+t*(n1[0]+n2[0])/_c,KZ+t*(n1[1]+n2[1])/_c); BD=bd(TA)
iz1=lambda y,t=TA:t*n1[1]+(y-t*n1[0])*KZ/KY
def fil(c,rad,pred,name,chain=False):
    import adsk
    col=adsk.core.ObjectCollection.create()
    for e in c.bRepBodies.item(0).edges:
        if e.geometry.objectType.endswith('Line3D'):
            p,q=e.startVertex.geometry,e.endVertex.geometry
            if pred([10*v for v in(p.x,p.y,p.z)],[10*v for v in(q.x,q.y,q.z)]): col.add(e)
    assert col.count,name
    i=c.features.filletFeatures.createInput(); i.addConstantRadiusEdgeSet(col,V(rad/10),chain); f=c.features.filletFeatures.add(i); f.name=name
    return col.count
eq=lambda a,b:abs(a-b)<.02
def put(c,bodies,name):
    b=c.features.baseFeatures.add(); b.name=name; b.startEdit()
    for q in bodies: c.bRepBodies.add(q,b)
    b.finishEdit()
def cutm(c,bodies,name):
    import adsk
    n=c.bRepBodies.count; put(c,bodies,name+" (alat)"); col=adsk.core.ObjectCollection.create()
    for i in range(n,c.bRepBodies.count): col.add(c.bRepBodies.item(i))
    i=c.features.combineFeatures.createInput(c.bRepBodies.item(0),col); i.operation=CUT; i.isKeepToolBodies=False; c.features.combineFeatures.add(i).name=name
def dpoly(r,h):
    w=math.sqrt(r*r-h*h);a0=math.atan2(h,w);a1=math.pi-a0;a2=a0+2*math.pi
    return [(AY+r*math.cos(a1+(a2-a1)*k/36),AZ+r*math.sin(a1+(a2-a1)*k/36)) for k in range(37)]
exec(open(D+r"\det.py",encoding="utf-8").read())
RR=18.8   # semua bagian di belakang poros berada di dalam lingkaran ini, jadi tidak pernah lebih rendah dari ban
RND=[(AY+RR*math.sin(math.radians(a)),AZ-RR*math.cos(math.radians(a))) for a in range(0,91,3)]+[(130,AZ),(130,-10),(AY,-10)]
def run(_c):
    import adsk,time
    O=open(D+r'\b.log','w',encoding='utf-8'); say=lambda *a:(O.write(' '.join(map(str,a))+'\n'),O.flush())
    app=adsk.core.Application.get(); app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    d=adsk.fusion.Design.cast(app.activeProduct); d.designType=adsk.fusion.DesignTypes.ParametricDesignType
    d.fusionUnitsManager.distanceDisplayUnits=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    root=d.rootComponent
    A=mk(root,"A Sasis")
    def tf(*a,**k):
        try: say("ok",a[3],fil(*a,**k))
        except Exception as e: say("GAGAL",a[3],str(e)[:200].replace(chr(10)," "))
    RZ=AZ+20.5
    def corner(c,z0,z1):
        for s in(1,-1):
            arc=[(s*(42.5+5*math.sin(t*math.pi/20)),YB-5+5*math.cos(t*math.pi/20)) for t in range(11)]
            ext(c,'z',z0,z1,[(s*42.5,YB+2),(s*50,YB+2),(s*50,YB-5)]+arc[::-1],CUT,"Sudut belakang R5")
    box(A,-H,H,AF,YA,3,11,NEW,"Alas 8")
    for s in(1,-1): ext(A,'x',*sx(s,43.5,47.5),[(AF,11),(yp(ZS)+OFF,ZS),(YA,ZS),(YA,11)],JOIN,"Dinding sisi 4")
    for s in(1,-1):
        ext(A,'x',*sx(s,13,47.5),[('c',AY,AZ,22)],JOIN,"Rumah roda R22")
        box(A,*sx(s,13,47.5),AY,YA,3,AZ+22,JOIN,"Blok ruang roda belakang")
        box(A,*sx(s,7.6,9.7),57,YA,11,38,JOIN,"Sekat rel dalam")
        ext(A,'z',32,ZP,[('c',s*28.9,63.9,2.3)],JOIN,"Tiang PCB depan")
        box(A,*sx(s,41.5,44),56,84,40,ZS,JOIN,"Kaki bibir"); box(A,*sx(s,41.5,43.3),56,84,40,48,JOIN,"Bibir penuntun kap")
    box(A,-3.3,1.3,79.1,YA,11,ZP-3,JOIN,"Sirip tiang PCB belakang"); ext(A,'z',11,ZP,[('c',-1,81.4,2.3)],JOIN,"Tiang PCB belakang")
    box(A,-14,14,50,51.5,11,19,JOIN,"Sekat baterai"); box(A,-22.8,-21.3,43.6,51.5,11,15,JOIN,"Penahan kiri sel 3")
    box(A,-60,60,20,120,-30,3,CUT,"Rata bawah"); box(A,-60,60,YA,120,-5,60,CUT,"Rata belakang")
    for s in(1,-1):
        ext(A,'x',*sx(s,16,60),[('c',AY,AZ,20.5)],CUT,"Ruang roda R20,5")
        box(A,*sx(s,16,60),AY,120,-5,RZ,CUT,"Belakang terbuka")
        ext(A,'x',*sx(s,13,47.5),[(AY-22,3),(AY-20.5,3),(AY-20.5,AZ),(AY-22,AZ)],JOIN,"Dinding depan roda")
        box(A,*sx(s,16,60),AY-20.5,AY,-5,AZ,CUT,"Bawah depan roda lurus")
        rc=[(AY-25.5+5*math.sin(math.radians(t)),8-5*math.cos(math.radians(t))) for t in range(0,91,6)]
        ext(A,'x',*sx(s,13,47.5),rc+[(AY-20.5,2),(AY-25.5,2)],CUT,"Bulat bawah depan roda R5")
    tf(A,3,lambda p,q:all(eq(abs(v[0]),16) and eq(v[2],RZ) for v in(p,q)),"Lengkung dalam ruang roda R3",True)
    tf(A,2.5,lambda p,q:all(eq(abs(v[0]),47.5) and eq(v[2],RZ) for v in(p,q)),"Lengkung tepi lubang roda R2,5",True)
    for s in(1,-1):
        box(A,*sx(s,9.8,13),AY-14.3,120,AZ-14.2,AZ+14.2,CUT,"Alur flensa modul")
        ext(A,'x',*sx(s,12,16.5),[('c',AY,AZ,11.7)],CUT,"Dudukan bulat modul"); box(A,*sx(s,12,16.5),AY,120,AZ-11.7,AZ+11.7,CUT,"Jalur tarik modul")
        box(A,*sx(s,7,10),AY-8,120,AZ-8,AZ+8,CUT,"Jendela kabel motor")
    ext(A,'z',ZP-5,ZP,[('c',x,63.9,.8) for x in(-28.9,28.9)],CUT,"Pilot M2 PCB depan"); ext(A,'z',32,ZP,[('c',-1,81.4,.8)],CUT,"Pilot M2 PCB belakang")
    corner(A,30,60)
    for s in(1,-1):   # telinga modul motor dan baut dari bawah
        box(A,*sx(s,3.2,9.9),80.3,120,7.3,14.2,CUT,"Alur telinga bawah"); box(A,*sx(s,3.2,9.9),80.3,120,23.8,30.7,CUT,"Alur telinga atas")
        ext(A,'z',2,8,[('c',s*6.7,83.5,1.7)],CUT,"Lubang baut motor M3"); ext(A,'z',-5,5.6,[('c',s*6.7,83.5,3)],CUT,"Benam kepala baut motor")
    box(A,-3.4,3.4,84.2,120,11,15.2,CUT,"Ruang lidah kap")
    ext(A,'x',-3.4,3.4,[(82.9+K*7,14.2),(82.9+K*34,41.2),(120,41.2),(120,14.2)],CUT,"Jalur angkat lidah")
    ext(A,'x',-3.4,3.4,[(84.2+.0,7.2),(86.45,7.2),(86.45+3.9*K,11.1),(84.2+3.9*K,11.1)],CUT,"Alur lidah miring")
    for s in(1,-1):   # tiang baut kap dari atas
        ext(A,'z',RZ,48,[('c',s*41.5,87,3.7)],JOIN,"Kaki tiang baut kap"); box(A,*sx(s,36,50),YA,95,RZ-1,48,CUT,"Rata kaki tiang")
        ext(A,'z',48,ZL-.2,[('c',s*41.5,87,3.7)],JOIN,"Tiang baut kap")
        ext(A,'x',*sx(s,41.5,43.3),[(74,48),(86,48),(86,57)],JOIN,"Rusuk tiang")
        box(A,*sx(s,30,39.9),80,84.7,43,60,CUT,"Bebas sudut PCB")
        ext(A,'z',50,60,[('c',s*41.5,87,2)],CUT,"Lubang insert M3 kap")
    wb=[(-36,29),(-12,29),(12,29),(36,29)]
    # kantong timbal, diisi dari bawah
    wt=[(-20,35.8),(20,35.8),(-20,50.2),(20,50.2),(0,76)]
    box(A,-9.7,9.7,53,67.5,11,31.2,JOIN,"Rumah timbal tengah")
    box(A,-39.5,39.5,32.5,53.3,0,5.2,CUT,"Dudukan tutup depan"); box(A,-8.9,8.9,53.3,79.8,0,5.2,CUT,"Dudukan tutup tengah")
    box(A,-38,38,34,52,5.2,9.6,CUT,"Kantong timbal depan"); box(A,-7.6,7.6,52,78.3,5.2,9.6,CUT,"Kantong timbal belakang"); box(A,-7.6,7.6,54.2,66.2,5.2,30,CUT,"Kantong timbal tengah")
    for x in(-20,20): box(A,x-1,x+1,33.5,52.5,5.2,9.8,JOIN,"Rusuk kantong")
    ext(A,'z',5.2,9.8,[('c',x,y,2.4) for x,y in wt],JOIN,"Dudukan baut tutup"); ext(A,'z',5.2,9.8,[('c',x,y,.8) for x,y in wt],CUT,"Pilot M2 tutup")
    ext(A,'z',3,11,[('c',x,y,1.1) for x,y in wb],CUT,"Lubang baut wedge"); ext(A,'z',3,8,[('c',x,y,2.1) for x,y in wb],CUT,"Benam kepala baut wedge")
    for s in(1,-1):   # aksen sisi, dalam 1 dari dinding 4
        for i in range(4):
            q=lambda z:yp(z)+OFF+5.2+4.4*i
            ext(A,'x',*sx(s,46.5,48),[(q(13),13),(q(38),38),(q(38)+2.2,38),(q(13)+2.2,13)],CUT,"Aksen sisi 1 mm")
    ext(A,'x',-16.5,16.5,RND,CUT,"Bulat bawah belakang R18,8")
    B=mk(root,"B Wedge")
    ext(B,'x',-H,H,[(iy1(0),0),BD,(iy2(11),11),(AF,11),(AF,3)],NEW,"Bilah")
    ext(B,'x',-43.2,43.2,[(AF,11),(33,11),(33,28),(yp(28)+OFF,28)],JOIN,"Blok penguat")
    ext(B,'x',-H,H,[(iy2(11),11),(iy2(ZT),ZT),(40+OFF,ZT),(AF,11)],JOIN,"Panel 2,2")
    for s in(1,-1): ext(B,'x',*sx(s,44.5,47.5),[(iy1(.6,TS),.6),bd(TS),(iy2(60,TS),60),(iy2(60),60),BD,(iy1(.6),.6)],JOIN,"Rel penahan pelat 1 mm")
    ext(B,'x',-26,30,[(yp(41)+OFF-.5,41),(yp(41)+OFF+.5,41),(yp(45)+OFF+3,45),(yp(57)+OFF+3,57),(yp(57)+OFF-.5,57)],JOIN,"Penguat panel 3")
    for s in(1,-1): ext(B,'y',20,60,[(s*28,ZT),(s*31,ZD),(s*50,ZD),(s*50,ZT+3),(s*28,ZT+3)],CUT,"Undakan panel"); ext(B,'y',20,60,[(s*(H-CH),ZD),(s*(H+.01),ZD-CH-.01),(s*(H+3),ZD-CH-.01),(s*(H+3),ZD+3),(s*(H-CH),ZD+3)],CUT,"Serong sudut")
    ext(B,'z',11,19,[('c',x,y,.8) for x,y in wb],CUT,"Pilot M2 wedge")
    S=mk(root,"H Pelat seng 0,8")
    ext(S,'x',-H,H,[(0,0),(KY,KZ),(40,ZT),(iy2(ZT,TS),ZT),bd(TS),(iy1(0,TS),0)],NEW,"Pelat tekuk 0,8")
    for s in(1,-1): ext(S,'y',20,60,[(s*28,ZT),(s*31,ZD),(s*50,ZD),(s*50,ZT+3),(s*28,ZT+3)],CUT,"Undakan pelat"); ext(S,'y',20,60,[(s*(H-CH),ZD),(s*(H+.01),ZD-CH-.01),(s*(H+3),ZD-CH-.01),(s*(H+3),ZD+3),(s*(H-CH),ZD+3)],CUT,"Serong sudut")
    E=mk(root,"E Tutup timbal")
    box(E,-39.3,39.3,32.7,53.1,3,5,NEW,"Pelat depan 2"); box(E,-8.7,8.7,53.1,79.6,3,5,JOIN,"Pelat tengah 2")
    ext(E,'z',2,6,[('c',x,y,1.15) for x,y in wt],CUT,"Lubang M2"); ext(E,'z',2,4.2,[('c',x,y,2.1) for x,y in wt],CUT,"Benam kepala M2")
    C=mk(root,"C Casing atas")
    ext(C,'y',36,YB,[(-H,ZL),(-H,ZD),(-31,ZD),(-28,ZT),(28,ZT),(31,ZD),(H,ZD),(H,ZL),(26.5,ZL),(26.5,ZT-3.5),(-26.5,ZT-3.5),(-26.5,ZL)],NEW,"Profil tutup 3,5")
    box(C,-27,27,YB-RB,YB,ZL,ZD,JOIN,"Bibir belakang")
    box(C,-H,H,YB-RB,YB,RZ,ZL+.5,JOIN,"Dinding belakang 3"); box(C,-16,16,YB-RB,YB,3,ZL,JOIN,"Penutup motor belakang")
    g=.2*math.hypot(18,ZT-15)/(ZT-15)
    ext(C,'x',-60,60,[(yp(50)+OFF+g,50),(yp(70)+OFF+g,70),(20,70),(20,50)],CUT,"Potong miring depan")
    for s in(1,-1): ext(C,'x',*sx(s,43.5,47.5),[(yp(ZS)+OFF+g,ZS+.1),(yp(ZL+.5)+OFF+g,ZL+.5),(YB,ZL+.5),(YB,ZS+.1)],JOIN,"Sisi kap")
    box(C,-44,-28.2,44,54.4,ZD,ZT+2,CUT,"Coakan bingkai saklar"); box(C,-42.75,-29.25,44.8,53.6,50,ZT+2,CUT,"Lubang saklar 13,5 x 8,8")
    box(C,32,42,45,67.4,50,ZT+2,CUT,"Jendela voltmeter 22,4 x 10")
    ext(C,'z',50,ZT+2,[('c',34,86.3,1.55),('c',-34,86.3,1.55)],CUT,"Lubang LED 3")
    cor=lambda p,q:eq(p[0],q[0]) and eq(abs(p[0]),47.5) and eq(p[1],YB) and eq(q[1],YB)
    for s in(1,-1):
        ext(C,'z',44,ZL,[('c',s*41.5,87,4)],CUT,"Ruang tiang"); box(C,*sx(s,42,45.5),77,87,44,ZL,CUT,"Jalur geser tiang")
        ext(C,'z',50,70,[('c',s*41.5,87,1.7)],CUT,"Lubang baut M3 kap"); ext(C,'z',ZD-1.8,70,[('c',s*41.5,87,3.1)],CUT,"Benam kepala baut kap")
    box(C,-2.8,2.8,85.9,YB-RB+.5,11.4,14.8,JOIN,"Lengan lidah kap")
    ext(C,'x',-2.8,2.8,[(84.5,7.5),(86.15,7.5),(86.15+4.1*K,11.6),(84.5+4.1*K,11.6)],JOIN,"Lidah miring")
    box(C,-10,10,56,76,ZT-.4,ZT+1,CUT,"Tempat stiker merah/biru 20 x 20")
    for s in(1,-1): box(C,*sx(s,17.5,31),86.6,YB-RB+.5,46,ZL+.5,JOIN,"Penebal dinding belakang")
    tf(C,5,cor,"Sudut belakang R5")
    try:
        co=adsk.core.ObjectCollection.create()
        for e in C.bRepBodies.item(0).edges:
            p,q=e.startVertex.geometry,e.endVertex.geometry
            if e.geometry.objectType.endswith('Line3D') and eq(abs(p.x*10),H) and eq(abs(q.x*10),H) and eq(p.z*10,ZD) and eq(q.z*10,ZD): co.add(e)
        ci=C.features.chamferFeatures.createInput2(); ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(co,V(CH/10),True); C.features.chamferFeatures.add(ci).name="Serong tepi atas"; say("ok serong",co.count)
    except Exception as e: say("GAGAL serong",str(e)[:200])
    for s in(1,-1):
        for i in range(4): y=56.2+4.2*i; ext(C,'z',55,70,[(s*12.5,y),(s*25,y+5),(s*25,y+7),(s*12.5,y+2)],CUT,"Kisi angin atas")
        ext(C,'x',*sx(s,46.9,48),[(yp(51.4)+OFF+4,51.4),(yp(52.6)+OFF+4,52.6),(84,52.6),(83,51.4)],CUT,"Garis sisi kap")
    ext(C,'z',ZT-.6,ZT+1,[(-26,51.4),(0,47.2),(26,51.4),(26,52.6),(0,48.4),(-26,52.6)],CUT,"Garis depan kap")
    for i in range(4): ext(C,'y',88,95,[(-11.5,42+4*i),(11.5,42+4*i),(12.5,44+4*i),(-12.5,44+4*i)],CUT,"Kisi angin belakang")
    tf(C,3,lambda p,q:all(eq(abs(v[0]),16) and eq(v[2],RZ) for v in(p,q)),"Lengkung sudut kap R3")
    tf(C,2,lambda p,q:all(eq(v[1],YB) and eq(v[2],RZ) for v in(p,q)),"Lengkung tepi kap R2",True)
    tf(C,2,lambda p,q:all(eq(v[1],YB) and eq(v[2],3) for v in(p,q)),"Lengkung bawah kap R2")
    ext(C,'x',-16.5,16.5,RND,CUT,"Bulat bawah belakang R18,8")
    for s in(1,-1): ext(C,'x',*sx(s,13,27),[(79.5,ZT-2.4),(83,ZT-2.4),(83,ZT),(92.5,ZT+15),(89,ZT+15),(79.5,ZT)],JOIN,"Sirip menyatu")
    for s in(1,-1):
        g_=[(s*20+2.6*math.cos(t*math.pi/12),ZT+(6.4 if t>12 else 10)+2.6*math.sin(t*math.pi/12)) for t in range(24)]
        ext(C,'y',77,96,g_,CUT,"Lubang sirip")
    fil(C,2.5,lambda p,q:all(eq(v[2],ZT) and 79.4<v[1]<83.1 and 12.9<abs(v[0])<27.1 for v in(p,q)) and abs(p[0]-q[0])>10,"Lengkung kaki sirip R2,5")
    fil(C,4,lambda p,q:all(eq(v[2],ZT+15) for v in(p,q)) and abs(p[1]-q[1])>2,"Sudut ujung sirip R4")
    for s,n in((-1,"kiri"),(1,"kanan")):
        F=mk(root,"F Velg "+n); c=lambda r:[('c',AY,AZ,r)]
        ext(F,'x',*sx(s,17,47),c(15.5),NEW,"Badan 31 x 30"); ext(F,'x',*sx(s,45.5,47),c(17.5),JOIN,"Bibir luar"); ext(F,'x',*sx(s,17,18.5),c(17.5),JOIN,"Bibir dalam")
        ext(F,'x',*sx(s,17,38),c(13),CUT,"Rongga 26 x 21")
        for t in(1,-1): ext(F,'x',*sx(s,38,47),[(AY-3,AZ+t*4.5),(AY+3,AZ+t*4.5),(AY+3,AZ+t*7),(AY-3,AZ+t*7)],CUT,"Slot mur M3")
        ext(F,'z',-5,45,[('c',s*42.5,AY,1.6)],CUT,"Lubang baut M3"); ext(F,'x',*sx(s,38,47),dpoly(1.6,1.1),CUT,"Lubang poros D 3")
        for k in(0,42,138,180,222,318):
            a=[math.radians(k-15+30*t/8) for t in range(9)]
            ext(F,'x',*sx(s,45.2,48),[(AY+13.2*math.cos(t),AZ+13.2*math.sin(t)) for t in a]+[(AY+8.6*math.cos(t),AZ+8.6*math.sin(t)) for t in a[::-1]],CUT,"Kantong jari-jari")
    for s,n in((-1,"kiri"),(1,"kanan")):
        M=mk(root,"D Dudukan motor "+n); box(M,*sx(s,9.9,12.9),AY-14,89.2,AZ-14,AZ+14,NEW,"Flensa 3")
        ext(M,'x',*sx(s,9.9,35),[('c',AY,AZ,11.5)],JOIN,"Selongsong R11,5")
        for a,b in((7.5,14),(24,30.5)):
            box(M,*sx(s,3.4,9.9),80.5,89.2,a,b,JOIN,"Telinga baut"); ext(M,'z',a-1,b+1,[('c',s*6.7,83.5,2)],CUT,"Lubang insert M3")
        ext(M,'x',*sx(s,9,36),[(AY-6.15,AZ-5.15),(AY+6.15,AZ-5.15),(AY+6.15,AZ+5.15),(AY-6.15,AZ+5.15)],CUT,"Lubang motor 12,3 x 10,3")
        ext(M,'x',*sx(s,26,36),[('c',AY,AZ+8.6,.8),('c',AY,AZ-8.6,.8)],CUT,"Pilot M2 tutup motor"); ext(M,'x',*sx(s,3,13),RND,CUT,"Bulat bawah belakang R18,8")
    for s,n in((-1,"kiri"),(1,"kanan")):
        G=mk(root,"G Penutup motor "+n); ext(G,'x',*sx(s,35,37.5),[('c',AY,AZ,11.5)],NEW,"Cakram 23 x 2,5")
        ext(G,'x',*sx(s,34,38),[('c',AY,AZ,2.5),('c',AY-4.5,AZ,.9),('c',AY+4.5,AZ,.9),('c',AY,AZ+8.6,1.1),('c',AY,AZ-8.6,1.1)],CUT,"Lubang poros dan baut")
        ext(G,'x',*sx(s,36.2,38),[('c',AY-4.5,AZ,1.6),('c',AY+4.5,AZ,1.6)],CUT,"Benam kepala M1,6"); ext(G,'x',*sx(s,36.2,38),[('c',AY,AZ+8.6,2),('c',AY,AZ-8.6,2)],CUT,"Benam kepala M2")
    # pembanding
    R=mk(root,"Komponen pembanding (jangan dicetak)")
    T=mk(R,"Busa double tape"); ext(T,'x',-44,44,[(iy1(1.5,TS),1.5),bd(TS),(iy2(60,TS),60),(iy2(60),60),bd(TA),(iy1(1.5),1.5)],NEW,"Busa 1 mm")
    z=mk(R,"Timbal lunak")
    for a in((-38,-22.4,34,52,5.2,9.6),(-17.6,17.6,34,52,5.2,9.6),(22.4,38,34,52,5.2,9.6),(-7.6,7.6,52,73.6,5.2,9.6)): box(z,*a,NEW if z.bRepBodies.count==0 else JOIN,"Isi")
    box(z,-7.6,7.6,54.2,66.2,9.6,30,JOIN,"Isi tengah")
    # warna
    lib=[l for l in app.materialLibraries if l.name=="Fusion Appearance Library"][0]
    ap={}
    def lb(k,n): ap[k]=lib.appearances.itemByName(n); assert ap[k],n
    def col(k,*c,src="Plastic - Matte (Black)"):
        a=d.appearances.addByCopy(lib.appearances.itemByName(src),"SM "+k)
        for p in a.appearanceProperties:
            if p.objectType.endswith("ColorProperty") and p.id in("opaque_albedo","metal_f0","transparent_color"): p.value=adsk.core.Color.create(*c,255)
        ap[k]=a
    gp="Plastic - Glossy (Black)"
    for k,n in(("baja","Steel - Satin"),("pelat","Stainless Steel - Satin"),("kuning","Brass - Matte"),("emas","Gold - Polished"),("nikel","Nickel - Polished"),("solder","Nickel - Satin"),("timbal","Lead - Satin"),("kaca","Glass (Clear)"),("nyala","LED (Red)"),("led","Plastic - Translucent Glossy (Red)"),("sekrup","Chrome - Black"),("hitam","Plastic - Matte (Black)")): lb(k,n)
    for k,c,q in(("kap",(40,43,48),0),("sasis",(84,90,99),0),("dudukan",(178,34,38),0),("velg",(225,227,228),0),("ban",(176,28,32),0),("putih",(238,238,234),0),("xh",(240,238,228),0),("pcb",(16,84,52),1),("pcbhitam",(18,20,24),0),("pcbmerah",(150,20,26),0),("pcbbiru",(18,52,120),1),("ic",(22,22,24),0),("smd",(196,190,178),0),("kapas",(186,140,86),0),("lipo",(70,112,168),1),("pita",(222,172,40),1),("elko",(24,34,66),1),("resistor",(206,182,140),1),("cokelat",(92,52,26),0),("merahk",(190,30,30),0),("oranye",(226,110,24),0),("kuningp",(232,200,40),0),("saklar",(196,24,28),1),("kacagelap",(34,8,10),1),("stiker",(200,26,34),0),("busa",(232,230,220),0)): col(k,*c,src=gp if q else "Plastic - Matte (Black)")
    J=json.load(open(D+r'\pcb.json'))
    for n,L_ in build(R,mk,d,AY,AZ,ZP,ZD,ZT,J,wb,wt).items():
        c=mk(R,n); bf=c.features.baseFeatures.add(); bf.startEdit(); bs=[(c.bRepBodies.add(q,bf),k) for q,k in L_]; bf.finishEdit()
        assert c.bRepBodies.count==len(L_),(n,c.bRepBodies.count,len(L_))
        for i,(q,k) in enumerate(L_): c.bRepBodies.item(i).appearance=ap[k]
    mp={"A ":"sasis","B ":"kap","C ":"kap","E ":"sasis","F ":"velg","G ":"dudukan","H ":"pelat","D ":"dudukan","Busa":"busa","Timbal":"timbal"}
    for c in d.allComponents:
        for m,a in mp.items():
            if c.name.startswith(m):
                for x in c.bRepBodies: x.appearance=ap[a]
    try:
        pc=[c for c in d.allComponents if c.name=="PCB induk"][0]; b0=pc.bRepBodies.item(0)
        for fn,z in(("dt.png",ZP+1.6),("db.png",ZP)):
            b0=pc.bRepBodies.item(0 if z>ZP+1 else 1)
            f=[f for f in b0.faces if f.geometry.objectType.endswith("Plane") and abs(f.boundingBox.minPoint.z*10-z)<.01 and abs(f.boundingBox.maxPoint.z*10-z)<.01][0]
            p=P3(-.02,(54.9+14.75)/10,z/10); di=pc.decals.createInput(D+"\\"+fn,[f],p); say("decal",fn,[round(v,3) for v in di.transform.asArray()])
            up=z>ZP+1; m=adsk.core.Matrix3D.create(); k=1 if up else -1
            m.setWithCoordinateSystem(p,adsk.core.Vector3D.create(k*SC,0,0),adsk.core.Vector3D.create(0,SY,0),adsk.core.Vector3D.create(0,0,k)); di.transform=m; dd=pc.decals.add(di); say("  jadi",[round(v,3) for v in dd.transform.asArray()])
    except Exception as e: say("GAGAL decal",str(e)[:300])
    # laporan
    tot=0
    for o in root.occurrences:
        c=o.component
        if c.name.startswith("Komponen"): continue
        g_=sum(x.volume for x in c.bRepBodies)*(7.85 if c.name[0]=="H" else 1.04); tot+=g_*(c.name[0]!="H"); bb=o.boundingBox; pc=c.bRepBodies.item(0).physicalProperties.centerOfMass
        say(c.name,"badan",c.bRepBodies.count,round(g_,1),"g; pusat y",round(pc.y*10,1),"z",round(pc.z*10,1),[round(v*10,1) for v in(bb.minPoint.x,bb.minPoint.y,bb.minPoint.z,bb.maxPoint.x,bb.maxPoint.y,bb.maxPoint.z)])
    bb=root.boundingBox; say("ABS",round(tot,1),"robot",[round(v*10,1) for v in(bb.minPoint.x,bb.minPoint.y,bb.minPoint.z,bb.maxPoint.x,bb.maxPoint.y,bb.maxPoint.z)])
    say("masalah",d.timeline.count,[(t.name,t.errorOrWarningMessage) for t in d.timeline if t.healthState!=0])
    occ=[o for o in root.allOccurrences if o.component.bRepBodies.count]; cc=adsk.core.ObjectCollection.create()
    for o in occ: cc.add(o)
    res=d.analyzeInterference(d.createInterferenceInput(cc)); say("benturan",res.count,"dari",len(occ))
    for r in res: say("  ",r.entityOne.parentComponent.name,"x",r.entityTwo.parentComponent.name,round(r.interferenceBody.volume*1000,2),"mm3")
    mm=app.measureManager
    def jar(a,b):
        fa=[o for o in occ if o.component.name.startswith(a)]; fb=[o for o in occ if o.component.name.startswith(b)]
        say(f"jarak {a} - {b}: {10*min(mm.measureMinimumDistance(x,y).value for p in fa for x in p.bRepBodies for r in fb for y in r.bRepBodies):.2f}")
    for a,b in(("Ban","A "),("Ban","C "),("F ","A "),("F ","C "),("F ","G "),("F ","D "),("D ","A "),("D ","C "),("C ","A "),("C ","B "),("Sel","A "),("Sel","B "),("Sel","PCB"),("PCB","Saklar"),("ESP","C "),("Soket","Voltmeter"),("Saklar","A "),("Saklar","B "),("Voltmeter","A "),("Soket","A "),("Soket","B "),("H ","B "),("Busa","B "),("Baut","PCB"),("Baut","Step"),("Baut","Motor"),("Baut","Ban"),("PCB","A "),("Step","A "),("Sekring","Volt"),("Sekring","C "),("Sekring","A "),("PCB","Baut"),("E ","A "),("Timbal","Motor"),("Timbal","Sel")): jar(a,b)
    # berat dan titik berat
    mas={"Sel":13,"Motor":10,"PCB":10,"ESP":3,"TB":2.5,"Soket":8,"Step":1.5,"Saklar":5,"Volt":4,"Sekring":2.5,"LED":.3,"Stiker":.1,"Komponen pasif":2,"Insert":.25,"Sekrup":1.0}; rho={"Ban":1.15,"Baut":7.85,"Timbal":11.34*.88,"Busa":.3,"H ":7.85}
    for tanpa in(True,False):
        W_=[(10.,60.,30.)]
        for o in occ:
            n=o.component.name
            if tanpa and n.startswith("Timbal"): continue
            v=sum(x.volume for x in o.bRepBodies); cy=sum(x.volume*x.physicalProperties.centerOfMass.y for x in o.bRepBodies)/v*10; cz=sum(x.volume*x.physicalProperties.centerOfMass.z for x in o.bRepBodies)/v*10
            w=next((m for k,m in mas.items() if n.startswith(k)),None)
            if w is None: w=v*next((m for k,m in rho.items() if n.startswith(k)),1.04)
            W_.append((w,cy,cz))
            if n.startswith("Timbal"): say("timbal",round(w,1),"g pada isi 88%, volume",round(v,2),"cm3")
        w=sum(q[0] for q in W_); cy=sum(q[0]*q[1] for q in W_)/w; cz=sum(q[0]*q[2] for q in W_)/w
        say("TOTAL","tanpa timbal" if tanpa else "dengan timbal",round(w),"g; titik berat y",round(cy,1),"z",round(cz,1),"; beban roda",round(w*cy/AY),"g",round(100*cy/AY),"%")
    # simulasi lepas
    t=adsk.fusion.TemporaryBRepManager.get(); VV=adsk.core.Vector3D.create
    def grp(*n): return [(o.component.name,t.copy(b)) for o in occ if o.component.name.startswith(n) for b in o.bRepBodies]
    def lepas(nm,mv,st,dr,steps):
        hit={}
        if isinstance(dr,list):   # lintasan berbelok: titik (y,z)
            T=[]; a=(0,0)
            for b in dr:
                n=max(1,math.ceil(math.hypot(b[0]-a[0],b[1]-a[1])/.5)); T+=[(0,a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(1,n+1)]; a=b
        else: T=[tuple(v*k for v in dr) for k in steps]
        for dd in T:
            k=tuple(round(v,1) for v in dd)
            for n,b in mv:
                q=t.copy(b); m=adsk.core.Matrix3D.create(); m.translation=VV(*[v/10 for v in dd]); t.transform(q,m); bb_=q.boundingBox
                for n2,w in st:
                    if not bb_.intersects(w.boundingBox): continue
                    z_=t.copy(q)
                    try: t.booleanOperation(z_,w,adsk.fusion.BooleanTypes.IntersectionBooleanType); vol=z_.volume*1000
                    except Exception: vol=0
                    if vol>.01: hit.setdefault((n,n2),[]).append((k,round(vol,2)))
        say("LEPAS",nm,"bebas" if not hit else {str(k):v[:3] for k,v in hit.items()})
    diam=("A ","B ","H ","Sel","PCB","ESP","TB","Soket","Step","Sekring","E ","Timbal","Komponen pasif","Insert M3","Sekrup")
    lepas("kap atas",grp("C ","Saklar","Volt","LED","Stiker"),grp(*diam,"D ","F ","Ban","Motor","G "),(0,K,1),[.5]+list(range(1,31))+[34,38,42,46,50,55,60,70])
    for n in("kiri","kanan"):
        mod=grp(*[x+n for x in("D Dudukan motor ","F Velg ","G Penutup motor ","Motor N20 ","Ban silikon ")])
        lepas("modul "+n,mod,grp(*diam),(0,1,0),[.5,1,2,3,5,8,12,16,20,25,30,36,42,50])
    lepas("KUNCI kap ditarik ke belakang (harus tertahan)",grp("C "),grp("A "),(0,1,0),[1,2])
    lepas("KUNCI kap ditarik lurus ke atas (harus tertahan)",grp("C "),grp("A ","B "),(0,0,1),[3,5])
    W=("A ","B ","H ","PCB","Soket","ESP","TB","Step","Sekring")
    lepas("sel 3",grp("Sel 1S 3"),grp(*W,"Sel 1S 1","Sel 1S 2"),[(0,9.5),(2.7,9.5),(2.7,60)],0)
    lepas("sel 1",grp("Sel 1S 1"),grp(*W,"Sel 1S 2"),[(1.7,0),(1.7,4.5),(8.2,4.5),(8.2,9),(10.2,9.5),(10.2,60)],0)
    lepas("sel 2",grp("Sel 1S 2"),grp(*W),[(1.7,0),(1.7,4.5),(8.2,4.5),(8.2,9),(10.2,9.5),(10.2,60)],0)
    em=d.exportManager
    for o in root.occurrences:
        c=o.component
        if c.name.startswith(("Komponen","H ")): continue
        s=em.createSTLExportOptions(c.bRepBodies.item(0),D+'\\stl\\'+c.name.replace(' ','-')+'.stl'); s.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; s.isBinaryFormat=True; s.sendToPrintUtility=False; em.execute(s)
    say(em.execute(em.createSTEPExportOptions(D+r'\sumo.step',root)),em.execute(em.createFusionArchiveExportOptions(D+r'\sumo.f3d',root)))
    vp=app.activeViewport; vp.visualStyle=adsk.core.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle
    def shot(n,e,hide=(),only=None):
        for o in root.occurrences: o.isLightBulbOn=not o.component.name.startswith(tuple(hide)) if hide else True
        cam=vp.camera; cam.isSmoothTransition=False; cam.cameraType=adsk.core.CameraTypes.OrthographicCameraType
        t=P3(0,4.75,3.3); cam.target=t; cam.eye=P3(t.x+e[0],t.y+e[1],t.z+e[2]); cam.upVector=adsk.core.Vector3D.create(0,1,0) if e[0]==e[1]==0 else adsk.core.Vector3D.create(0,0,1); cam.isFitView=True
        vp.camera=cam; vp.refresh(); adsk.doEvents(); time.sleep(.4); adsk.doEvents(); vp.refresh(); vp.saveAsImageFile(D+'\\'+n+'.png',1400,1000)
    shot("v2",(-32,38,24)); shot("v5",(-18,24,-36)); shot("v6",(-12,16,-40),("E ",)); shot("v4",(-30,40,30),("C ",))
    for o in root.occurrences: o.isLightBulbOn=True
    def geser(nm,*v):
        for o in root.allOccurrences:
            if o.component.name in nm or any(o.component.name.startswith(x) for x in nm if x.endswith("*") for x in [x[:-1]]):
                m=o.transform2; m.translation=VV(*[q/10 for q in v]); o.transform2=m
    geser(["C Casing atas","Saklar KCD11","Voltmeter","LED 3 mm kanan","LED 3 mm kiri","Stiker tim"],0,20,50); geser([x+"kiri" for x in("D Dudukan motor ","F Velg ","G Penutup motor ","Motor N20 ","Ban silikon ")],0,48,0)
    geser(["Baut kap M3 kanan","Baut kap M3 kiri"],0,20,72); geser(["Baut motor M3 kanan","Baut motor M3 kiri"],0,0,-30); geser(["E Tutup timbal"],0,0,-42); geser(["Timbal lunak"],0,0,-26); geser(["H Pelat seng 0,8"],0,-30,12); geser(["Busa double tape"],0,-15,6)
    adsk.doEvents(); shot("v3",(-34,40,24)); d.snapshots.revertPendingSnapshot(); adsk.doEvents()
    shot("v1",(-30,-40,28)); say("posisi akhir",[round(v*10,1) for v in(root.boundingBox.minPoint.y,root.boundingBox.maxPoint.y,root.boundingBox.maxPoint.z)]); O.close()
