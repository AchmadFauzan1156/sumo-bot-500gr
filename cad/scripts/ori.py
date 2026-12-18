import numpy as np,glob,os,zipfile
from collections import Counter
dt=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
z=zipfile.ZipFile('stl.zip','w',zipfile.ZIP_DEFLATED)
for f in sorted(glob.glob('stl/*.stl')):
    b=open(f,'rb').read(); n=int.from_bytes(b[80:84],'little'); T=np.frombuffer(b[84:],dt,n).copy(); v=T['v'].astype(float); N=os.path.basename(f)
    if N[0]=='C': v=v[:,:,[0,2,1]]*[1,1,-1]
    elif N[0] in 'BDFG': v=v[:,:,[1,2,0]]
    if N in('D-Dudukan-motor-kiri.stl','F-Velg-kanan.stl','G-Penutup-motor-kiri.stl'): v=v*[1,-1,-1]
    v=v-v.reshape(-1,3).min(0)
    vol=np.einsum('ij,ij->i',v[:,0],np.cross(v[:,1],v[:,2])).sum()/6
    k=np.round(v,4); E=Counter()
    for t in k:
        p=[tuple(q) for q in t]
        for i in range(3): E[(p[i],p[(i+1)%3])]+=1
    bad=sum(1 for (a,c),m in E.items() if E.get((c,a),0)!=m)
    nn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); l=np.linalg.norm(nn,axis=1,keepdims=True); T['n']=nn/np.where(l==0,1,l); T['v']=v
    open('out/'+N,'wb').write(b'\0'*80+n.to_bytes(4,'little')+T.tobytes()); z.write('out/'+N,N)
    print(N,n,'ukuran',v.reshape(-1,3).max(0).round(2),'g',round(vol/1000*1.04,1),'tepi terbuka',bad)
z.close()
