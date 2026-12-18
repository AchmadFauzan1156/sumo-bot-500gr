import math
K=18/50.5;KZ=9;KY=22+(KZ-15)*K;L1=math.hypot(KY,KZ);f=math.hypot(1,K);th=math.atan2(50.5,18)-math.atan2(KZ,KY);r,t=1,.8
add=th*(r+.42*t)-2*r*math.tan(th/2)      # tambahan bentangan; lipatan cekung, ukuran diambil dari muka depan
bl=L1+add/2; up=lambda z:L1+add+(z-KZ)*f
H,h=up(65.5),up(62.5); holes=[]
c=2.5; P=[(-47.5,0),(47.5,0),(47.5,h-c*f),(47.5-c,h),(31,h),(28,H),(-28,H),(-31,h),(-47.5+c,h),(-47.5,h-c*f)]
print('tinggi',H,h,'garis tekuk',bl,'sudut',math.degrees(th),holes)
o=["0","SECTION","2","HEADER","9","$INSUNITS","70","4","0","ENDSEC","0","SECTION","2","ENTITIES"]
def ln(a,b,l):
    global o; o+=["0","LINE","8",l,"10",f"{a[0]:.3f}","20",f"{a[1]:.3f}","11",f"{b[0]:.3f}","21",f"{b[1]:.3f}"]
for a,b in zip(P,P[1:]+P[:1]): ln(a,b,"POTONG")
ln((-47.5,bl),(47.5,bl),"TEKUK")
for x,y in holes: o+=["0","CIRCLE","8","POTONG","10",f"{x:.3f}","20",f"{y:.3f}","40","1.7"]
open('pola.dxf','w').write("\n".join(o+["0","ENDSEC","0","EOF"])+"\n")
X=lambda x:105+x; Y=lambda y:130-y; F=lambda v:f"{v:.1f}".replace('.',',')
T=lambda x,y,s,a='middle',rot=0:f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{a}"'+(f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else '')+f'>{s}</text>'
l=lambda a,b,c='e':f'<line class="{c}" x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}"/>'
g=[f'<polygon class="p" points="{" ".join(f"{X(a):.3f},{Y(b):.3f}" for a,b in P)}"/>',l((X(-47.5),Y(bl)),(X(47.5),Y(bl)),'b'),T(X(0),Y(bl)-1.5,"GARIS TEKUK 46°, kedua sisi naik ke arah Anda")]
for x,y in holes: g.append(f'<circle class="p" cx="{X(x):.3f}" cy="{Y(y):.3f}" r="1.7"/>'+l((X(x)-3,Y(y)),(X(x)+3,Y(y)))+l((X(x),Y(y)-3),(X(x),Y(y)+3)))
g+=[T(X(0),Y(3),"SISI DEPAN BAWAH (menyentuh lantai)"),T(X(0),Y(45),"MUKA DEPAN")]
def dh(a,b,y,s,ya): g.extend([l((X(a),Y(ya)),(X(a),y+1.5)),l((X(b),Y(ya)),(X(b),y+1.5)),l((X(a),y),(X(b),y),'m'),T((X(a)+X(b))/2,y-1,s)])
def dv(b,x,s,xa,a=0): g.extend([l((X(xa),Y(b)),(x-1.5 if x<105 else x+1.5,Y(b))),l((x,Y(a)),(x,Y(b)),'m'),T(x-1,(Y(a)+Y(b))/2,s,rot=-90)])
dh(-47.5,47.5,Y(0)+17,"95",0);
dh(-28,28,Y(H)-11,"56",H);dh(-31,31,Y(H)-17,"62",h)
g+=[l((X(-47.5),Y(0)),(X(-47.5)-26,Y(0))),l((X(47.5),Y(0)),(X(47.5)+20,Y(0)))]
dv(bl,X(-47.5)-13,F(bl),-47.5);dv(h,X(47.5)+8,F(h),47.5);dv(H,X(47.5)+16,F(H),28)
g+=[l((15,157),(65,157),'m'),T(40,155.5,"cek skala: harus tepat 50 mm")]
k=2.2; sx0,sy0=152,262
g+=[f'<polyline class="s" points="{sx0-40*1},{sy0} {sx0-40+KY:.2f},{sy0-KZ} {sx0},{sy0-65.5}"/>' ,T(sx0-38,sy0-26,"tampak samping"),T(sx0-22,sy0+5,"lantai"),l((sx0-48,sy0),(sx0+8,sy0)),T(sx0-27,sy0-2,"24°",'start'),T(sx0-11,sy0-42,"70° dari lantai",'end')]
tx=["Bahan: pelat galvanis (seng) 0,8 mm, atau stainless 0,8 mm. Seng atap 0,2 sampai 0,3 mm terlalu lembek.","1. Cetak lembar ini pada skala 100%, lalu ukur garis 50 mm.","2. Tempel di pelat. Potong garis luar, termasuk serong 2,5 mm di kedua sudut atas. Tidak ada lubang yang perlu dibor.","3. Tekuk di garis putus-putus sampai sudut antar sisi 134° (menekuk 46°).","   Lipatan masuk ke belakang, jadi muka depan cekung.","4. Kikir sisi bawah sampai rata lantai dan bulatkan semua tepi. Jangan diruncingkan.","5. Bersihkan pelat dan plastik dengan alkohol. Tempel double tape busa tebal 1 mm di","   antara dua rel tepi, lalu tekan pelat sampai menyentuh kedua rel itu.","6. Melepas: selipkan senar pancing di busa dan tarik seperti menggergaji.","Panjang bentangan dihitung untuk jari-jari tekuk dalam 1 mm. Coba dulu pada karton."]
g+=[T(15,164+i*5.2,s.replace('   ','\u00a0\u00a0\u00a0\u00a0'),'start') for i,s in enumerate(tx)]
css='@page{size:A4;margin:0}body{margin:0}svg{display:block;width:210mm;height:296mm}text{font:3.2px "Segoe UI",Arial;fill:#16202b}.p{fill:none;stroke:#000;stroke-width:.25}.b{stroke:#b3261e;stroke-width:.3;stroke-dasharray:3 1.5}.e{stroke:#7b8ca0;stroke-width:.12}.m{stroke:#1d4f80;stroke-width:.2;marker-start:url(#a);marker-end:url(#a)}.s{fill:none;stroke:#000;stroke-width:.9}.h{font:bold 5.5px "Segoe UI"}'
m='<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="2" markerHeight="2" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,1.5L10,5L0,8.5z" fill="#1d4f80"/></marker></defs>'
open('pola.html','w',encoding='utf-8').write(f'<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><title>Pola seng</title><style>{css}</style></head><body><svg viewBox="0 0 210 296">{m}<text class="h" x="15" y="14">Pola potong pelat seng depan, Revisi L</text><text x="15" y="20">Skala 1:1 di kertas A4, ukuran mm, dilihat dari muka depan sebelum ditekuk</text>{"".join(g)}</svg></body></html>')
