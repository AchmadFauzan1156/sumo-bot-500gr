import adsk.core, adsk.fusion, adsk, math, os
import os
D=globals().get('SUMO_DIR') or os.path.dirname(os.path.abspath(globals().get('__file__','.')))
P3=adsk.core.Point3D.create; VV=adsk.core.Vector3D.create
PCB=("PCB induk","Soket","ESP32","TB6612","Step-down","Sekring","Komponen pasif")
CAP=("C ","Saklar","Voltmeter","LED","Stiker","Baut kap")
def scene(name,az,el,w=2100,h=1400,q=75,only=None,hide=(),ex=None,fov=22,env='Photobooth',br=1000,ev=12.0,bg=(246,247,248),ground=True,la=0.,fit=1.06,low=None,tgt=None,dist=None):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct); root=d.rootComponent; s=d.renderManager.sceneSettings
    for o in root.allOccurrences: o.isLightBulbOn=True
    if d.snapshots.hasPendingSnapshot: d.snapshots.revertPendingSnapshot()
    vis=[]
    for o in root.allOccurrences:
        n=o.component.name
        if o.childOccurrences.count: continue
        on=(n.startswith(only) if only else True) and not n.startswith(tuple(hide)); o.isLightBulbOn=on
        if on: vis.append(o)
    if ex:
        for o in vis:
            for k,v in ex.items():
                if o.component.name.startswith(k) and (len(v)<4 or o.component.name.endswith(v[3])):
                    m=o.transform2; m.translation=VV(*[c/10 for c in v[:3]]); o.transform2=m; break
        adsk.doEvents()
    lo=[1e9]*3; hi=[-1e9]*3; pts=[]
    for o in vis:
        b=o.boundingBox
        for i,(a,c) in enumerate(zip((b.minPoint.x,b.minPoint.y,b.minPoint.z),(b.maxPoint.x,b.maxPoint.y,b.maxPoint.z))): lo[i]=min(lo[i],a); hi[i]=max(hi[i],c)
        pts+=[(x,y,z) for x in(b.minPoint.x,b.maxPoint.x) for y in(b.minPoint.y,b.maxPoint.y) for z in(b.minPoint.z,b.maxPoint.z)]
    a,e=math.radians(az),math.radians(el); f=(math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)); r=(-math.sin(a),math.cos(a),0); u=(f[1]*r[2]-f[2]*r[1],f[2]*r[0]-f[0]*r[2],f[0]*r[1]-f[1]*r[0])
    dot=lambda p,q_:sum(i*j for i,j in zip(p,q_)); c=[(i+j)/2 for i,j in zip(lo,hi)]; t=math.tan(math.radians(fov/2)); tw,th=1.5*t,1.5*t*h/w
    for _ in range(12):
        R=0
        q0=[[p[i]-c[i] for i in range(3)] for p in pts]
        R=max(max(abs(dot(p,r))*fit/tw+dot(p,f),abs(dot(p,u))*fit/th+dot(p,f)) for p in q0)
        xs=[dot(p,r)/(R-dot(p,f)) for p in q0]; ys=[dot(p,u)/(R-dot(p,f)) for p in q0]; mx,my=(max(xs)+min(xs))/2*R,(max(ys)+min(ys))/2*R
        c=[c[i]+mx*r[i]+my*u[i] for i in range(3)]
    R=dist or R
    vp=app.activeViewport; cam=vp.camera; cam.isSmoothTransition=False; cam.cameraType=adsk.core.CameraTypes.PerspectiveCameraType; cam.perspectiveAngle=math.radians(fov); vp.camera=cam; adsk.doEvents()
    s.cameraType=adsk.core.CameraTypes.PerspectiveCameraType
    for _ in range(3):
        cam=vp.camera; cam.isSmoothTransition=False; cam.target=P3(*c); cam.eye=P3(*[c[i]+f[i]*R for i in range(3)]); cam.upVector=VV(*u) if abs(el)>80 else VV(0,0,1); vp.camera=cam; vp.refresh(); adsk.doEvents()
    cm=vp.camera; print('kamera',round(cm.eye.distanceTo(cm.target),1),round(math.degrees(cm.perspectiveAngle),1),cm.viewExtents)
    E=d.renderManager.renderEnvironments; s.backgroundEnvironment=[E.item(i) for i in range(E.count) if E.item(i).name==env][0]; s.backgroundSolidColor=adsk.core.Color.create(*bg,255)
    s.brightness=br; s.cameraExposure=ev; s.isGroundDisplayed=ground; s.isGroundReflections=False; s.lightAngle=math.radians(la)
    R_=d.renderManager.rendering; s.aspectRatio=adsk.fusion.RenderAspectRatios.CustomRenderAspectRatio; s.aspectRatioWidth=w; s.aspectRatioHeight=h; R_.aspectRatio=adsk.fusion.RenderAspectRatios.CustomRenderAspectRatio; R_.resolution=adsk.fusion.RenderResolutions.CustomRenderResolution; R_.resolutionWidth=w; R_.resolutionHeight=h; R_.renderQuality=q
    fn=D+'\\r\\'+name+'.png'
    if os.path.exists(fn): os.remove(fn)
    fu=R_.startLocalRender(fn,vp.camera); print(name,fu.renderState if fu else None,'jarak',round(R,1),s.cameraExposure,s.brightness)
def warna(**k):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct)
    for n,c in k.items():
        a=d.appearances.itemByName("SM "+n)
        for p in a.appearanceProperties:
            if p.objectType.endswith("ColorProperty") and p.id=="opaque_albedo": p.value=adsk.core.Color.create(*c,255)
