"""Ekspor skema + papan ke XML EAGLE 9 (dibaca Fusion Electronics)."""
import pickle,sys
from xml.sax.saxutils import quoteattr as q, escape
from pcb import pads,parts,holes,HD,BW,BH
tracks,vias=pickle.load(open('route.pkl','rb'))
import math
def clean(T):
    out=[]
    for n in {t[0] for t in T}:
        P=[p for p in pads if p['net']==n]; vv=[(v[1],v[2]) for v in vias if v[0]==n]; mine=[t for t in T if t[0]==n]; stub=set()
        g=lambda p:(round(p['x']/.125)*.125,round(p['y']/.125)*.125)
        for l in(0,1):
            L=[t for t in mine if t[1]==l]; W={}
            for t in L:
                for e in(t[2],t[3]): W[e]=max(W.get(e,0),t[4])
            pts=set(W)|set(vv)|{g(p) for p in P}
            for t in L:
                (x0,y0),(x1,y1)=t[2],t[3]; D=math.hypot(x1-x0,y1-y0)
                if D<1e-6: continue
                on=[]
                for q in pts:
                    k=((q[0]-x0)*(x1-x0)+(q[1]-y0)*(y1-y0))/D/D; d=abs((q[0]-x0)*(y1-y0)-(q[1]-y0)*(x1-x0))/D
                    if -1e-6<=k<=1+1e-6 and d<1e-6: on.append((k,q))
                on.sort(); on=[q for _,q in on]
                for q in on:
                    for p in P:
                        if g(p)==q and (p['x'],p['y'])!=q: stub.add((l,q,(p['x'],p['y']),t[4]))
                for a,b in zip(on,on[1:]):
                    if a!=b: out.append((n,l,a,b,t[4]))
        out+=[(n,l,a,b,w) for l,a,b,w in stub]
    S={}
    for n,l,a,b,w in out: k=(n,l,*sorted((a,b))); S[k]=max(S.get(k,0),w)
    return [(*k,w) for k,w in S.items()]
tracks=clean(tracks)
ren={"LED1":"J_LED1","LED2":"J_LED2","BAL":"J_BAL","VOLT":"J_VOLT","SW":"J_SW","M_A":"J_MKIRI","M_B":"J_MKANAN","B1":"J_SEL1","B2":"J_SEL2","B3":"J_SEL3"}
val={"U1":"ESP32-C3 SuperMini","U2":"TB6612FNG modul","U3":"Mini-360 (set 5,0 V)","R1":"1k","R2":"330","R3":"100k","R4":"22k","R5":"10k","C1":"100uF 25V","C2":"100nF","C3":"100nF","C4":"10uF 16V","D1":"1N5819","F1":"T3A 5x20 + 2 klip"}
for k in ("J_SEL1","J_SEL2","J_SEL3"): val[k]="Kabel Losi 1S"
for k in ("J_LED1","J_LED2","J_VOLT","J_SW","J_MKIRI","J_MKANAN"): val[k]="JST-XH 2P"
val["J_BAL"]="JST-XH 4P"
refs=[]; [refs.append(p['ref']) for p in pads if p['ref'] not in refs]
R=lambda r:ren.get(r,r); n3=lambda v:f"{v:.4f}".rstrip('0').rstrip('.') if '.' in f"{v:.4f}" else str(v)
N=lambda s:{"+5V":"+5V","+5VB":"+5V_BUCK"}.get(s,s)
layers=[(1,"Top",4),(16,"Bottom",1),(17,"Pads",2),(18,"Vias",2),(19,"Unrouted",6),(20,"Dimension",24),(21,"tPlace",7),(22,"bPlace",7),(23,"tOrigins",15),(24,"bOrigins",15),(25,"tNames",7),(26,"bNames",7),(27,"tValues",7),(28,"bValues",7),(29,"tStop",7),(30,"bStop",7),(31,"tCream",7),(32,"bCream",7),(39,"tKeepout",4),(40,"bKeepout",1),(41,"tRestrict",4),(42,"bRestrict",1),(43,"vRestrict",2),(44,"Drills",7),(45,"Holes",7),(46,"Milling",3),(48,"Document",7),(49,"Reference",7),(51,"tDocu",7),(52,"bDocu",7),(90,"Modules",5),(91,"Nets",2),(92,"Busses",1),(93,"Pins",2),(94,"Symbols",4),(95,"Names",7),(96,"Values",7),(97,"Info",7),(98,"Guide",6)]
def head(body,unit): return '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE eagle SYSTEM "eagle.dtd">\n<eagle version="9.6.2">\n<drawing>\n<settings><setting alwaysvectorfont="no"/><setting verticaltext="up"/></settings>\n'+unit+'\n<layers>'+"".join(f'<layer number="{a}" name="{b}" color="{c}" fill="1" visible="yes" active="yes"/>' for a,b,c in layers)+'</layers>\n'+body+'\n</drawing>\n</eagle>\n'
org={}; pk=[]
for r in refs:
    P=[p for p in pads if p['ref']==r]; ox=round((min(p['x'] for p in P)+max(p['x'] for p in P))/2,3); oy=round((min(p['y'] for p in P)+max(p['y'] for p in P))/2,3); org[r]=(ox,oy)
    x0,y0,x1,y1=[v-o for v,o in zip(parts[r],(ox,oy,ox,oy))]
    y1=min(y1,BH-.2-oy)
    L=21 if r not in("U1","U2") else 51
    b="".join(f'<wire x1="{n3(a)}" y1="{n3(b_)}" x2="{n3(c)}" y2="{n3(d)}" width="0.15" layer="{L}"/>' for a,b_,c,d in((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)))
    b+="".join(f'<pad name={q(p["pin"])} x="{n3(p["x"]-ox)}" y="{n3(p["y"]-oy)}" drill="{p["h"]}" diameter="{p["d"]}"{" shape=" + chr(34)+"square"+chr(34) if p["sh"]=="r" else ""}/>' for p in P)
    b+=f'<text x="{n3(x0)}" y="{n3(y1+.2)}" size="0.8" layer="25" ratio="15">&gt;NAME</text><text x="{n3(x0)}" y="{n3(y0-1)}" size="0.8" layer="27" ratio="15">&gt;VALUE</text>'
    pk.append(f'<package name="PK_{R(r)}">{b}</package>')
PK='<packages>'+"\n".join(pk)+'</packages>'
# ---- papan
sg=[]
nets=sorted({p['net'] for p in pads if not p['net'].startswith("NC")})
V=pickle.load(open("v.pkl","rb"))
for n in nets:
    b="".join(f'<contactref element="{R(p["ref"])}" pad={q(p["pin"])}/>' for p in pads if p['net']==n)
    b+="".join(f'<wire x1="{n3(t[2][0])}" y1="{n3(t[2][1])}" x2="{n3(t[3][0])}" y2="{n3(t[3][1])}" width="{t[4]}" layer="{1 if t[1]==0 else 16}"/>' for t in tracks if t[0]==n)
    b+="".join(f'<via x="{n3(v[1])}" y="{n3(v[2])}" extent="1-16" drill="{v[4]}" diameter="{v[3]}"/>' for v in V if v[0]==n)
    if n=="GND":
        for l in(1,16): b+=f'<polygon width="0.25" layer="{l}" isolate="0.3" thermals="yes">'+"".join(f'<vertex x="{n3(x)}" y="{n3(y)}"/>' for x,y in((.5,.5),(BW-.5,.5),(BW-.5,BH-.5),(.5,BH-.5)))+'</polygon>'
    sg.append(f'<signal name={q(N(n))}>{b}</signal>')
pl="".join(f'<wire x1="{a}" y1="{b}" x2="{c}" y2="{d}" width="0" layer="20"/>' for a,b,c,d in((0,0,BW,0),(BW,0,BW,BH),(BW,BH,0,BH),(0,BH,0,0)))+"".join(f'<hole x="{x}" y="{y}" drill="{HD}"/>' for x,y in holes)
el="".join(f'<element name="{R(r)}" library="sumo" package="PK_{R(r)}" value={q(val[R(r)])} x="{n3(org[r][0])}" y="{n3(org[r][1])}" smashed="yes"><attribute name="NAME" x="{n3(parts[r][0]+.25)}" y="{n3(min(parts[r][3],BH-.2)-1.0)}" size="0.8" layer="25" ratio="15"/></element>' for r in refs)
dr="".join(f'<param name="{a}" value="{b}"/>' for a,b in [("layerSetup","(1*16)"),("mtCopper","0.035mm 0.035mm"),("mtIsolate","1.5mm"),("mdWireWire","0.2mm"),("mdWirePad","0.2mm"),("mdWireVia","0.2mm"),("mdPadPad","0.2mm"),("mdPadVia","0.2mm"),("mdViaVia","0.2mm"),("mdCopperDimension","0.3mm"),("mdDrill","0.3mm"),("msWidth","0.2mm"),("msDrill","0.3mm"),("rvPadTop","0.25"),("rvPadBottom","0.25"),("rvViaOuter","0.25"),("rlMinPadTop","0.2mm"),("rlMaxPadTop","0.5mm"),("rlMinPadBottom","0.2mm"),("rlMaxPadBottom","0.5mm"),("rlMinViaOuter","0.2mm"),("rlMaxViaOuter","0.5mm"),("mvStopFrame","1"),("mlMinStopFrame","0.05mm"),("mlMaxStopFrame","0.05mm"),("mlViaStopLimit","2mm")])
cls='<classes><class number="0" name="default" width="0" drill="0"></class></classes>'
brd=head(f'<board>\n<plain>{pl}</plain>\n<libraries><library name="sumo">{PK}</library></libraries>\n<attributes/>\n<variantdefs/>\n{cls}\n<designrules name="sumo"><description language="en">2 lapis, jarak 0,2 mm</description>{dr}</designrules>\n<elements>{el}</elements>\n<signals>{chr(10).join(sg)}</signals>\n</board>','<grid distance="0.5" unitdist="mm" unit="mm" style="lines" multiple="1" display="no" altdistance="0.1" altunitdist="mm" altunit="mm"/>')
# ---- skema
G=2.54; sy=[];ds=[];pa=[];ins=[];seg={n:[] for n in nets}
pos={"J_SEL1":(4,60),"J_SEL2":(4,52),"J_SEL3":(4,44),"J_BAL":(4,34),"J_SW":(4,24),"U3":(30,56),"U1":(54,54),"U2":(86,54),"J_MKIRI":(114,58),"J_MKANAN":(114,50),"J_VOLT":(114,42),"J_LED1":(114,34),"J_LED2":(114,26),"D1":(30,44),"C4":(30,38),"C1":(30,32),"C2":(30,26),"F1":(16,24),"R3":(54,36),"R4":(54,30),"C3":(54,24),"R5":(86,36),"R1":(86,30),"R2":(86,24)}
for r in refs:
    k=R(r); P=[p for p in pads if p['ref']==r]
    if r in("U1","U2"): xm=org[r][0]; Lp=[p for p in P if p['x']<xm][::-1]; Rp=[p for p in P if p['x']>xm][::-1]; w=5
    elif len(P)==2 and k[0] in "RCD" : Lp,Rp,w=[P[0]],[P[1]],2
    else: Lp,Rp,w=[],P,3
    n=max(len(Lp),len(Rp)); h=(n+1)/2
    h=(n//2+1); X,Y=pos[k]
    b=f'<wire x1="{-w*G}" y1="{h*G}" x2="{w*G}" y2="{h*G}" width="0.254" layer="94"/><wire x1="{w*G}" y1="{h*G}" x2="{w*G}" y2="{(h-n-1)*G}" width="0.254" layer="94"/><wire x1="{w*G}" y1="{(h-n-1)*G}" x2="{-w*G}" y2="{(h-n-1)*G}" width="0.254" layer="94"/><wire x1="{-w*G}" y1="{(h-n-1)*G}" x2="{-w*G}" y2="{h*G}" width="0.254" layer="94"/>'
    b+=f'<text x="{-w*G}" y="{h*G+.6}" size="1.778" layer="95">&gt;NAME</text><text x="{-w*G}" y="{(h-n-1)*G-2.4}" size="1.778" layer="96">&gt;VALUE</text>'
    con=""
    vis="pad" if len(P)==2 and k[0] in "RCD" else "pin"
    for side,l in((-1,Lp),(1,Rp)):
        for i,p in enumerate(l):
            px,py=side*(w+1)*G,(h-1-i)*G
            b+=f'<pin name={q("P"+p["pin"] if p["pin"][0].isdigit() else p["pin"])} x="{n3(px)}" y="{n3(py)}" visible="{vis}" length="short" direction="pas"{" rot="+chr(34)+"R180"+chr(34) if side==1 else ""}/>'
            pn="P"+p["pin"] if p["pin"][0].isdigit() else p["pin"]; con+=f'<connect gate="G$1" pin={q(pn)} pad={q(p["pin"])}/>'
            if not p['net'].startswith("NC"):
                ax,ay=X*G+px,Y*G+py; ex=ax+side*2*G
                seg[p['net']].append(f'<segment><pinref part="{k}" gate="G$1" pin={q(pn)}/><wire x1="{n3(ax)}" y1="{n3(ay)}" x2="{n3(ex)}" y2="{n3(ay)}" width="0.1524" layer="91"/><label x="{n3(ex)}" y="{n3(ay)}" size="1.4" layer="95"{" rot="+chr(34)+"R180"+chr(34) if side==-1 else ""} xref="yes"/></segment>')
    sy.append(f'<symbol name="SY_{k}">{b}</symbol>')
    ds.append(f'<deviceset name="{k}" prefix="{k[0]}" uservalue="yes"><gates><gate name="G$1" symbol="SY_{k}" x="0" y="0"/></gates><devices><device name="" package="PK_{k}"><connects>{con}</connects><technologies><technology name=""/></technologies></device></devices></deviceset>')
    pa.append(f'<part name="{k}" library="sumo" deviceset="{k}" device="" value={q(val[k])}/>'); ins.append(f'<instance part="{k}" gate="G$1" x="{n3(X*G)}" y="{n3(Y*G)}" smashed="yes"><attribute name="NAME" x="{n3((X-w)*G)}" y="{n3((Y+h)*G+.6)}" size="1.778" layer="95"/><attribute name="VALUE" x="{n3((X-w)*G)}" y="{n3((Y+h-n-1)*G-2.4)}" size="1.778" layer="96"/></instance>')
tx='<text x="10" y="172" size="3.5" layer="97">PCB induk robot sumo 3S, revisi 4</text><text x="10" y="30" size="2" layer="97">3 sel 1S diseri di papan: SEL1- = GND, SEL3+ = BAT+. Isi daya lewat J_BAL dengan balance charger 3S. Setel U3 ke 5,0 V sebelum ESP32 dicolok.</text>'
sch=head(f'<schematic xreflabel="%F%N/%S.%C%R" xrefpart="/%S.%C%R">\n<libraries><library name="sumo">{PK}<symbols>{"".join(sy)}</symbols><devicesets>{"".join(ds)}</devicesets></library></libraries>\n<attributes/>\n<variantdefs/>\n{cls}\n<parts>{"".join(pa)}</parts>\n<sheets><sheet><plain>{tx}</plain><instances>{"".join(ins)}</instances><busses/><nets>{chr(10).join(f"<net name={q(N(n))} class={chr(34)}0{chr(34)}>{chr(10).join(seg[n])}</net>" for n in nets)}</nets></sheet></sheets>\n</schematic>','<grid distance="0.1" unitdist="inch" unit="inch" style="lines" multiple="1" display="no" altdistance="0.01" altunitdist="inch" altunit="inch"/>')
open(sys.argv[1]+'.brd','w',encoding='utf-8').write(brd); open(sys.argv[1]+'.sch','w',encoding='utf-8').write(sch)
import xml.etree.ElementTree as T
for e in('.brd','.sch'): T.parse(sys.argv[1]+e)
print("part",len(refs),"net",len(nets))
