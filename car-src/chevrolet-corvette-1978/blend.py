"""From a Mesh to a Blender object, and the materials."""
import bpy, numpy as np

# color (as on screen), metal, roughness, more
MATS = {
    'black': ('#08080a', 0, .10, {}), 'silver': ('#9ea2a6', .55, .34, {'coat': 1}), 'red': ('#b3121b', 0, .3, {'coat': 1}), 'white': ('#e9e9e6', 0, .4, {}),
    'flatblack': ('#101011', 0, .75, {}), 'plastic': ('#1a1a1c', 0, .5, {}), 'inside': ('#070708', 0, .95, {}), 'chrome': ('#dfe2e6', 1, .08, {}), 'alloy': ('#c3c7cc', 1, .24, {}), 'alloydark': ('#55585c', .8, .5, {}),
    'rubber': ('#161617', 0, .82, {}), 'letters': ('#e4e2dc', 0, .7, {}), 'glass': ('#1c2b2a', 0, .04, {'alpha': .45}), 'smoke': ('#0a0c0d', 0, .05, {'alpha': .9}), 'clear': ('#dfe5e8', 0, .08, {'alpha': .55}),
    'amber': ('#e8730c', 0, .2, {}), 'lampred': ('#a5101a', 0, .15, {}), 'lampdark': ('#3a0509', 0, .2, {}), 'mirror': ('#c9d2d8', 1, .03, {}), 'steel': ('#8a8d91', 1, .4, {}), 'cabin': ('#2a2c2e', 0, .85, {}), 'seat': ('#a3a7ab', .1, .55, {}),
}


def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    color, metal, rough, more = MATS[name]; m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    c = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]; c = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if 'coat' in more: b.inputs['Coat Weight'].default_value = more['coat']; b.inputs['Coat Roughness'].default_value = .05
    if 'alpha' in more: b.inputs['Alpha'].default_value = more['alpha']; m.surface_render_method = 'BLENDED'
    return m


def add(name, mesh):
    m = bpy.data.meshes.new(name); names = sorted(set(mesh.M)); m.from_pydata(mesh.V.tolist(), [], mesh.F)
    for n in names: m.materials.append(material(n))
    m.polygons.foreach_set('material_index', [names.index(x) for x in mesh.M]); m.polygons.foreach_set('use_smooth', [True] * len(mesh.F))
    m.normals_split_custom_set([mesh.N[i].tolist() for f in mesh.F for i in f]); m.update()
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
