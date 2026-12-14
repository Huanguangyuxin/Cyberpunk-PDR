"""Tileable material recipes. UV units are 0.5 m; authored in linear space."""
import bpy, numpy as np
from pathlib import Path
def finish(name,base,rough,metal,mode,folder):
    mat=bpy.data.materials.new(name)
    nd=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bs=nd.get('Principled BSDF')
    bs.location=(320,0)
    rng=np.random.default_rng(113+mode)
    n=1024
    def noise(w,h):
        a=rng.standard_normal((h,w))
        def interp(a,m):
            f=np.arange(n)*m/n
            i=f.astype(int)
            t=(f-i); t=t*t*(3-2*t)
            return a[:,i]*(1-t)+a[:,(i+1)%m]*t
        return interp(interp(a,w).T,h).T
    broad=noise(6,6)*.66+noise(18,18)*.34
    grain=noise(34,950)*.7+noise(230,1024)*.30 if mode==0 else np.tanh(noise(277,261)*1.35)+noise(530,548)*.44
    relief=grain*(.064 if mode==0 else .145)+broad*.055
    grad=[(np.roll(relief,1,k)-np.roll(relief,-1,k)) for k in [1,0]]
    normal=np.stack([*grad,np.ones_like(grain)],axis=-1)
    normal=.5+.5*normal/np.linalg.norm(normal,axis=-1,keepdims=True)
    color=np.array(base)[None,None,:]*(1+.037*broad+.044*grain)[:,:,None]
    orm=np.stack([1+np.minimum(0,grain)*.055,rough+.03*broad-.045*grain,metal*np.ones_like(grain)],axis=-1)
    for i,(label,data) in enumerate([('BaseColor',color),('Normal',normal),('ORM',orm)]):
        key=name+'_'+label
        path=folder/(key+'.png')
        img=bpy.data.images.new(key,n,n,alpha=False)
        img.colorspace_settings.name='Non-Color' if i else 'sRGB'
        rgba=np.ones((n,n,4),dtype=np.float32)
        rgba[:,:,:3]=np.clip(data,0,1)
        img.pixels.foreach_set(rgba.ravel())
        img.filepath_raw=str(path)
        img.file_format='PNG'
        img.save()
        img.pack()
        tex=nd.new('ShaderNodeTexImage');tex.image=img
        tex.location=(-530,310-350*i)
        if i==0:link(tex.outputs[0],bs.inputs['Base Color'])
        elif i==1:
            nm=nd.new('ShaderNodeNormalMap');nm.location=(-70,-65);nm.inputs['Strength'].default_value=.58
            link(tex.outputs[0],nm.inputs['Color']);link(nm.outputs[0],bs.inputs['Normal'])
        else:
            sep=nd.new('ShaderNodeSeparateColor');sep.location=(-70,-360);link(tex.outputs[0],sep.inputs[0])
            link(sep.outputs[1],bs.inputs['Roughness']);link(sep.outputs[2],bs.inputs['Metallic'])
    return mat
def palette(folder,refit=False):
    folder.mkdir(exist_ok=True)
    mats=[finish(name,base,r,m,t,folder) for name,base,r,m,t in [
      ('Gunmetal',(.265,.255,.245),.37,.79,0),('Satin',(.53,.49,.44),.365,.86,0),
      ('Bronze',(.66,.455,.273),.31,.86,0),('Oxblood',(.39,.133,.104),.37,.0,1),
      ('Ink',(.16,.126,.119),.435,0,1)]]
    if refit:
        mats[3].diffuse_color=(.155,.027,.021,1)
        for mat in mats[:3]:mat.diffuse_color=(.15,.135,.115,1)
        mats[4].diffuse_color=(.047,.028,.021,1)
    ma=bpy.data.materials.new('Amber')
    p=ma.node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=(1,.38,.072,1);p.inputs['Emission Strength'].default_value=4.
    return mats+[ma]
