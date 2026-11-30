"""Lathed opal pendants for the six retained east bar drops. Dimensions in metres."""
import math
import bpy


class TurnedParts:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.uvs = []
        self.smooth = []

    def add(self, center, section, segments, annular=False):
        """Sweep a radial section, including cylindrical UV seam and planar end UVs."""
        x, y, z = center
        start = len(self.vertices)
        length = 0
        u_repeat = math.tau * max(r for _, r in section) / .22
        for row, (h, r) in enumerate(section):
            for i in range(segments):
                angle = math.tau * i / segments
                self.vertices.append((x + r * math.cos(angle), y + r * math.sin(angle), z + h))
            if row == 0:
                continue
            last_h, last_r = section[row - 1]
            end = length + math.hypot(h - last_h, r - last_r)
            for i in range(segments):
                j = (i + 1) % segments
                a = start + (row - 1) * segments
                self.faces.append((a+i, a+j, a+segments+j, a+segments+i))
                # 22 cm around the texture's horizontal repeat; consistent along every lathed piece.
                u = u_repeat
                self.uvs.append(((i*u/segments,length/.22), ((i+1)*u/segments,length/.22),
                                 ((i+1)*u/segments,end/.22), (i*u/segments,end/.22)))
                self.smooth.append(True)
            length = end
        if annular:
            top = start + (len(section)-1)*segments
            for i in range(segments):
                j = (i+1) % segments
                face = (top+i, top+j, start+j, start+i)
                self.faces.append(face)
                self.uvs.append([((self.vertices[k][0]-x)/.22,(self.vertices[k][1]-y)/.22) for k in face])
                self.smooth.append(False)
            return
        for level, ids in ((0, range(segments-1, -1, -1)), (len(section)-1, range(segments))):
            self.faces.append(tuple(start + level * segments + i for i in ids))
            self.uvs.append([(.5 + .49*math.cos(math.tau*i/segments), .5 + .49*math.sin(math.tau*i/segments)) for i in ids])
            self.smooth.append(False)

    def make_object(self, name, material):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        layer = mesh.uv_layers.new(name='Turned finish')
        for face, coords, smooth in zip(mesh.polygons, self.uvs, self.smooth):
            face.use_smooth = smooth
            for index, uv in zip(face.loop_indices, coords):
                layer.data[index].uv = uv
        obj = bpy.data.objects.new(name, mesh)
        mesh.materials.append(material)
        bpy.context.scene.collection.objects.link(obj)
        cap_triangles = obj.modifiers.new('Triangulate planar machining caps', 'TRIANGULATE')
        cap_triangles.min_vertices = 5


def install(opal, trim, steel):
    glass, spun_metal, dark = TurnedParts(), TurnedParts(), TurnedParts()
    # Closed, recessed lower light lens, generous belly, and seating shoulder below the cap.
    shade = [(-.263,.056),(-.263,.063),(-.264,.070),(-.266,.074),
             (-.264,.080),(-.258,.087),(-.248,.095),(-.234,.103),
             (-.216,.110),(-.190,.1155),(-.153,.118),(-.078,.119),
             (.054,.119),(.115,.118),(.147,.116),(.176,.112),(.197,.106),(.208,.102)]
    # One rolled bell, with a raised mouth, return, machined shoulder and stepped cable gland.
    bell = [(.201,.104),(.202,.108),(.205,.110),(.210,.110),(.213,.108),
            (.215,.105),(.222,.1035),(.238,.097),(.255,.088),(.275,.074),
            (.290,.063),(.298,.060),(.302,.061),(.307,.061),(.310,.056),
            (.312,.040),(.317,.035),(.340,.034),(.345,.030),(.348,.022)]
    # An annular bezel forms a dark reveal around the lens when viewed from below.
    # Inner lip curves down first; face winding follows the inside, underside and outside in sequence.
    lip = [(-.266,.040),(-.273,.040),(-.277,.043),(-.278,.048),
           (-.277,.057),(-.273,.064),(-.269,.070),(-.266,.073)]
    stem = [(.346,.019),(.349,.021),(.358,.020),(.363,.015),(.369,.011),(.373,.0075)]
    for j in range(6):
        h = 2.94 + .37 * (j%3)
        center = (9.68 + .24*(j%2), 3.4 + 2.28*j, h)
        glass.add(center, shade, 48)
        spun_metal.add(center,bell,40)
        spun_metal.add(center,lip,40,annular=True)
        dark.add(center,stem,24)
        dark.add(center,[(.370,.007),(9.20-h,.007)],10)
    glass.make_object('Opal pendant envelopes', opal)
    spun_metal.make_object('Pendant ferrule', trim)
    dark.make_object('Pendant cable', steel)


if __name__ == '__main__':
    # Incremental authoring entry: Blender -b D189-rear-finishes.blend -P opal_pendants.py
    from pathlib import Path
    from tempfile import TemporaryDirectory
    import runpy
    source = Path(__file__).resolve().parent
    blend = source / 'D189-rear-finishes.blend'
    if Path(bpy.data.filepath).resolve() != blend:
        raise ValueError('Open the rear finishes authoring file to update these three objects')
    package = source.parents[1] / 'assets' / 'D189-Rear-Finishes.glb'
    names = ('Opal pendant envelopes', 'Pendant ferrule', 'Pendant cable')
    for name in names:
        obj = bpy.data.objects[name]
        old_mesh = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(old_mesh)
    install(*(bpy.data.materials[name] for name in ('Apricot opal', 'Rear trim', 'Rear steel')))
    bpy.ops.object.select_all(action='DESELECT')
    for name in names:
        bpy.data.objects[name].select_set(True)
    with TemporaryDirectory() as directory:
        donor = Path(directory) / 'pendants.glb'
        bpy.ops.export_scene.gltf(filepath=str(donor),use_selection=True,export_apply=True,
                                  export_yup=True,export_tangents=True)
        runpy.run_path(str(source/'install_pendant_meshes.py'))['install'](package,donor,package)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
