import sys,base64,io
from PIL import Image
from pcb import pads,parts,holes,BW,BH
Image.MAX_IMAGE_PIXELS=None
def img(f):
    i=Image.open(f); i=i.resize((1890,round(i.height*1890/i.width)),Image.LANCZOS); b=io.BytesIO(); i.save(b,'PNG'); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
K=13; ox,oy=110,90
P=lambda u,v:(ox+u*K,oy+(BH-v)*K)
def t(x,y,s,c='d',a='middle',rot=0): return f'<text class="{c}" x="{x:.1f}" y="{y:.1f}" text-anchor="{a}"'+(f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else '')+f'>{s}</text>'
def ln(a,b,c='e'): return f'<line class="{c}" x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>'
def bx(x0,y0,x1,y1,c): a,b=P(x0,y1),P(x1,y0); return f'<rect class="{c}" x="{a[0]:.1f}" y="{a[1]:.1f}" width="{b[0]-a[0]:.1f}" height="{b[1]-a[1]:.1f}" rx="2"/>'
g=[bx(0,0,BW,BH,'pcb')]
for h in holes: q=P(*h); g.append(f'<circle class="hole" cx="{q[0]}" cy="{q[1]}" r="{1.1*K}"/>')
nm={"B1":"Sel 1","B2":"Sel 2","B3":"Sel 3","BAL":"Balance 3S","LED1":"LED 1","LED2":"LED 2","VOLT":"Voltmeter","SW":"Saklar","M_A":"Motor kiri","M_B":"Motor kanan"}
for k,n in nm.items():
    x0,y0,x1,y1=parts[k]; g.append(bx(x0,max(y0,0),x1,y1,'bat' if k in('B1','B2','B3') else 'jst'))
    for p in pads:
        if p['ref']==k: q=P(p['x'],p['y']); g.append(f'<circle class="pin" cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="5"/>')
    if k in('B1','B2','B3'): g.append(t(P((x0+x1)/2,0)[0],P(0,.55)[1]+3,n,'s')); [g.append(t(P(x0+.35,0)[0],P(0,v)[1]+4,z,'sb')) for v,z in((1.9,'+'),(5.0,'−'))]
    elif x1-x0>y1-y0: g.append(t(P((x0+x1)/2,0)[0],P(0,max(y0,0)+.6)[1],n,'s'))
    else: q=P(x1-.75,(y0+y1)/2); g.append(t(q[0],q[1],n,'s',rot=-90))
g.append(bx(*parts["F1"],'jst')); a_,b_=P(72.1,24.75),P(77.1,4.75); g.append(f'<rect x="{a_[0]}" y="{a_[1]}" width="{b_[0]-a_[0]}" height="{b_[1]-a_[1]}" rx="6" fill="#dfeaf2" stroke="#555"/>'); q=P(74.6,14.75); g.append(t(q[0]+4,q[1],'F1 Sekring 3 A, 5×20','sb',rot=-90))
for p in pads:
    if p['ref']=='F1': q=P(p['x'],p['y']); g.append(f'<circle class="pin" cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="6"/>')
g.append(bx(*parts["U3"],'mod')); q=P(6.3,20.2); g.append(t(q[0],q[1],'Step-down Mini-360','w',rot=-90))
for p in pads:
    if p['ref']=='U3': q=P(p['x'],p['y']); g.append(f'<circle class="pin" cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="6"/>'); L=p['x']<6; g.append(t(q[0]+(10 if L else -10),q[1]+4,p['pin'].replace('-','−'),'w','start' if L else 'end'))
def mod(ref,title,c):
    x0,y0,x1,y1=parts[ref]; g.append(bx(x0,y0,x1,y1,c)); cx=(x0+x1)/2
    for p in pads:
        if p['ref']==ref:
            q=P(p['x'],p['y']); L=p['x']<cx; g.append(f'<circle class="pin" cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="5"/>'); g.append(t(q[0]+(11 if L else -11),q[1]+4,p['pin'].rstrip('12') if p['pin'].startswith('GND') else p['pin'],'w','start' if L else 'end'))
    q=P(cx,17.3); g.append(t(q[0],q[1],title,'wb'))
mod("U1","ESP32-C3",'m1'); q=P(27.6,15.6); g.append(t(q[0],q[1],'SuperMini','w')); mod("U2","TB6612FNG",'m2')
g.append(bx(27.6-4.5,5.3,27.6+4.5,12.6,'usb')); q=P(27.6,8.6); g.append(t(q[0],q[1],'USB-C','sb'))
g.append(bx(24.6,26.6,30.6,28.6,'ant')); q=P(27.6,27.2); g.append(t(q[0],q[1],'antena','s'))
def dh(a,b,v,s,vv=0):
    A,B=P(a,0),P(b,0); y=v; return ln((A[0],P(0,vv)[1]),(A[0],y+5))+ln((B[0],P(0,0)[1]),(B[0],y+5))+f'<line class="m" x1="{A[0]}" y1="{y}" x2="{B[0]}" y2="{y}"/>'+t((A[0]+B[0])/2,y-5,s)
def dv(a,b,x,s,u):
    A,B=P(0,a)[1],P(0,b)[1]; e=P(u,0)[0]; return ln((P(0,0)[0] if x<ox else P(BW,0)[0],A),(x,A))+ln((e,B),(x,B))+f'<line class="m" x1="{x}" y1="{A}" x2="{x}" y2="{B}"/>'+t(x-6,(A+B)/2,s,rot=-90)
yb=oy+BH*K
g+=[dh(0,BW,yb+78,"78,6"),dh(0,68.4,yb+52,"68,4",9),dh(0,10.6,yb+26,"10,6",9),dv(0,BH,ox-62,"29,5",0),dv(0,9,ox-28,"9",10.6),dv(0,26.5,ox+BW*K+40,"26,5",38.5)]
A,B=P(0,0)[0],P(38.5,0)[0]; g.append(ln((A,oy),(A,oy-34))+ln((B,P(0,26.5)[1]),(B,oy-34))+f'<line class="m" x1="{A}" y1="{oy-30}" x2="{B}" y2="{oy-30}"/>'+t((A+B)/2,oy-36,"38,5"))
g.append(t(ox+BW*K/2,yb+112,"▼ DEPAN ROBOT",'h'))
# ---------------- skema
s=[]
def block(x,y,w,title,L,R,sub=""):
    n=max(len(L),len(R)); h=n*24+44
    s.append(f'<rect class="blk" x="{x}" y="{y}" width="{w}" height="{h}"/>'+t(x+w/2,y+18,title,'h')+(t(x+w/2,y+33,sub,'d') if sub else ''))
    for side,l in((0,L),(1,R)):
        for i,q in enumerate(l):
            if not q: continue
            pin,net=q; yy=y+50+i*24; X=x if side==0 else x+w; d=-1 if side==0 else 1
            s.append(ln((X,yy),(X+26*d,yy),'wr')+t(X-8*d,yy+4,pin,'d','start' if side==0 else 'end'))
            if net=='GND': s.append(f'<path class="gnd" d="M{X+26*d},{yy} v5 m-8,0 h16 m-13,4 h10 m-7,4 h4"/>')
            elif net=='–': s.append(t(X+32*d,yy+4,'tidak dipakai','nc','end' if side==0 else 'start'))
            else: s.append(t(X+30*d,yy+4,net,'net','end' if side==0 else 'start'))
nets={(p['ref'],p['pin']):p['net'] for p in pads}; nets[('F1x','1')]='BAT+'; nets[('F1x','2')]='BAT_F'; N=lambda r,k:'–' if nets[(r,k)].startswith('NC') else nets[(r,k)]
pr=lambda r,l:[(k.rstrip('12') if k.startswith('GND') else k,N(r,k)) for k in l]
block(400,40,200,"U1",pr("U1",["5V","G","3V3","4","3","2","1","0"]),pr("U1",["5","6","7","8","9","10","20","21"]),"ESP32-C3 SuperMini")
block(880,40,200,"U2",pr("U2",["PWMA","AIN2","AIN1","STBY","BIN1","BIN2","PWMB","GND"]),pr("U2",["VM","VCC","GND2","AO1","AO2","BO2","BO1","GND1"]),"TB6612FNG")
jb=lambda x,y,r,title,names: block(x,y,130,title,[],[(f"{i+1} {n}",nets[(r,str(i+1))]) for i,n in enumerate(names)])
[jb(30,30+i*108,f"B{i+1}",f"Sel {i+1} 1S (Losi)",["+","−"]) for i in range(3)]; jb(30,354,"BAL","Balance 3S (JST)",["−","S1","S2","+"]); jb(810,450,"SW","Saklar (JST)",["A","B"])
block(1070,450,150,"U3 Mini-360 (5,0 V)",[],[("IN+","VBAT"),("IN−","GND"),("OUT+","+5VB"),("OUT−","GND")])
jb(1240,40,"M_A","Motor kiri (JST)",["",""]); jb(1240,160,"M_B","Motor kanan (JST)",["",""]); jb(1240,290,"VOLT","Voltmeter (JST)",["+","−"])
jb(290,450,"LED1","LED 1 (JST)",["+","−"]); jb(550,450,"LED2","LED 2 (JST)",["+","−"])
def two(x,y,name,r):
    a,b=nets[(r,'1')],nets[(r,'2')]; s.append(t(x-34,y+4,a,'net','end')+ln((x-30,y),(x,y),'wr')+f'<rect class="blk" x="{x}" y="{y-10}" width="84" height="20"/>'+t(x+42,y+5,name)+ln((x+84,y),(x+112,y),'wr'))
    s.append(f'<path class="gnd" d="M{x+112},{y} v5 m-8,0 h16 m-13,4 h10 m-7,4 h4"/>' if b=='GND' else t(x+116,y+4,b,'net','start'))
for i,(n,r) in enumerate([("R1 1k","R1"),("R2 330","R2"),("R3 100k","R3"),("R4 22k","R4"),("R5 10k","R5"),("C1 100µ/25V","C1"),("C2 100n","C2"),("C3 100n","C3"),("C4 10µ/16V","C4"),("D1 1N5819","D1"),("F1 T3A 5×20","F1x")]): two(150+(i%5)*270,640+(i//5)*46,n,r)
s.append(t(30,785,"Label dengan nama sama berarti tersambung. D1: pin kiri (+5V) adalah katoda (garis). R3/R4 membagi tegangan baterai 12,6 V menjadi 2,27 V untuk GPIO3.",'d','start'))
# ---------------- arsitektur
a=[]
def bk(x,y,w,h,T,L,c='blk'): a.append(f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>'+t(x+w/2,y+24,T,'h')+"".join(t(x+w/2,y+44+18*i,q) for i,q in enumerate(L)))
def ar(pts,lab='',c='pw',lx=None,ly=None,an='middle'):
    a.append(f'<polyline class="{c}" points="{" ".join(f"{x},{y}" for x,y in pts)}"/>')
    if lab: a.append(t(lx,ly,lab,'sb' if c=='pw' else 's',an))
bk(30,150,180,110,"Baterai 3S",["3 × 1S 500 mAh, Losi","9,9 sampai 12,6 V","diseri di PCB"]); bk(252,160,104,90,"Sekring",["F1, 3 A","kaca 5 × 20"]); bk(392,160,104,90,"Saklar",["KCD11"])
bk(30,350,180,84,"Balance 3S",["JST-XH 4 pin","ke charger"]); bk(530,30,200,96,"Voltmeter",["2 kabel","membaca VBAT"]); bk(530,155,200,100,"TB6612FNG",["VM = VBAT","logika 3,3 V"]); bk(530,350,200,100,"Mini-360",["masuk 12 V, keluar 5,0 V","disetel lewat trimpot"])
bk(860,350,230,118,"ESP32-C3 SuperMini",["5 V lewat dioda 1N5819","membuat 3,3 V sendiri","Bluetooth BLE"]); bk(860,135,230,56,"Motor kiri N20 12 V",["1000 rpm, poros D 3"]); bk(860,215,230,56,"Motor kanan N20 12 V",["1000 rpm, poros D 3"])
bk(1200,360,220,90,"Gamepad",["Fantech WGP15","maju, mundur, belok"]); bk(1200,150,220,100,"Roda",["velg 35 × 30, badan Ø31","ban silikon 31/23 × 29","terpasang ± Ø38"])
ar([(210,205),(252,205)],"BAT+",'pw',231,196); ar([(356,205),(392,205)]); ar([(496,205),(530,205)]); ar([(512,205),(512,78),(530,78)]); ar([(512,205),(512,400),(530,400)]); a.append(t(506,140,"VBAT",'sb','end'))
ar([(120,350),(120,260)],"isi daya",'pw',128,310,'start'); ar([(730,400),(860,400)],"5,0 V",'pw',795,391)
ar([(730,185),(795,185),(795,163),(860,163)]); ar([(730,225),(795,225),(795,243),(860,243)]); ar([(1090,163),(1145,163),(1145,190),(1200,190)]); ar([(1090,243),(1145,243),(1145,215),(1200,215)])
ar([(975,350),(975,305),(630,305),(630,255)],"PWM dan arah (7 sinyal), 3,3 V untuk VCC",'sg',800,298); ar([(1200,405),(1090,405)],"Bluetooth",'sg',1145,396)
ar([(496,232),(503,232),(503,490),(920,490),(920,468)],"pembagi R3/R4: baca tegangan baterai (GPIO3)",'sg',690,508); bk(1200,490,220,60,"LED 1 dan LED 2",["hidup, status (GPIO8)"]); ar([(1040,468),(1040,520),(1200,520)],"",'sg')
row=lambda l:"".join("<tr>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in l)
con=row([("BATERAI 1, 2, 3","Pad solder","+ / −","Tiga kabel konektor Losi 1S. Seri sudah dibuat di papan: jangan menyambung seri lagi di kabel"),("BALANCE 3S","JST-XH 4 pin","− / S1 / S2 / +","Ke charger balance 3S (12,6 V). Cocokkan urutan kabel dengan charger memakai multimeter"),("SAKLAR","JST-XH 2 pin","dua kaki","Saklar rocker KCD11 (polaritas bebas)"),("M.KIRI, M.KANAN","JST-XH 2 pin","dua kutub","Motor N20 12 V 1000 rpm. Arah terbalik: tukar kabel atau ubah di program"),("LED1","JST-XH 2 pin","+ / −","LED merah, menyala saat robot hidup"),("LED2","JST-XH 2 pin","+ / −","LED merah status, GPIO8, menyala saat LOW"),("VOLT","JST-XH 2 pin","+ / −","Voltmeter 2 kabel, 0–30 V")])
gp=row([("5 / 6 / 7","PWMA / AIN2 / AIN1","Motor kiri"),("4 / 21 / 20","PWMB / BIN2 / BIN1","Motor kanan"),("10","STBY","HIGH = driver aktif; ditahan LOW saat boot"),("0 / 1","Bebas","Cadangan, tidak dihubungkan ke konektor"),("3","Tegangan baterai","ADC, VBAT = nilai × 5,55"),("8","LED 2","Aktif LOW"),("2, 9","Tidak dipakai","Pin boot")])
bom=row([("U1","ESP32-C3 SuperMini + pin header","1"),("U2","Modul TB6612FNG merah, 2×8 pin","1"),("U3","Step-down Mini-360 (MP1482) + 4 pin header, setel ke 5,0 V","1"),("–","Soket header betina 1×8, 2,54 mm","4"),("–","JST-XH putih 2 pin lurus (B2B-XH-A) + housing","6"),("–","JST-XH putih 4 pin lurus (B4B-XH-A), konektor balance","1"),("–","Kabel konektor Losi 1S, pasangan baterai","3"),("R1–R5","1k, 330, 100k, 22k, 10k, 1/4 W","5"),("C1 / C4","Elko 100 µF 25 V / 10 µF 16 V, direbahkan","1 / 1"),("C2, C3","Keramik 100 nF, kaki 5 mm","2"),("D1","1N5819","1"),("F1","Sekring kaca 5 × 20 mm T3A + 2 klip PCB (kaki 5 mm, jarak antar klip 20 mm)","1"),("–","Baut M2 × 6","3")])
css='''@page{size:A3 landscape;margin:8mm}*{box-sizing:border-box}body{margin:0;font:14px/1.4 "Segoe UI",Arial;color:#16202b;background:#fff}section{break-after:page;padding:14px 20px}section:last-child{break-after:auto}h1{font-size:23px;margin:0}p{margin:2px 0}header{border-bottom:2px solid #16202b;padding-bottom:6px;margin-bottom:10px}h2{font-size:16px;margin:12px 0 4px}svg,img{width:100%;display:block}.two{display:grid;grid-template-columns:1fr 1fr;gap:4px 34px}table{border-collapse:collapse;width:100%;font-size:13px}td,th{text-align:left;border-bottom:1px solid #cbd3db;padding:2px 8px 2px 0;vertical-align:top}
.pcb{fill:#23704a;stroke:#123c28}.hole{fill:#fff;stroke:#16202b}.jst{fill:#f7f5ee;stroke:#555}.bat{fill:#ffd9d4;stroke:#555}.mod{fill:#3a4048;stroke:#111}.m1{fill:#1d232b;stroke:#000}.m2{fill:#8f2230;stroke:#400}.usb{fill:#d4d8dc;stroke:#777}.ant{fill:#e9a39a;stroke:#777}.pin{fill:#e0b95c;stroke:#6b5313}
text{font:13px "Segoe UI",Arial;fill:#123a61}.s{font-size:12px;fill:#16202b}.w{font-size:11px;fill:#fff}.wb{font:bold 16px "Segoe UI";fill:#fff}.sb{font:bold 12px "Segoe UI";fill:#16202b}.h{font:bold 14px "Segoe UI";fill:#16202b}.net{font:bold 12px Consolas,monospace;fill:#a3261f}.nc{font-size:11px;fill:#777}.blk{fill:#f4f6f8;stroke:#16202b;stroke-width:1.3}.wr,.gnd{stroke:#16202b;stroke-width:1.3;fill:none}.pw{fill:none;stroke:#b3261e;stroke-width:2.4;marker-end:url(#ap)}.sg{fill:none;stroke:#1d4f80;stroke-width:1.6;stroke-dasharray:7 4;marker-end:url(#ar)}.e{stroke:#4f6b86;stroke-width:.7}.m{stroke:#1d4f80;marker-start:url(#ar);marker-end:url(#ar)}'''
D='<defs><marker id="ar" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,1.5L10,5L0,8.5z" fill="#1d4f80"/></marker><marker id="ap" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0L10,5L0,10z" fill="#b3261e"/></marker></defs>'
H=f'''<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><title>PCB Robot Sumo</title><style>{css}</style></head><body>
<section><header><h1>Arsitektur robot sumo 3S</h1><p>Lembar 1: aliran daya (merah) dan sinyal (biru putus-putus), serta kecocokan bahan.</p></header><svg viewBox="10 10 1430 560" style="width:92%;margin:auto">{D}{"".join(a)}</svg><h2>Kecocokan bahan</h2><table><tr><th>Bahan</th><th>Data</th><th>Hasil</th></tr>{row([
("Motor N20 12 V 1000 rpm","Poros D 3 × 10 mm, badan 24 mm","Cocok. Kecepatan teoretis ±2 m/s. Gambar varian berporos 4,4 mm TIDAK cocok dengan velg ini"),
("Baterai 1S 500 mAh (702540 / 752540)","±40 × 25 × 7 sampai 7,5 mm","Cocok: dua sel di depan, satu di belakangnya. 650 mAh (852540) tidak muat; 300 mAh (702030) muat tetapi perlu ganjal"),
("Step-down Mini-360","17 × 11 mm, 4 pad, 4,75 sampai 18 V","Cocok. Harus disetel ke 5,0 V dulu"),
("Driver TB6612FNG","VM maks. 13,5 V","Cocok, sisa 0,9 V saat baterai penuh. Angka 3,2 A adalah puncak; terus-menerus sekitar 1,2 A per motor"),
("Ban silikon 31 / 23 × 29","Diregangkan ke badan velg Ø31","Cocok. Diameter terpasang dihitung ±37,5 sampai 38 mm, lebih besar dari bibir Ø35"),
("Charger","Balance 3S 12,6 V","Papan tidak punya penyeimbang sendiri")])}</table></section>
<section><header><h1>PCB induk robot sumo 3S, revisi 4</h1><p>Lembar 2: posisi komponen dilihat dari atas, mm. Papan 78,6 × 29,5 × 1,6 mm, 2 lapis, semua komponen tembus lubang.</p></header>
<svg viewBox="30 35 1180 590" style="width:74%;margin:auto">{D}{"".join(g)}</svg>
<div class="two"><div><h2>Pemasangan di sasis Revisi K</h2><table>{row([("Tiang penyangga","3 buah, Ø4,6, ujung atas di z 43,5, lubang pilot Ø1,6 untuk baut M2 × 6"),("Posisi tiang (x, y sasis)","(−28,9 ; 63,9), (28,9 ; 63,9), (−1,0 ; 81,4)"),("Posisi papan","x −39,5 sampai 39,1; y 54,9 sampai 84,4; z 43,5 sampai 45,1, di atas roda")])}</table></div><div><h2>Tinggi</h2><table>{row([("ESP32-C3 di atas soket","±60,5 dari lantai; bawah tutup 62"),("Pin solder sisi bawah","Potong maksimal 2 mm, atap rumah roda 2,5 mm di bawah papan"),("Di bawah modul","Resistor, dioda, dan kapasitor rebah maksimal 8 mm")])}</table></div></div>
<h2>Wajib diperhatikan</h2><table>{row([("Penyeimbang sel","Papan tidak menyeimbangkan sel sendiri. Isi daya lewat BALANCE dengan charger 3S yang mengisi lewat kabel balance (misalnya tipe B3), maksimal 1 A, saklar OFF"),("Menyambung baterai","Pakai tiga sel sejenis, kapasitas sama, dan selisih tegangan di bawah 0,05 V. Cek polaritas tiap kabel sebelum dicolok"),("Step-down Mini-360","Setel ke 5,0 V dulu: cabut ESP32 dan TB6612, nyalakan saklar, ukur OUT+ ke OUT−, putar trimpot. Baru colok modul lain. Tegangan terlalu tinggi merusak ESP32"),("Tegangan motor","N20 12 V cocok untuk 3S (9,9 sampai 12,6 V), jadi PWM boleh sampai 100%"),("Driver motor","Batas kerja TB6612 13,5 V, jadi 3S penuh (12,6 V) hanya menyisakan 0,9 V"),("Sekring F1","Kaca 5 × 20 mm, tipe lambat (T) 3 A, tegangan berapa pun di atas 32 V. Duduk tepat setelah baterai dan sebelum saklar. Konektor BALANCE dan kabel antar sel tidak lewat sekring, jadi jangan sampai kabelnya terkelupas. Putus terus-menerus berarti ada motor macet atau korslet: cari sebabnya, jangan ganti dengan ampere lebih besar"),("Baterai habis","Papan tidak memutus sendiri saat baterai habis. Program harus menghentikan motor di bawah 9,9 V (3,3 V per sel)")])}</table></section>
<section><header><h1>Skema rangkaian</h1><p>Lembar 3</p></header><svg viewBox="0 20 1480 780">{"".join(s)}</svg></section>
<section><header><h1>Jalur tembaga, kabel, dan daftar komponen</h1><p>Lembar 4. Gambar dirender dari file Gerber; lapis bawah ditampilkan tembus dari atas.</p></header>
<div class="two"><div><h2>Lapis atas</h2><img src="{img('top.png')}" alt="Lapis atas PCB"></div><div><h2>Lapis bawah</h2><img src="{img('bot.png')}" alt="Lapis bawah PCB"></div>
<div><h2>Sambungan kabel</h2><table><tr><th>Label</th><th>Konektor</th><th>Pin</th><th>Ke</th></tr>{con}</table></div>
<div><h2>Daftar komponen</h2><table><tr><th>Ref</th><th>Komponen</th><th>Jml</th></tr>{bom}</table><h2>Pin ESP32-C3</h2><table><tr><th>GPIO</th><th>Fungsi</th><th>Catatan</th></tr>{gp}</table></div></div></section></body></html>'''
open(sys.argv[1],'w',encoding='utf-8').write(H.replace('SENS_L','SENS_KANAN').replace('SENS_R','SENS_KIRI'))
