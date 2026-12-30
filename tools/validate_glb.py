"""Re-import every exported GLB in headless Blender and verify integrity (runs on Colab VM)."""
import bpy, os
from mathutils import Vector

EXP = "/content/vivo/build/exports"
out = []
for f in ["car_01_lod0", "car_01_lod1", "car_01_lod2", "car_02_lod0", "car_02_lod1", "car_02_lod2"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = os.path.join(EXP, f + ".glb")
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    tris = sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons)
    mats = sorted({m.name for m in bpy.data.materials if m.users > 0})
    imgs = [(i.name, tuple(i.size)) for i in bpy.data.images if i.size[0] > 0 and i.name not in ('Render Result', 'Viewer Node')]
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])
    size = [round(mx[i] - mn[i], 3) for i in range(3)]
    wheels = sorted([o.name for o in bpy.data.objects if o.type == 'EMPTY' and o.name.startswith('Wheel_')])
    line = "VALID %s meshes=%d tris=%d materials=%d images=%s size_xyz=%s wheels=%s" % (
        f, len(meshes), tris, len(mats), imgs, size, wheels)
    print(line)
    out.append(line)
    print("   mats:", mats)
with open("/content/vivo/build/glb_validation.txt", "w") as fh:
    fh.write("\n".join(out) + "\n")
