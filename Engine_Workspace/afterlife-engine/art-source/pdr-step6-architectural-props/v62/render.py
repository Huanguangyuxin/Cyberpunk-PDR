def obj(data):
 ob=bpy.data.objects.new(data.name,data);sc.collection.objects.link(ob);return ob
cam=obj(bpy.data.cameras.new('check'));cam.data.type='ORTHO';sc.camera=cam
lights=[obj(bpy.data.lights.new('softbox','AREA')) for i in range(3)]
for l,p,E in zip(lights,[(-.45,-.45,.5),(.3,-.5,.12),(.2,.3,.45)],[7,5,6]):
 l.data.size=.44;l.data.energy=E;l.location=p;l.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
wire=bpy.data.materials.new('wire');wire.use_nodes=True
tree=wire.node_tree
wf=tree.nodes.new('ShaderNodeWireframe');wf.use_pixel_size=True;wf.inputs[0].default_value=.7
mix=tree.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.8,.83,.85,1);mix.inputs[2].default_value=(.01,.01,.01,1)
tree.links.new(wf.outputs[0],mix.inputs[0]);tree.links.new(mix.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
for name,vec,center,size in [('face',(0,-1,0),(0,0,-.012),.60),('angle',(1,-1,.15),(0,0,-.012),.60),('rear',(0,1,0),(0,0,-.012),.60),('section',(1,0,0),(0,0,-.012),.60),('detail',(.52,-1,.3),(0,0,-.18),.208),('wire',(.3,-1,.2),(0,0,-.012),.60),('diffuser',(0,-1,0),(.30,0,.009),.115)]:
 if name=='diffuser':
  for k,O in objects.items():
   for o in O:o.hide_render=k!='air'
 sc.view_layers[0].material_override=wire if name=='wire' else None
 v=Vector(vec).normalized();cam.location=Vector(center)+v*2;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 cam.data.clip_start=2.0001 if name in ('section','diffuser') else .01
 cam.data.ortho_scale=size;sc.render.resolution_percentage=100
 sc.render.resolution_x,sc.render.resolution_y=(1000,370) if name=='diffuser' else (480,800)
 sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
