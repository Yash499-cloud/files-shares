"""
COASTAL OPEN WORLD - VIVO vehicle builder (Blender 4.2.3 LTS, headless)
Builds two original game-ready supercars, exports LOD GLBs, saves .blend, renders previews.
Run:  blender -b -P build_cars.py -- [all|car1|car2]
"""
import bpy, bmesh, math, os, sys, json, time
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = argv[0] if argv else 'all'

ROOT = "/content/vivo/build"
TEX = os.path.join(ROOT, "textures")
REN = os.path.join(ROOT, "renders")
EXP = os.path.join(ROOT, "exports")
for d in (ROOT, TEX, REN, EXP):
    os.makedirs(d, exist_ok=True)

PI = math.pi
TAU = 2 * math.pi
rad = math.radians


# ---------------------------------------------------------------- scene utils
def enable_gpu():
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type in ('CUDA', 'OPTIX'))
    print("GPU devices:", [(d.name, d.type, d.use) for d in prefs.devices])


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def new_collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def new_empty(name, coll, parent=None, location=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 0.3
    coll.objects.link(ob)
    ob.location = location
    if parent:
        ob.parent = parent
    return ob


def active(ob):
    bpy.ops.object.select_all(action='DESELECT')
    try:
        ob.hide_set(False)
    except Exception:
        pass
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def apply_mod(ob, mod):
    active(ob)
    bpy.ops.object.modifier_apply(modifier=mod.name)


# ---------------------------------------------------------------- materials
def make_mat(name, color=(0.5, 0.5, 0.5), metallic=0.0, rough=0.5, alpha=1.0,
             emission=None, estr=0.0, coat=0.0, coat_rough=0.03, tex=None,
             emit_tex=None, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    b.inputs["Alpha"].default_value = alpha
    if emission is not None:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = estr
    if coat > 0:
        try:
            b.inputs["Coat Weight"].default_value = coat
            b.inputs["Coat Roughness"].default_value = coat_rough
        except Exception:
            pass
    if tex:
        img = bpy.data.images.load(tex)
        tn = m.node_tree.nodes.new("ShaderNodeTexImage")
        tn.image = img
        m.node_tree.links.new(tn.outputs["Color"], b.inputs["Base Color"])
    if emit_tex:
        img = bpy.data.images.load(emit_tex)
        tn = m.node_tree.nodes.new("ShaderNodeTexImage")
        tn.image = img
        m.node_tree.links.new(tn.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1.0:
        if hasattr(m, 'blend_method'):
            m.blend_method = 'BLEND'
        if hasattr(m, 'surface_render_method'):
            m.surface_render_method = 'BLENDED'
        m.use_backface_culling = False
    return m


def materials(idx):
    M = {}
    if idx == 1:
        M['paint'] = make_mat("C1_Paint_RedYellow", metallic=0.15, rough=0.26, coat=0.8,
                              tex=os.path.join(TEX, "car_01_livery_red_yellow.png"))
        M['caliper'] = make_mat("C1_Caliper_Yellow", (0.95, 0.65, 0.02), metallic=0.3, rough=0.28, coat=0.6)
        M['rim'] = make_mat("C1_Rim_Silver", (0.72, 0.73, 0.75), metallic=1.0, rough=0.20)
        M['seat_accent'] = make_mat("C1_SeatAccent_Yellow", (0.85, 0.55, 0.03), rough=0.5)
        M['screen'] = make_mat("C1_Display", rough=0.15, emit_tex=os.path.join(TEX, "car_01_cluster_display.png"), estr=1.8)
    else:
        M['paint'] = make_mat("C2_Paint_BlackBlue", metallic=0.45, rough=0.18, coat=0.9,
                              tex=os.path.join(TEX, "car_02_livery_black_blue.png"))
        M['caliper'] = make_mat("C2_Caliper_Blue", (0.02, 0.16, 0.70), metallic=0.3, rough=0.28, coat=0.6)
        M['rim'] = make_mat("C2_Rim_Gunmetal", (0.20, 0.21, 0.24), metallic=1.0, rough=0.26)
        M['seat_accent'] = make_mat("C2_SeatAccent_Blue", (0.05, 0.14, 0.40), rough=0.5)
        M['screen'] = make_mat("C2_Display", rough=0.15, emit_tex=os.path.join(TEX, "car_02_cluster_display.png"), estr=1.8)
    M['glass'] = make_mat("Shared_Glass_Tinted", (0.008, 0.014, 0.028), metallic=0.0, rough=0.02, alpha=0.56, coat=0.5)
    M['carbon'] = make_mat("Shared_Carbon_Dark", (0.014, 0.014, 0.017), metallic=0.35, rough=0.30, coat=0.5)
    M['rubber'] = make_mat("Shared_Tire_Rubber", (0.012, 0.012, 0.013), metallic=0.0, rough=0.82)
    M['disc'] = make_mat("Shared_Brake_Disc", (0.42, 0.42, 0.44), metallic=1.0, rough=0.38)
    M['head'] = make_mat("Shared_Headlight_LED", (1.0, 0.98, 0.93), rough=0.10, emission=(1.0, 0.97, 0.90), estr=2.6)
    M['tail'] = make_mat("Shared_Taillight_Red", (0.35, 0.01, 0.01), rough=0.15, emission=(1.0, 0.02, 0.02), estr=3.0)
    M['blue'] = make_mat("Shared_Accent_Blue", (0.02, 0.10, 0.55), rough=0.2, emission=(0.06, 0.38, 1.0), estr=4.0)
    M['chrome'] = make_mat("Shared_Metal_Chrome", (0.80, 0.80, 0.82), metallic=1.0, rough=0.08)
    M['interior'] = make_mat("Shared_Interior_Dark", (0.032, 0.032, 0.036), rough=0.62)
    M['seat'] = make_mat("Shared_Seat_Leather", (0.038, 0.036, 0.033), rough=0.48, coat=0.2)
    return M


# ---------------------------------------------------------------- mesh primitives
def smooth_angle(ob, deg=38):
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in bm.faces:
        f.smooth = True
    lim = rad(deg)
    for e in bm.edges:
        if len(e.link_faces) == 2:
            try:
                ang = e.calc_face_angle()
            except Exception:
                ang = 0.0
            if ang > lim:
                e.smooth = False
        else:
            e.smooth = False
    bm.to_mesh(me)
    bm.free()
    me.update()


def recalc_normals(ob):
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.update()


def mesh_obj(name, verts, faces, mat, uv=None, coll=None, parent=None, do_smooth=True, sharp=38, lod=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uv is not None:
        uvl = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                uvl.data[li].uv = uv[vi]
    me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if mat:
        me.materials.append(mat)
    if parent:
        ob.parent = parent
    if do_smooth:
        smooth_angle(ob, sharp)
    ob["lod"] = lod
    return ob


def box(name, center, size, mat, coll, parent=None, bevel=0.0, segs=2, rot=(0, 0, 0), lod=0, sharp=38):
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    verts = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = mesh_obj(name, verts, faces, mat, coll=coll, parent=parent, do_smooth=False, lod=lod)
    ob.location = center
    ob.rotation_euler = rot
    if bevel > 0:
        m = ob.modifiers.new("Bevel", 'BEVEL')
        m.width = bevel
        m.segments = segs
        m.limit_method = 'ANGLE'
        m.angle_limit = rad(40)
        apply_mod(ob, m)
    smooth_angle(ob, sharp)
    return ob


def cylinder(name, center, radius, depth, mat, coll, parent=None, axis='Z', segs=24,
             bevel=0.0, rot=None, lod=0, sharp=38, cap=True, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs,
                          radius1=radius, radius2=(radius if r2 is None else r2), depth=depth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    me.materials.append(mat)
    ob.location = center
    if rot is not None:
        ob.rotation_euler = rot
    elif axis == 'X':
        ob.rotation_euler = (0, PI / 2, 0)
    elif axis == 'Y':
        ob.rotation_euler = (PI / 2, 0, 0)
    if bevel > 0:
        m = ob.modifiers.new("Bevel", 'BEVEL')
        m.width = bevel
        m.segments = 2
        m.limit_method = 'ANGLE'
        m.angle_limit = rad(40)
        apply_mod(ob, m)
    smooth_angle(ob, sharp)
    ob["lod"] = lod
    if parent:
        ob.parent = parent
    return ob


def lathe_x(name, center, profile, segs, mat, coll, parent=None, xflip=1, lod=0, sharp=38):
    """Revolve a closed (r, x) profile around the X axis at center."""
    n = len(profile)
    verts = []
    faces = []
    for s in range(segs):
        a = TAU * s / segs
        ca, sa = math.cos(a), math.sin(a)
        for (r, x) in profile:
            verts.append((center[0] + x * xflip, center[1] + r * ca, center[2] + r * sa))
    for s in range(segs):
        s2 = (s + 1) % segs
        for i in range(n):
            i2 = (i + 1) % n
            faces.append((s * n + i, s * n + i2, s2 * n + i2, s2 * n + i))
    ob = mesh_obj(name, verts, faces, mat, coll=coll, parent=parent, lod=lod)
    recalc_normals(ob)
    smooth_angle(ob, sharp)
    return ob


def cr_rows(keys, n=3):
    out = []
    nk = len(keys)
    for i in range(nk - 1):
        p0 = keys[max(i - 1, 0)]
        p1 = keys[i]
        p2 = keys[i + 1]
        p3 = keys[min(i + 2, nk - 1)]
        for s in range(n):
            t = s / n
            row = []
            for d in range(len(p1)):
                a, b, c, e = p0[d], p1[d], p2[d], p3[d]
                v = 0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - e) * t * t +
                           (-a + 3 * b - 3 * c + e) * t * t * t)
                row.append(v)
            out.append(row)
    out.append(list(keys[-1]))
    return out


def ring_pts(y, w, zb, zt, tumble, sq, K):
    zc = (zb + zt) / 2.0
    h = (zt - zb) / 2.0
    sqb = sq * 2.4  # lower half is squarer -> flatter floor, more vertical lower sides
    pts = []
    for i in range(K):
        t = TAU * i / K
        cx, sz = math.cos(t), math.sin(t)
        if sz >= 0:
            sx = math.copysign(abs(cx) ** (2.0 / sq), cx)
            szs = abs(sz) ** (2.0 / sq)
            x = sx * w * (1.0 - (1.0 - tumble) * szs)
            z = zc + szs * h
        else:
            sx = math.copysign(abs(cx) ** (2.0 / sqb), cx)
            szs = abs(sz) ** (2.0 / sqb)
            x = sx * w * 0.96
            z = zc - szs * h
        pts.append((x, y, z))
    return pts


def loft(name, keys, K, mat, coll, parent=None, uv=False, lod=0, nsub=3, sharp=50):
    rows = cr_rows(keys, nsub)
    R = len(rows)
    verts = []
    uvs = []
    ymin, ymax = rows[0][0], rows[-1][0]
    for (y, w, zb, zt, tum, sq) in rows:
        for i, p in enumerate(ring_pts(y, w, zb, zt, tum, sq, K)):
            verts.append(p)
            uvs.append((i / K, (y - ymin) / (ymax - ymin)))
    faces = []
    for r in range(R - 1):
        for i in range(K):
            i2 = (i + 1) % K
            faces.append((r * K + i, r * K + i2, (r + 1) * K + i2, (r + 1) * K + i))
    c0 = len(verts)
    verts.append((0, rows[0][0], (rows[0][2] + rows[0][3]) / 2))
    uvs.append((0.5, 0.0))
    for i in range(K):
        faces.append((c0, (i + 1) % K, i))
    c1 = len(verts)
    verts.append((0, rows[-1][0], (rows[-1][2] + rows[-1][3]) / 2))
    uvs.append((0.5, 1.0))
    base = (R - 1) * K
    for i in range(K):
        faces.append((c1, base + i, base + (i + 1) % K))
    ob = mesh_obj(name, verts, faces, mat, uv=uvs if uv else None, coll=coll, parent=parent,
                  do_smooth=False, lod=lod)
    recalc_normals(ob)
    smooth_angle(ob, sharp)
    ob["lod"] = lod
    return ob


def interp(vals, y):
    """vals: list of (y, value) sorted by y ascending -> linear interpolation."""
    if y <= vals[0][0]:
        return vals[0][1]
    if y >= vals[-1][0]:
        return vals[-1][1]
    for i in range(len(vals) - 1):
        a, b = vals[i], vals[i + 1]
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return a[1] + (b[1] - a[1]) * t
    return vals[-1][1]


# ---------------------------------------------------------------- wheel
def build_wheel(M, coll, root, name, cx, axle_y, R, W, side, spokes, rim_ratio, spoke_w, dish, caliper,
                lod_base=0):
    """All parts are built in wheel-LOCAL coordinates; the parent empty sits at (cx, axle_y, R)."""
    wh = new_empty(name, coll, parent=root, location=(cx, axle_y, R))
    rimR = rim_ratio * R
    Z = (0, 0, 0)
    # tire (lathe profile around X, xflip=side handles left/right)
    prof = [
        (rimR, -0.36 * W), (0.72 * R, -0.46 * W), (0.82 * R, -0.50 * W), (0.92 * R, -0.50 * W),
        (0.985 * R, -0.45 * W), (R, -0.34 * W), (R, 0.34 * W), (0.985 * R, 0.45 * W),
        (0.92 * R, 0.50 * W), (0.82 * R, 0.50 * W), (0.72 * R, 0.46 * W), (rimR, 0.36 * W),
    ]
    lathe_x(name + "_Tire", Z, prof, 30, M['rubber'], coll, parent=wh, xflip=side, lod=lod_base)
    # rim barrel (open tube)
    cylinder(name + "_RimBarrel", Z, rimR * 0.96, W * 0.72, M['rim'], coll, parent=wh,
             axis='X', segs=24, cap=False, lod=lod_base)
    # brake disc (sits inboard, visible between the spokes)
    cylinder(name + "_BrakeDisc", (-side * 0.04 * W, 0, 0), R * 0.52, 0.035, M['disc'], coll, parent=wh,
             axis='X', segs=24, lod=1)
    # caliper
    ang = 1.05 if side > 0 else -0.35
    rc = 0.44 * R
    box(name + "_Caliper", (side * 0.05 * W, rc * math.cos(ang), rc * math.sin(ang)),
        (0.07, 0.15 * R, 0.24 * R), caliper, coll, parent=wh, bevel=0.02, rot=(ang, 0, 0), lod=1)
    # rim lip
    lip_prof = []
    for i in range(8):
        a = TAU * i / 8
        lip_prof.append((rimR * 1.0 + 0.028 * R * math.cos(a), 0.44 * W + 0.028 * R * math.sin(a)))
    lathe_x(name + "_RimLip", Z, lip_prof, 28, M['rim'], coll, parent=wh, xflip=side, lod=lod_base)
    # spokes
    x_sp = side * dish * W
    rc_len = 0.5 * (0.14 * R + rimR)
    sp_len = rimR - 0.14 * R + 0.02 * R
    for k in range(spokes):
        a = TAU * k / spokes + 0.3
        box(name + "_Spoke%d" % k,
            (x_sp, rc_len * math.cos(a), rc_len * math.sin(a)),
            (0.055, sp_len, spoke_w * R), M['rim'], coll, parent=wh,
            bevel=0.012, rot=(a, 0, 0), lod=lod_base)
    # hub
    cylinder(name + "_Hub", (side * (dish + 0.05) * W, 0, 0), 0.16 * R, 0.07, M['rim'], coll,
             parent=wh, axis='X', segs=18, bevel=0.012, lod=1)
    return wh


# ---------------------------------------------------------------- CAR 01
BODY1 = [
    (-2.30, 0.66, 0.34, 0.66, 0.94, 3.2),
    (-2.20, 0.84, 0.24, 0.77, 0.92, 3.2),
    (-1.95, 0.95, 0.17, 0.82, 0.93, 3.2),
    (-1.60, 1.00, 0.14, 0.84, 0.93, 3.2),
    (-1.38, 1.01, 0.13, 0.84, 0.93, 3.2),
    (-0.95, 0.97, 0.12, 0.78, 0.93, 3.2),
    (-0.45, 0.93, 0.12, 0.72, 0.93, 3.2),
    (0.10, 0.92, 0.12, 0.70, 0.93, 3.2),
    (0.65, 0.94, 0.12, 0.72, 0.93, 3.2),
    (1.10, 0.98, 0.13, 0.75, 0.93, 3.2),
    (1.38, 1.01, 0.14, 0.77, 0.93, 3.2),
    (1.75, 0.96, 0.16, 0.70, 0.93, 3.2),
    (2.02, 0.88, 0.19, 0.58, 0.92, 3.2),
    (2.22, 0.78, 0.24, 0.45, 0.94, 3.2),
    (2.34, 0.56, 0.31, 0.35, 0.94, 3.2),
]
GH1 = [
    (-1.46, 0.52, 0.50, 0.70, 0.62, 2.5),
    (-1.20, 0.62, 0.50, 0.83, 0.62, 2.5),
    (-0.85, 0.67, 0.50, 0.98, 0.62, 2.5),
    (-0.50, 0.69, 0.50, 1.08, 0.62, 2.5),
    (-0.15, 0.69, 0.50, 1.10, 0.62, 2.5),
    (0.15, 0.70, 0.50, 1.03, 0.62, 2.5),
    (0.45, 0.72, 0.50, 0.88, 0.62, 2.5),
    (0.72, 0.75, 0.50, 0.72, 0.62, 2.5),
]
CAR1 = dict(
    name="Car01", root="Car01_Vortexa_V1", R_f=0.335, R_r=0.355, W_f=0.27, W_r=0.32,
    ax_f=1.38, ax_r=-1.38, tr_f=0.855, tr_r=0.865, arch_f=0.375, arch_r=0.40,
    body=BODY1, gh=GH1, K=24,
)


def build_car1(M, coll):
    S = CAR1
    root = new_empty(S['root'], coll)
    root["vehicle"] = "Vortexa V1 Exotic Supercar"
    # ---- body + wheel arches
    body = loft("C1_Body", S['body'], S['K'], M['paint'], coll, parent=root, uv=True, lod=0, nsub=3)
    # cut wheel arches on the coarse mesh, then smooth with subsurf
    for (sx, ay, ar) in ((1, S['ax_f'], S['arch_f']), (-1, S['ax_f'], S['arch_f']),
                         (1, S['ax_r'], S['arch_r']), (-1, S['ax_r'], S['arch_r'])):
        cut = cylinder("C1_ArchCutter", (sx * 0.885, ay, S['R_f'] if ay > 0 else S['R_r']),
                       ar, 0.73, M['carbon'], coll, axis='X', segs=26)
        bm = body.modifiers.new("Arch", 'BOOLEAN')
        bm.operation = 'DIFFERENCE'
        bm.solver = 'EXACT'
        bm.object = cut
        apply_mod(body, bm)
        bpy.data.objects.remove(cut, do_unlink=True)
    # cockpit opening (dark interior tub visible through the canopy)
    cutc = box("C1_CabinCutter", (0, -0.25, 0.95), (1.32, 1.74, 0.90), M['carbon'], coll, bevel=0.10, segs=3, lod=2)
    bmc = body.modifiers.new("Cabin", 'BOOLEAN')
    bmc.operation = 'DIFFERENCE'
    bmc.solver = 'EXACT'
    bmc.object = cutc
    apply_mod(body, bmc)
    bpy.data.objects.remove(cutc, do_unlink=True)
    sub = body.modifiers.new("Subsurf", 'SUBSURF')
    sub.levels = 1
    sub.render_levels = 1
    apply_mod(body, sub)
    # ---- greenhouse (tinted canopy)
    loft("C1_Glass_Canopy", S['gh'], S['K'], M['glass'], coll, parent=root, lod=0, nsub=3, sharp=60)
    # ---- aero / exterior details
    box("C1_Splitter", (0, 2.24, 0.132), (1.62, 0.24, 0.042), M['carbon'], coll, parent=root, bevel=0.016, lod=1)
    for s in (-1, 1):
        box("C1_SplitterFin", (s * 0.79, 2.23, 0.16), (0.03, 0.22, 0.09), M['carbon'], coll, parent=root,
            bevel=0.01, lod=2)
        box("C1_SideSkirt", (s * 0.905, 0.0, 0.14), (0.09, 1.82, 0.09), M['carbon'], coll, parent=root,
            bevel=0.022, lod=1)
    # diffuser + fins + exhausts
    box("C1_Diffuser", (0, -2.22, 0.27), (1.36, 0.36, 0.15), M['carbon'], coll, parent=root,
        bevel=0.02, rot=(rad(-12), 0, 0), lod=1)
    for i in range(5):
        x = -0.52 + i * 0.26
        box("C1_DiffFin%d" % i, (x, -2.31, 0.245), (0.026, 0.30, 0.15), M['carbon'], coll, parent=root,
            rot=(rad(-12), 0, 0), lod=2)
    for s in (-1, 1):
        cylinder("C1_Exhaust", (s * 0.31, -2.36, 0.43), 0.055, 0.20, M['chrome'], coll, parent=root,
                 axis='Y', segs=18, lod=1)
        cylinder("C1_ExhaustInner", (s * 0.31, -2.44, 0.43), 0.043, 0.04, M['carbon'], coll, parent=root,
                 axis='Y', segs=16, lod=2)
    # rear wing
    box("C1_SpoilerBlade", (0, -2.08, 1.015), (1.56, 0.36, 0.05), M['carbon'], coll, parent=root,
        bevel=0.02, rot=(rad(-8), 0, 0), lod=1)
    for s in (-1, 1):
        box("C1_SpoilerEnd", (s * 0.78, -2.08, 1.02), (0.032, 0.36, 0.11), M['carbon'], coll, parent=root,
            bevel=0.01, rot=(rad(-8), 0, 0), lod=2)
        box("C1_SpoilerPost", (s * 0.52, -2.02, 0.89), (0.05, 0.17, 0.25), M['carbon'], coll, parent=root,
            bevel=0.012, rot=(rad(-14), 0, 0), lod=2)
    # mirrors
    for s in (-1, 1):
        box("C1_MirrorStalk", (s * 0.80, 0.78, 0.735), (0.14, 0.05, 0.028), M['carbon'], coll, parent=root,
            bevel=0.01, lod=2)
        box("C1_MirrorPod", (s * 0.875, 0.77, 0.775), (0.15, 0.10, 0.07), M['paint'], coll, parent=root,
            bevel=0.032, segs=3, lod=2)
    # headlights: slim LED slits flush with the nose surface
    for s in (-1, 1):
        box("C1_HeadlightHouse", (s * 0.52, 2.035, 0.538), (0.36, 0.11, 0.05), M['carbon'], coll, parent=root,
            bevel=0.012, rot=(rad(-33), 0, rad(-6 * s)), lod=2)
        box("C1_HeadlightLED", (s * 0.52, 2.042, 0.562), (0.30, 0.065, 0.02), M['head'], coll, parent=root,
            bevel=0.008, rot=(rad(-33), 0, rad(-6 * s)), lod=1)
    # taillights
    for s in (-1, 1):
        box("C1_Taillight", (s * 0.40, -2.275, 0.68), (0.44, 0.055, 0.048), M['tail'], coll, parent=root,
            bevel=0.012, rot=(0, 0, rad(4 * s)), lod=1)
    box("C1_TaillightBar", (0, -2.29, 0.68), (0.44, 0.04, 0.025), M['tail'], coll, parent=root, bevel=0.008, lod=2)
    box("C1_RearPanel", (0, -2.283, 0.575), (1.26, 0.05, 0.18), M['carbon'], coll, parent=root, bevel=0.02, lod=2)
    # ---- interior
    box("INT_C1_Floor", (0, -0.25, 0.485), (1.30, 1.70, 0.05), M['interior'], coll, parent=root, bevel=0.02, lod=2)
    box("INT_C1_Dash", (0, 0.42, 0.71), (1.30, 0.40, 0.22), M['interior'], coll, parent=root, bevel=0.06, lod=2)
    box("INT_C1_DashPad", (0, 0.33, 0.835), (1.24, 0.26, 0.05), M['carbon'], coll, parent=root, bevel=0.03, lod=2)
    box("INT_C1_Cluster", (-0.36, 0.222, 0.79), (0.36, 0.025, 0.13), M['screen'], coll, parent=root,
        rot=(rad(-20), 0, 0), lod=2)
    # steering assembly on a rotated mount
    mount = new_empty("INT_C1_SteeringMount", coll, parent=root, location=(-0.36, 0.11, 0.745))
    mount.rotation_mode = 'QUATERNION'
    mount.rotation_quaternion = Vector((0, -0.94, 0.34)).to_track_quat('X', 'Z')
    sp = []
    for i in range(8):
        a = TAU * i / 8
        sp.append((0.17 + 0.024 * math.cos(a), 0.024 * math.sin(a)))
    lathe_x("INT_C1_SteeringWheel", (0, 0, 0), sp, 26, M['interior'], coll, parent=mount, lod=2)
    cylinder("INT_C1_SteerHub", (-0.01, 0, 0), 0.052, 0.055, M['carbon'], coll, parent=mount, axis='X', segs=18, lod=2)
    box("INT_C1_SteerSpokeL", (0.01, 0.105, 0), (0.028, 0.13, 0.038), M['interior'], coll, parent=mount, bevel=0.008, lod=2)
    box("INT_C1_SteerSpokeR", (0.01, -0.105, 0), (0.028, 0.13, 0.038), M['interior'], coll, parent=mount, bevel=0.008, lod=2)
    box("INT_C1_SteerSpokeB", (0.01, 0, -0.105), (0.028, 0.038, 0.13), M['interior'], coll, parent=mount, bevel=0.008, lod=2)
    # seats
    for s in (-1, 1):
        x = 0.36 * s
        box("INT_C1_SeatBase", (x, -0.30, 0.545), (0.44, 0.50, 0.13), M['seat'], coll, parent=root, bevel=0.055, lod=2)
        box("INT_C1_SeatBack", (x, -0.575, 0.73), (0.44, 0.13, 0.48), M['seat'], coll, parent=root,
            bevel=0.055, rot=(rad(14), 0, 0), lod=2)
        box("INT_C1_Headrest", (x, -0.655, 0.93), (0.23, 0.10, 0.11), M['seat'], coll, parent=root,
            bevel=0.04, rot=(rad(14), 0, 0), lod=2)
        box("INT_C1_SeatStripe", (x, -0.512, 0.73), (0.14, 0.02, 0.40), M['seat_accent'], coll, parent=root,
            bevel=0.008, rot=(rad(14), 0, 0), lod=2)
    box("INT_C1_Console", (0, 0.05, 0.585), (0.24, 1.0, 0.15), M['carbon'], coll, parent=root, bevel=0.04, lod=2)
    box("INT_C1_Armrest", (0, -0.30, 0.685), (0.22, 0.34, 0.07), M['interior'], coll, parent=root, bevel=0.03, lod=2)
    cylinder("INT_C1_Shifter", (0, 0.22, 0.70), 0.028, 0.10, M['chrome'], coll, parent=root, segs=14, lod=2)
    for s in (-1, 1):
        box("INT_C1_DoorPanel", (s * 0.63, -0.30, 0.60), (0.05, 0.85, 0.24), M['interior'], coll, parent=root,
            bevel=0.02, lod=2)
        box("INT_C1_DoorArm", (s * 0.615, -0.25, 0.70), (0.06, 0.45, 0.05), M['carbon'], coll, parent=root,
            bevel=0.02, lod=2)
    # ---- wheels
    for s, nm in ((1, "FR"), (-1, "FL")):
        build_wheel(M, coll, root, "Wheel_" + nm, S['tr_f'] * s, S['ax_f'], S['R_f'], S['W_f'], s,
                    spokes=7, rim_ratio=0.68, spoke_w=0.085, dish=0.32, caliper=M['caliper'])
    for s, nm in ((1, "RR"), (-1, "RL")):
        build_wheel(M, coll, root, "Wheel_" + nm, S['tr_r'] * s, S['ax_r'], S['R_r'], S['W_r'], s,
                    spokes=7, rim_ratio=0.68, spoke_w=0.085, dish=0.32, caliper=M['caliper'])
    return root, ("C1_Vortexa_V1", "Vortexa V1")


# ---------------------------------------------------------------- CAR 02
BODY2 = [
    (-2.22, 0.76, 0.34, 0.82, 0.94, 3.6),
    (-2.08, 0.94, 0.23, 0.91, 0.93, 3.6),
    (-1.70, 1.01, 0.15, 0.94, 0.92, 3.6),
    (-1.34, 1.03, 0.13, 0.94, 0.92, 3.6),
    (-0.85, 0.99, 0.12, 0.86, 0.92, 3.6),
    (-0.30, 0.96, 0.12, 0.80, 0.92, 3.6),
    (0.25, 0.96, 0.12, 0.80, 0.92, 3.6),
    (0.80, 0.98, 0.13, 0.83, 0.92, 3.6),
    (1.34, 1.03, 0.14, 0.86, 0.92, 3.6),
    (1.72, 0.99, 0.16, 0.82, 0.92, 3.6),
    (2.00, 0.90, 0.18, 0.73, 0.93, 3.6),
    (2.16, 0.80, 0.22, 0.61, 0.94, 3.6),
    (2.25, 0.64, 0.28, 0.50, 0.94, 3.6),
]
GH2 = [
    (-1.50, 0.50, 0.52, 0.78, 0.66, 3.0),
    (-1.28, 0.60, 0.52, 0.92, 0.66, 3.0),
    (-0.95, 0.65, 0.52, 1.08, 0.66, 3.0),
    (-0.60, 0.67, 0.52, 1.20, 0.66, 3.0),
    (-0.20, 0.68, 0.52, 1.22, 0.66, 3.0),
    (0.12, 0.69, 0.52, 1.15, 0.66, 3.0),
    (0.45, 0.71, 0.52, 0.99, 0.66, 3.0),
    (0.74, 0.74, 0.52, 0.82, 0.66, 3.0),
]
CAR2 = dict(
    name="Car02", root="Car02_Obsidian_GT", R_f=0.36, R_r=0.36, W_f=0.30, W_r=0.34,
    ax_f=1.34, ax_r=-1.34, tr_f=0.87, tr_r=0.88, arch_f=0.42, arch_r=0.42,
    body=BODY2, gh=GH2, K=24,
    top=[(k[0], k[3]) for k in BODY2],
)


def build_car2(M, coll):
    S = CAR2
    root = new_empty(S['root'], coll)
    root["vehicle"] = "Obsidian GT Track Coupe"
    top = S['top']
    body = loft("C2_Body", S['body'], S['K'], M['paint'], coll, parent=root, uv=True, lod=0, nsub=3)
    for (sx, ay, ar) in ((1, S['ax_f'], S['arch_f']), (-1, S['ax_f'], S['arch_f']),
                         (1, S['ax_r'], S['arch_r']), (-1, S['ax_r'], S['arch_r'])):
        cut = cylinder("C2_ArchCutter", (sx * 0.885, ay, S['R_f']), ar, 0.73, M['carbon'], coll, axis='X', segs=26)
        bm = body.modifiers.new("Arch", 'BOOLEAN')
        bm.operation = 'DIFFERENCE'
        bm.solver = 'EXACT'
        bm.object = cut
        apply_mod(body, bm)
        bpy.data.objects.remove(cut, do_unlink=True)
    cutc = box("C2_CabinCutter", (0, -0.28, 0.98), (1.36, 1.86, 0.92), M['carbon'], coll, bevel=0.10, segs=3, lod=2)
    bmc = body.modifiers.new("Cabin", 'BOOLEAN')
    bmc.operation = 'DIFFERENCE'
    bmc.solver = 'EXACT'
    bmc.object = cutc
    apply_mod(body, bmc)
    bpy.data.objects.remove(cutc, do_unlink=True)
    sub = body.modifiers.new("Subsurf", 'SUBSURF')
    sub.levels = 1
    sub.render_levels = 1
    apply_mod(body, sub)
    loft("C2_Glass_Canopy", S['gh'], S['K'], M['glass'], coll, parent=root, lod=0, nsub=3, sharp=60)
    # aero
    box("C2_Splitter", (0, 2.20, 0.135), (1.88, 0.38, 0.05), M['carbon'], coll, parent=root, bevel=0.018, lod=1)
    for s in (-1, 1):
        box("C2_SplitterFin", (s * 0.90, 2.16, 0.17), (0.03, 0.30, 0.11), M['carbon'], coll, parent=root,
            bevel=0.01, lod=2)
        box("C2_SideSkirt", (s * 0.935, 0.0, 0.14), (0.09, 1.90, 0.10), M['carbon'], coll, parent=root,
            bevel=0.022, lod=1)
        # hood vents
        box("C2_HoodVent", (s * 0.33, 1.72, interp(top, 1.72) + 0.001), (0.20, 0.30, 0.016), M['carbon'], coll,
            parent=root, bevel=0.006, rot=(rad(-11), 0, 0), lod=2)
    box("C2_Diffuser", (0, -2.16, 0.26), (1.44, 0.34, 0.15), M['carbon'], coll, parent=root,
        bevel=0.02, rot=(rad(-11), 0, 0), lod=1)
    for i in range(5):
        x = -0.56 + i * 0.28
        box("C2_DiffFin%d" % i, (x, -2.25, 0.235), (0.026, 0.30, 0.15), M['carbon'], coll, parent=root,
            rot=(rad(-11), 0, 0), lod=2)
    for s in (-1, 1):
        cylinder("C2_Exhaust", (s * 0.25, -2.30, 0.365), 0.06, 0.22, M['chrome'], coll, parent=root,
                 axis='Y', segs=18, lod=1)
        cylinder("C2_ExhaustInner", (s * 0.25, -2.385, 0.365), 0.047, 0.04, M['carbon'], coll, parent=root,
                 axis='Y', segs=16, lod=2)
    # big rear wing with end plates
    box("C2_WingBlade", (0, -2.12, 1.14), (1.74, 0.38, 0.05), M['carbon'], coll, parent=root,
        bevel=0.02, rot=(rad(-9), 0, 0), lod=1)
    for s in (-1, 1):
        box("C2_WingEndPlate", (s * 0.875, -2.12, 1.135), (0.035, 0.46, 0.19), M['carbon'], coll, parent=root,
            bevel=0.012, rot=(rad(-9), 0, 0), lod=2)
        box("C2_WingPost", (s * 0.48, -2.03, 0.99), (0.055, 0.21, 0.30), M['carbon'], coll, parent=root,
            bevel=0.012, rot=(rad(-13), 0, 0), lod=2)
    # mirrors
    for s in (-1, 1):
        box("C2_MirrorStalk", (s * 0.89, 0.82, 0.85), (0.13, 0.05, 0.028), M['carbon'], coll, parent=root,
            bevel=0.01, lod=2)
        box("C2_MirrorPod", (s * 0.965, 0.80, 0.895), (0.16, 0.11, 0.075), M['carbon'], coll, parent=root,
            bevel=0.035, segs=3, lod=2)
    # front grille + side intakes
    box("C2_Grille", (0, 2.19, 0.39), (0.92, 0.10, 0.22), M['carbon'], coll, parent=root, bevel=0.03, lod=2)
    for s in (-1, 1):
        box("C2_SideIntake", (s * 0.685, 2.115, 0.40), (0.32, 0.12, 0.22), M['carbon'], coll, parent=root,
            bevel=0.02, rot=(0, 0, rad(-28 * s)), lod=2)
    # round headlights with blue accent rings (2 per side)
    hdir = Vector((0, 0.70, 0.71)).normalized()
    for s in (-1, 1):
        for (lx, ly, rr) in ((0.50, 2.135, 0.085), (0.70, 2.00, 0.075)):
            lz = interp(top, ly) + 0.004
            pos = Vector((s * lx, ly, lz))
            hou = cylinder("C2_HeadHouse", pos - hdir * 0.01, rr + 0.022, 0.07, M['carbon'], coll, parent=root,
                           segs=20, lod=2)
            hou.rotation_mode = 'QUATERNION'
            hou.rotation_quaternion = hdir.to_track_quat('Z', 'Y')
            lens = cylinder("C2_HeadLens", pos + hdir * 0.024, rr, 0.03, M['head'], coll, parent=root,
                            segs=20, lod=1)
            lens.rotation_mode = 'QUATERNION'
            lens.rotation_quaternion = hdir.to_track_quat('Z', 'Y')
            ring_prof = []
            for i in range(8):
                a = TAU * i / 8
                ring_prof.append((rr + 0.012 + 0.011 * math.cos(a), 0.011 * math.sin(a)))
            ring = lathe_x("C2_HeadRing", (0, 0, 0), ring_prof, 22, M['blue'], coll, parent=root, lod=1)
            ring.location = pos + hdir * 0.036
            ring.rotation_mode = 'QUATERNION'
            ring.rotation_quaternion = hdir.to_track_quat('X', 'Z')
    # rear lamps: round red with dark housings + small blue rings
    rdir = Vector((0, -1.0, 0.08)).normalized()
    for s in (-1, 1):
        for (lx, lz, rr) in ((0.46, 0.775, 0.065), (0.65, 0.765, 0.055)):
            pos = Vector((s * lx, -2.205, lz))
            hou = cylinder("C2_TailHouse", pos - rdir * 0.01, rr + 0.02, 0.06, M['carbon'], coll, parent=root,
                           segs=18, lod=2)
            hou.rotation_mode = 'QUATERNION'
            hou.rotation_quaternion = rdir.to_track_quat('Z', 'Y')
            lens = cylinder("C2_TailLens", pos + rdir * 0.02, rr, 0.03, M['tail'], coll, parent=root, segs=18, lod=1)
            lens.rotation_mode = 'QUATERNION'
            lens.rotation_quaternion = rdir.to_track_quat('Z', 'Y')
    box("C2_RearPanel", (0, -2.20, 0.775), (1.0, 0.05, 0.16), M['carbon'], coll, parent=root, bevel=0.02, lod=2)
    # ---- interior (2+2)
    box("INT_C2_Floor", (0, -0.28, 0.50), (1.34, 1.82, 0.05), M['interior'], coll, parent=root, bevel=0.02, lod=2)
    box("INT_C2_Dash", (0, 0.42, 0.75), (1.32, 0.42, 0.24), M['interior'], coll, parent=root, bevel=0.06, lod=2)
    box("INT_C2_DashPad", (0, 0.32, 0.885), (1.26, 0.26, 0.05), M['carbon'], coll, parent=root, bevel=0.03, lod=2)
    box("INT_C2_Cluster", (-0.36, 0.215, 0.855), (0.38, 0.025, 0.14), M['screen'], coll, parent=root,
        rot=(rad(-20), 0, 0), lod=2)
    mount = new_empty("INT_C2_SteeringMount", coll, parent=root, location=(-0.36, 0.10, 0.79))
    mount.rotation_mode = 'QUATERNION'
    mount.rotation_quaternion = Vector((0, -0.94, 0.34)).to_track_quat('X', 'Z')
    sp = []
    for i in range(8):
        a = TAU * i / 8
        sp.append((0.175 + 0.026 * math.cos(a), 0.026 * math.sin(a)))
    lathe_x("INT_C2_SteeringWheel", (0, 0, 0), sp, 26, M['interior'], coll, parent=mount, lod=2)
    cylinder("INT_C2_SteerHub", (-0.01, 0, 0), 0.055, 0.055, M['carbon'], coll, parent=mount, axis='X', segs=18, lod=2)
    box("INT_C2_SteerSpokeL", (0.01, 0.108, 0), (0.028, 0.135, 0.04), M['interior'], coll, parent=mount, bevel=0.008, lod=2)
    box("INT_C2_SteerSpokeR", (0.01, -0.108, 0), (0.028, 0.135, 0.04), M['interior'], coll, parent=mount, bevel=0.008, lod=2)
    box("INT_C2_SteerSpokeB", (0.01, 0, -0.108), (0.028, 0.04, 0.135), M['interior'], coll, parent=mount, bevel=0.008, lod=2)
    for s in (-1, 1):
        x = 0.38 * s
        box("INT_C2_SeatBase", (x, -0.28, 0.57), (0.46, 0.50, 0.13), M['seat'], coll, parent=root, bevel=0.055, lod=2)
        box("INT_C2_SeatBack", (x, -0.56, 0.78), (0.46, 0.13, 0.52), M['seat'], coll, parent=root,
            bevel=0.055, rot=(rad(14), 0, 0), lod=2)
        box("INT_C2_Headrest", (x, -0.645, 1.00), (0.24, 0.10, 0.12), M['seat'], coll, parent=root,
            bevel=0.04, rot=(rad(14), 0, 0), lod=2)
        box("INT_C2_SeatStripe", (x, -0.498, 0.78), (0.15, 0.02, 0.42), M['seat_accent'], coll, parent=root,
            bevel=0.008, rot=(rad(14), 0, 0), lod=2)
    # rear bench (2+2)
    box("INT_C2_RearBench", (0, -0.95, 0.61), (1.02, 0.28, 0.13), M['seat'], coll, parent=root, bevel=0.05, lod=2)
    box("INT_C2_RearBack", (0, -1.12, 0.77), (1.02, 0.11, 0.40), M['seat'], coll, parent=root,
        bevel=0.05, rot=(rad(16), 0, 0), lod=2)
    box("INT_C2_Console", (0, 0.05, 0.615), (0.25, 1.0, 0.15), M['carbon'], coll, parent=root, bevel=0.04, lod=2)
    box("INT_C2_Armrest", (0, -0.30, 0.725), (0.23, 0.36, 0.075), M['interior'], coll, parent=root, bevel=0.03, lod=2)
    cylinder("INT_C2_Shifter", (0, 0.22, 0.74), 0.03, 0.11, M['chrome'], coll, parent=root, segs=14, lod=2)
    for s in (-1, 1):
        box("INT_C2_DoorPanel", (s * 0.65, -0.30, 0.62), (0.05, 0.86, 0.26), M['interior'], coll, parent=root,
            bevel=0.02, lod=2)
        box("INT_C2_DoorArm", (s * 0.635, -0.25, 0.73), (0.06, 0.46, 0.055), M['carbon'], coll, parent=root,
            bevel=0.02, lod=2)
    # ---- wheels
    for s, nm in ((1, "FR"), (-1, "FL")):
        build_wheel(M, coll, root, "Wheel_" + nm, S['tr_f'] * s, S['ax_f'], S['R_f'], S['W_f'], s,
                    spokes=10, rim_ratio=0.70, spoke_w=0.052, dish=0.30, caliper=M['caliper'])
    for s, nm in ((1, "RR"), (-1, "RL")):
        build_wheel(M, coll, root, "Wheel_" + nm, S['tr_r'] * s, S['ax_r'], S['R_r'], S['W_r'], s,
                    spokes=10, rim_ratio=0.70, spoke_w=0.052, dish=0.30, caliper=M['caliper'])
    return root, ("C2_Obsidian_GT", "Obsidian GT")


# ---------------------------------------------------------------- LOD + export
def tri_count(ob):
    return sum(max(0, len(p.vertices) - 2) for p in ob.data.polygons)


def make_lod(src_root, src_coll, idx, level, ratio, new_root_name):
    coll = new_collection("Car%d_LOD%d" % (idx, level))
    nroot = new_empty(new_root_name, coll)
    nroot["lod_level"] = level
    mapping = {src_root: nroot}
    for ob in list(src_coll.objects):
        if ob is src_root:
            continue
        if ob.parent not in mapping:
            continue
        lv = int(ob.get("lod", 0))
        if level >= 1 and lv > 1:
            continue
        if level >= 2 and lv > 0:
            continue
        nb = ob.copy()
        mapping[ob] = nb
        coll.objects.link(nb)
        nb.parent = mapping[ob.parent]
        if ob.type == 'MESH':
            nb.data = ob.data.copy()
            dec = nb.modifiers.new("Decimate", 'DECIMATE')
            dec.ratio = ratio
            apply_mod(nb, dec)
    return nroot, coll


def export_glb(root, path):
    bpy.ops.object.select_all(action='DESELECT')

    def sel(o):
        o.hide_set(False)
        o.select_set(True)
        for c in o.children:
            sel(c)

    sel(root)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True)
    print("EXPORTED", path, os.path.getsize(path))


def coll_stats(coll):
    tris = 0
    objs = 0
    for ob in coll.objects:
        if ob.type == 'MESH':
            tris += tri_count(ob)
            objs += 1
    return tris, objs


# ---------------------------------------------------------------- stage + renders
def setup_stage():
    st = new_collection("Stage")
    sc = bpy.context.scene
    # world (Nishita sky)
    w = bpy.data.worlds.new("VivoWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'NISHITA'
    sky.sun_elevation = rad(38)
    sky.sun_rotation = rad(-35)
    sky.altitude = 10.0
    sky.air_density = 1.2
    sky.dust_density = 1.6
    try:
        sky.sun_disc = False
    except Exception:
        pass
    nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.26
    # sun lamp
    sd = bpy.data.lights.new("Sun", 'SUN')
    sd.energy = 2.8
    sd.angle = rad(3.0)
    sd.color = (1.0, 0.96, 0.90)
    sun = bpy.data.objects.new("Sun", sd)
    st.objects.link(sun)
    sun.rotation_euler = (rad(50), 0, rad(-38))
    # fill area
    ad = bpy.data.lights.new("Fill", 'AREA')
    ad.energy = 300.0
    ad.size = 8.0
    ad.color = (0.85, 0.92, 1.0)
    fill = bpy.data.objects.new("Fill", ad)
    st.objects.link(fill)
    fill.location = (-6, 4, 7)
    fill.rotation_euler = (rad(38), 0, rad(-125))
    # ground
    gm = make_mat("Stage_Asphalt", (0.045, 0.048, 0.052), metallic=0.0, rough=0.42)
    verts = [(-70, -70, 0), (70, -70, 0), (70, 70, 0), (-70, 70, 0)]
    ground = mesh_obj("Stage_Ground", verts, [(0, 1, 2, 3)], gm, coll=st, do_smooth=False)
    ground.location = (0, 0, -0.002)
    # camera
    cd = bpy.data.cameras.new("Cam")
    cd.lens = 55
    cam = bpy.data.objects.new("Cam", cd)
    st.objects.link(cam)
    sc.camera = cam
    # render settings
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'GPU'
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 12
    sc.cycles.glossy_bounces = 4
    sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = -0.30
    return cam, st


def render_view(cam, loc, target, lens, out, res=(1280, 720), samples=48, top=False):
    sc = bpy.context.scene
    cam.location = loc
    if top:
        cam.rotation_mode = 'XYZ'
        cam.rotation_euler = (0, 0, 0)
    else:
        cam.rotation_mode = 'XYZ'
        d = Vector(target) - Vector(loc)
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.cycles.samples = samples
    sc.render.filepath = os.path.join(REN, out)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("RENDER %s %.1fs" % (out, time.time() - t0))


def render_car_set(cam, idx, S):
    pre = "car_01" if idx == 1 else "car_02"
    render_view(cam, (4.4, 6.2, 2.15), (0, 0.05, 0.50), 52, pre + "_front34.png", samples=56)
    render_view(cam, (10.8, 0.0, 1.10), (0, 0.0, 0.58), 60, pre + "_side.png", res=(1440, 720))
    render_view(cam, (-2.0, -8.4, 2.2), (0, -0.10, 0.55), 55, pre + "_rear.png", samples=56)
    render_view(cam, (0, 0.0, 13.2), (0, 0, 0.5), 52, pre + "_top.png", res=(720, 1280), top=True)
    render_view(cam, (2.55, S['ax_f'] + 1.25, 0.66), (S['tr_f'], S['ax_f'], S['R_f']), 78, pre + "_wheel.png")
    # interior showcase = cutaway (hide glass canopy + roof panel so the cabin is visible)
    hidden = []
    for ob in bpy.data.objects:
        if "Glass_Canopy" in ob.name:
            hidden.append(ob)
            ob.hide_render = True
    render_view(cam, (2.05, 1.15, 1.80), (-0.10, 0.02, 0.70), 50, pre + "_interior.png", samples=56)
    for ob in hidden:
        ob.hide_render = False


# ---------------------------------------------------------------- process
def bbox_of(coll):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for ob in coll.objects:
        if ob.type != 'MESH' or 'lod' not in ob.keys() and not ob.name.startswith(("C1_", "C2_", "Wheel", "INT_")):
            continue
        if ob.type != 'MESH':
            continue
        if ob.name.startswith(("Stage", "Car")):
            continue
        for c in ob.bound_box:
            wc = ob.matrix_world @ Vector(c)
            mn.x = min(mn.x, wc.x); mn.y = min(mn.y, wc.y); mn.z = min(mn.z, wc.z)
            mx.x = max(mx.x, wc.x); mx.y = max(mx.y, wc.y); mx.z = max(mx.z, wc.z)
    return {"min": [round(v, 3) for v in mn], "max": [round(v, 3) for v in mx],
            "size": [round(mx[i] - mn[i], 3) for i in range(3)]}


def process_car(idx):
    S = CAR1 if idx == 1 else CAR2
    pre = "car_01" if idx == 1 else "car_02"
    reset_scene()
    enable_gpu()
    M = materials(idx)
    coll = new_collection("Car%d_LOD0" % idx)
    if idx == 1:
        root, names = build_car1(M, coll)
    else:
        root, names = build_car2(M, coll)
    sc = bpy.context.scene
    st = {"car": names[1], "S": S}
    # export LOD0
    export_glb(root, os.path.join(EXP, pre + "_lod0.glb"))
    tris0, objs0 = coll_stats(coll)
    st["lod0"] = {"tris": tris0, "mesh_objects": objs0}
    # LOD1
    r1, c1 = make_lod(root, coll, idx, 1, 0.50, "Car%d_LOD1" % idx)
    export_glb(r1, os.path.join(EXP, pre + "_lod1.glb"))
    st["lod1"] = {"tris": coll_stats(c1)[0], "mesh_objects": coll_stats(c1)[1]}
    c1.hide_render = True
    # LOD2
    r2, c2 = make_lod(root, coll, idx, 2, 0.22, "Car%d_LOD2" % idx)
    export_glb(r2, os.path.join(EXP, pre + "_lod2.glb"))
    st["lod2"] = {"tris": coll_stats(c2)[0], "mesh_objects": coll_stats(c2)[1]}
    c2.hide_render = True
    # stage + renders
    cam, stage = setup_stage()
    st["dimensions"] = bbox_of(coll)
    render_car_set(cam, idx, S)
    # extra detail: wheel arch / LOD visual checks not required; save blend
    blend_path = os.path.join(ROOT, pre + (".blend" if idx == 1 else ".blend"))
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("SAVED", blend_path)
    st["blend"] = blend_path
    return st


def combined_scene(stats):
    """Current scene holds Car02. Add Car01 again, offset both, render together."""
    reset_scene()
    enable_gpu()
    M1 = materials(1)
    M2 = materials(2)
    c1 = new_collection("Car01_LOD0")
    c2 = new_collection("Car02_LOD0")
    r1, _ = build_car1(M1, c1)
    r2, _ = build_car2(M2, c2)
    cam, stage = setup_stage()
    r1.location.x = -1.35
    r2.location.x = 1.35
    render_view(cam, (7.6, 8.6, 3.15), (0, 0.25, 0.52), 50, "both_cars.png", res=(1600, 900), samples=56)
    # top-down comparison
    render_view(cam, (0, 0, 12.5), (0, 0, 0.5), 55, "both_cars_top.png", res=(1600, 760), samples=40, top=True)


if __name__ == "__main__":
    enable_gpu()
    t0 = time.time()
    stats = {}
    if MODE in ('all', 'car1'):
        stats['car_01'] = process_car(1)
    if MODE in ('all', 'car2'):
        stats['car_02'] = process_car(2)
    if MODE == 'all':
        combined_scene(stats)
    with open(os.path.join(ROOT, "stats_%s.json" % MODE), "w") as f:
        json.dump(stats, f, indent=2)
    print("ALL DONE in %.1fs" % (time.time() - t0))
