"""Replace only the lower chord gussets on an unmodified Sapphire bridge."""
import math, bmesh
from mathutils import Vector

def skin(bm, rings, slot):
    # Loft circular / radiused sections. Flat caps get their own planar UVs.
    grid=[[bm.verts.new(co) for co in ring] for ring in rings]
    faces=[]
    for i,(a,b) in enumerate(zip(grid,grid[1:])):
        for k in range(len(a)):
            f=bm.faces.new([a[k-1],a[k],b[k],b[k-1]])
            f.material_index=slot[i] if isinstance(slot,list) else slot
            faces.append(f)
    for r in (grid[0],grid[-1]):
        f=bm.faces.new(r)
        f.material_index=slot[-1] if isinstance(slot,list) else slot
        faces.append(f)
    bmesh.ops.recalc_face_normals(bm,faces=faces)
    uv=bm.loops.layers.uv.verify()
    for f in faces:
        f.normal_update()
        axis=max(range(3),key=lambda i:abs(f.normal[i]))
        for l in f.loops:
            l[uv].uv=tuple(l.vert.co[i]*1.5 for i in range(3) if i!=axis)
    return faces

def rounded(w,h,r):
    for i in range(4):
        x=w-r if i in (0,3) else r-w
        z=h-r if i in (0,1) else r-h
        for j in range(4):
            a=math.pi*(i+j/3)/2
            yield x+r*math.cos(a),z+r*math.sin(a)

def replace(obj):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    slots={m.name:i for i,m in enumerate(obj.data.materials)}
    steel=slots['SF_Forged_Steel']
    gun=slots['SF_Dark_Gunmetal']
    bronze=slots['SF_Champagne_Bronze']
    def height(x):return 2.96-.48*min(1,abs(x)/13.4)**2.15
    # Whole islands only. Reject a different source version before removing any plate.
    pending=set(bm.verts)
    discard=[]
    while pending:
        v=pending.pop()
        group=[v]
        for p in group:
            for e in p.link_edges:
                q=e.other_vert(p)
                if q in pending:
                    pending.remove(q);group.append(q)
        if len(group)>24:continue
        c=sum((p.co for p in group),Vector())/len(group)
        if abs(c.x-round(c.x/1.6875)*1.6875)>.0001 or min(abs(c.y-a) for a in (19.86,22.54))>.0001:continue
        if abs(c.z-height(c.x)-.04)<.0002:discard.append(group)
    print("GUSSETS",len(discard),[len(g) for g in discard[:6]])
    assert len(discard)==64
    bmesh.ops.delete(bm,geom=sum(discard,[]),context='VERTS')
    first=sum(len(f.verts)-2 for f in bm.faces)
    for cy in (19.86,22.54):
        for i in range(-8,9):
            x=i*1.6875
            z=height(x)
            for side in (-1,1):
                # Joint between upper and lower clamshell, 2.4 mm shadow reveal.
                h=.030 if side<0 else .041
                center=z+.004+side*(h+.0012)
                skin(bm,[[(x+a,cy+d,center+b) for a,b in rounded(.108-t,h-t,.017-t)]
                    for d,t in [(-.093,.004),(-.089,0),(.089,0),(.093,.004)]],gun if side<0 else steel)
            # One recessed screw per outer face. The bronze ring is part of the
            # same section as the countersink, without a hidden hexagonal bore.
            for side in (-1,1):
                skin(bm,[[(x+r*math.cos(j*math.tau/10),cy+side*d,z+.046+r*math.sin(j*math.tau/10))
                          for j in range(10)] for d,r in [(.093,.026),(.101,.025),(.103,.0175),(.096,.014)]],
                          [gun,bronze,steel])
    bm.faces.ensure_lookup_table()
    added=sum(len(f.verts)-2 for f in bm.faces)-first
    assert added<=14000 and sum(len(f.verts)-2 for f in bm.faces)<=24000
    print("CLAMP_COUNT",34,added)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(obj.data);bm.free();obj.data.update()
    obj['split_seats']=34
