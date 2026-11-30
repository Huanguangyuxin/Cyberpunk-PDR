"""Replacement inked glass and lathed optical wheel for the two electronic tables."""
import math
from pathlib import Path
import bmesh
import bpy

ROOT=Path(__file__).resolve().parent
import runpy
_dimensions=runpy.run_path(str(ROOT/'roulette_dimensions.py'))
TX,Y,TABLES,DIAL_R,retired=(_dimensions[k] for k in ('TX','Y','TABLES','DIAL_R','retired'))

def surface(name,rough,metal,texture=None,base=(.038,.043,.052),glow=0):
    mat=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*base,1)
    shader.inputs['Metallic'].default_value=metal
    shader.inputs['Roughness'].default_value=rough
    if texture:
        img=bpy.data.images.load(str(ROOT/'textures'/texture),check_existing=True)
        img.pack()
        tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image=img
        mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
        mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Emission Color'])
        shader.inputs['Emission Strength'].default_value=glow
    return mat

def new_parts():
    mats=[
        surface('SF_Roulette_Antiglare_Print',.38,.05,'SF_Roulette_Table_Print.png',glow=.72),
        surface('SF_Roulette_Enamel_Numbers',.32,.07,'SF_Roulette_Wheel_Print.png',glow=.48),
        surface('SF_Roulette_Rotor_Black_Ceramic',.25,.22,base=(.028,.033,.043)),
        bpy.data.materials['SF_Champagne_Bronze'],bpy.data.materials['SF_Dark_Gunmetal'],
        surface('SF_Roulette_Porcelain_Ball',.18,.02,base=(.88,.85,.75)),
    ]
    bm=bmesh.new()
    uv=bm.loops.layers.uv.new('UVMap')
    def vertex(x,y,z):return bm.verts.new((x,-z,y))
    def face(vertices,mat,smooth=False,mapper=None):
        f=bm.faces.new(vertices)
        f.material_index=mat
        f.smooth=smooth
        if mapper:
            for loop in f.loops:
                x,neg_z,_=loop.vert.co
                loop[uv].uv=mapper(x,-neg_z)
        return f
    for tz,s in TABLES:
        # Same boundary as the removed ngons. Adjacent leather and vertical edge strips keep their original vertices.
        pts=[]
        for side in (1,-1):
            for i in range(11):
                a=i*math.pi/10+(0 if side==1 else math.pi)
                pts.append(vertex(TX+.54*math.cos(a),Y,tz-side*.57-.54*math.sin(a)))
        face(pts,0,mapper=lambda x,z:(.5+s*(x-TX)/1.08,.5-s*(z-tz)/2.22))
        wz=tz-s*.56
        def at(r,y,a):
            return vertex(TX+s*r*math.sin(a),y,wz-s*r*math.cos(a))
        def dial_uv(x,z):return (.5+s*(x-TX)/(2*DIAL_R),.5-s*(z-wz)/(2*DIAL_R))
        # Shared profile vertices form a turned outer rim, inclined return track, number dial, pockets and inner cone.
        # Material at a profile point belongs to the span to the next point along the section.
        profile=[
            (.332,1.006,4),(.343,1.011,2),(.350,1.023,2),(.351,1.058,3),
            (.350,1.066,3),(.345,1.069,2),(.335,1.068,2),(.326,1.062,2),
            (.313,1.049,2),(.292,1.036,2),(.277,1.032,3),(.272,1.031,1),
            (.220,1.023,3),(.217,1.022,4),(.214,1.011,4),(.174,1.010,4),
            (.170,1.020,3),(.167,1.023,2),(.137,1.035,2),(.091,1.052,2),
            (.046,1.066,4),(.041,1.070,3),(.032,1.071,3),(.024,1.079,4),
            (.022,1.11,3),(.016,1.115,3),(.010,1.117,3)]
        count=152
        rings=[[at(r,y,j*2*math.pi/count) for j in range(count)] for r,y,_ in profile]
        for k,(_,_,mat) in enumerate(profile[:-1]):
            for j in range(count):
                n=(j+1)%count
                face([rings[k][j],rings[k+1][j],rings[k+1][n],rings[k][n]],mat,mat!=1,dial_uv if mat==1 else None)
        face(list(reversed(rings[-1])),3)
        # Divide all 38 pockets physically. Use the recessed bed as the bottom.
        for k in range(38):
            a=(k+.5)*2*math.pi/38; da=.0043
            vs=[at(r,y,a+sign*da) for y in (1.0108,1.0248) for r in (.173,.215) for sign in (-1,1)]
            for order in ((4,5,7,6),(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3)):
                face([vs[i] for i in order],3)
        def orb(x,y,z,rx,ry,rz,mat):
            res=bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=1)
            for v in res['verts']:
                v.co=(x+v.co.x*rx,-z+v.co.y*rz,y+v.co.z*ry)
            for f in {f for v in res['verts'] for f in v.link_faces}:
                f.material_index=mat; f.smooth=True
        # Four slim polished rotor handles. Small end bosses and a porcelain ball provide scale.
        for k in range(4):
            a=(k+.25)*math.pi/2
            vtx=[]
            for r,y,thickness in ((.014,1.103,.006),(.076,1.101,.004)):
                for j in range(8):
                    q=2*math.pi*j/8
                    x=TX+r*math.sin(a)+thickness*math.cos(q)*math.cos(a)
                    z=wz-r*math.cos(a)+thickness*math.cos(q)*math.sin(a)
                    vtx.append(vertex(x,y+thickness*math.sin(q),z))
            for j in range(8):
                n=(j+1)%8;face([vtx[j],vtx[n],vtx[n+8],vtx[j+8]],3,True)
            orb(TX+.076*math.sin(a),1.101,wz-.076*math.cos(a),.008,.006,.008,3)
        ang=7*2*math.pi/38
        orb(TX+s*.191*math.sin(ang),1.021,wz-s*.191*math.cos(ang),.009,.009,.009,5)
    bm.normal_update()
    # Each lathe span uses the contour winding. Ensure dial and both native top surfaces point up.
    for f in bm.faces:
        if f.material_index in (0,1) and f.normal.z<0: f.normal_flip()
    mesh=bpy.data.meshes.new('Roulette fitted assemblies')
    bm.to_mesh(mesh);bm.free()
    for mat in mats: mesh.materials.append(mat)
    ob=bpy.data.objects.new('Roulette fitted assemblies',mesh);bpy.context.collection.objects.link(ob)
    return ob

def refit(ob,donor=None):
    if any(m.name.startswith('SF_Roulette_Antiglare') for m in ob.data.materials):return ob
    bm=bmesh.new();bm.from_mesh(ob.data)
    victims=[f for f in bm.faces if retired(ob.data.materials[f.material_index].name,
        [(v.co.x,v.co.z,-v.co.y) for v in f.verts])]
    assert victims,'Expected the two original wheels or felt surfaces'
    bmesh.ops.delete(bm,geom=victims,context='FACES');bm.to_mesh(ob.data);bm.free()
    new=new_parts()
    new.data.uv_layers.active.name=ob.data.uv_layers.active.name
    bpy.ops.object.select_all(action='DESELECT');new.select_set(True)
    bpy.context.view_layer.objects.active=new
    if donor:
        bpy.ops.export_scene.gltf(filepath=str(donor),use_selection=True,export_tangents=True)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.join()
    return ob

if __name__=='__main__':
    import sys
    args=sys.argv[sys.argv.index('--')+1:]
    refit(bpy.data.objects['SF_CASINO_TABLES'],Path(args[0]))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
