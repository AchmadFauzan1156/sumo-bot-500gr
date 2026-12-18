import adsk.core, adsk.fusion, math
P3=adsk.core.Point3D.create; V=adsk.core.ValueInput.createByReal
FO=adsk.fusion.FeatureOperations
NEW,JOIN,CUT=FO.NewBodyFeatureOperation,FO.JoinFeatureOperation,FO.CutFeatureOperation
W=95;H=47.5
yp=lambda z:22+(z-15)*18/32
OFF=4*math.hypot(18,32)/32
def ext(c,ax,a,b,shape,op,name):
    """ax: sumbu arah ekstrusi; a..b: rentang (mm); shape: titik poligon atau daftar ('c',u,v,r)"""
    pl={'x':c.yZConstructionPlane,'y':c.xZConstructionPlane,'z':c.xYConstructionPlane}[ax]
    sk=c.sketches.add(pl); sk.name=name; sk.isComputeDeferred=True
    def m(u,v):
        q={'x':(0,u,v),'y':(u,0,v),'z':(u,v,0)}[ax]
        p=sk.modelToSketchSpace(P3(*[k/10 for k in q])); p.z=0; return p
    if isinstance(shape[0][0],str):
        for _,u,v,r in shape: sk.sketchCurves.sketchCircles.addByCenterRadius(m(u,v),r/10)
    else:
        L=sk.sketchCurves.sketchLines; n=len(shape); first=L.addByTwoPoints(m(*shape[0]),m(*shape[1])); pr=first
        for i in range(2,n): pr=L.addByTwoPoints(pr.endSketchPoint,m(*shape[i]))
        L.addByTwoPoints(pr.endSketchPoint,first.startSketchPoint)
    sk.isComputeDeferred=False
    nrm=sk.xDirection.crossProduct(sk.yDirection); s=1 if nrm.x+nrm.y+nrm.z>0 else -1
    col=adsk.core.ObjectCollection.create()
    for p in sk.profiles: col.add(p)
    i=c.features.extrudeFeatures.createInput(col,op)
    i.startExtent=adsk.fusion.OffsetStartDefinition.create(V(s*a/10))
    i.setDistanceExtent(False,V(s*(b-a)/10))
    if op!=NEW: i.participantBodies=[c.bRepBodies.item(0)]
    f=c.features.extrudeFeatures.add(i); f.name=name; sk.isVisible=False
    return f
def box(c,x0,x1,y0,y1,z0,z1,op,name): return ext(c,'z',z0,z1,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],op,name)
def sx(s,a,b): return (a,b) if s>0 else (-b,-a)
def mk(parent,name):
    o=parent.occurrences.addNewComponent(adsk.core.Matrix3D.create()); o.component.name=name; return o.component
