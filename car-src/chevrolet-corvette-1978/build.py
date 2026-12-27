"""Builds the car and writes its 3D files. Needs Blender 5 or newer:

    blender -b -P car-src/chevrolet-corvette-1978/build.py -- OUT      -> OUT/base.glb (wheels), OUT/body.glb
    node scripts/put-model.mjs chevrolet-corvette-1978 base OUT/base.glb      and the same for body"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import blend, body, wheels

MIDDLE = {'nose_cover', 'front_clip', 'hood', 'rear_clip', 'tail_cover', 'fuel_door', 'inner_body', 'windshield', 'windshield_frame', 'roof_hoop', 'rear_window', 'grille', 'plate_rear', 'air_dam', 'spoiler', 'antenna', 'emblem_nose', 'emblem_fuel_door', 'name_rear', 'cabin'}


def build():
    """-> the objects of each file"""
    U, L = body.surfaces(); parts = {**body.panels(U, L), **body.inside(), **body.glass(), **body.trim(U, L), **body.cabin()}; files = {'base': [], 'body': []}
    for n, m in parts.items():
        files['body'].append(blend.add(n, m))
        if n not in MIDDLE: files['body'].append(blend.add(n + '_r', m.mirror()))
    for right in (False, True):
        for n, m in body.decals(U, L, right).items(): files['body'].append(blend.add(n + ('_right' if right else ''), m))                 # the letters aren't mirrored, so these have a name of their own
    for n, m in wheels.parts().items(): files['base'].append(blend.add(n, m))
    return files


if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs(out, exist_ok=True)
    for name, objects in build().items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in objects: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f'{out}/{name}.glb', use_selection=True, export_yup=True, export_texcoords=False, export_animations=False, export_apply=False)
        print(name, sum(len(p.vertices) - 2 for o in objects for p in o.data.polygons), 'triangles,', len(objects), 'objects')
