# Renders the footer landscape: North West grassland at golden hour, with
# umbrella-thorn acacias, a farm windpump, a dam, a fence and rolling veld.
# Run: blender -b -P src/blender/veld.py -- OUT.png WIDTH HEIGHT SAMPLES [foot|head] [alpha]
# "alpha" renders the sky transparent, so the page behind it shows through as the sky.
# "foot" (default) is the footer view; "head" is a second view for page headers:
# windpump nearer and on the left, acacias on the right, sun between them.
import bpy, bmesh, math, random, sys
from mathutils import Vector, noise, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else "/tmp/veld.png"
W = int(argv[1]) if len(argv) > 1 else 3200
H = int(argv[2]) if len(argv) > 2 else 420
SAMPLES = int(argv[3]) if len(argv) > 3 else 96
VIEW = argv[4] if len(argv) > 4 else "foot"
HEAD = VIEW == "head"
ALPHA = len(argv) > 5 and argv[5] == "alpha"
random.seed(23 if HEAD else 11)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.film_transparent = ALPHA
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
sc.view_settings.exposure = -0.1

def mat(name, color, rough=0.8, metal=0.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if trans:
        p.inputs["Subsurface Weight" if "Subsurface Weight" in p.inputs else "Subsurface"].default_value = 0
        key = "Transmission Weight" if "Transmission Weight" in p.inputs else "Transmission"
        p.inputs[key].default_value = trans
    return m

def link(o):
    bpy.context.collection.objects.link(o); return o

# ---------- sky and sun (low, in front of the camera, slightly right) ----------
SUN_EL, SUN_AZ = (math.radians(3.2), math.radians(4)) if HEAD else (math.radians(2.6), math.radians(23))   # azimuth from +Y toward +X
sun_dir = Vector((math.sin(SUN_AZ) * math.cos(SUN_EL), math.cos(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL)))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]
sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"
sky.sun_elevation = SUN_EL
sky.sun_rotation = SUN_AZ
sky.altitude = 1400; sky.air_density = 1.3; sky.dust_density = 4.0; sky.ozone_density = 1.0
sky.sun_disc = True; sky.sun_size = math.radians(1.2); sky.sun_intensity = 0.35
nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.32
w.mist_settings.start = 40; w.mist_settings.depth = 2600; w.mist_settings.falloff = "QUADRATIC"

sl = bpy.data.lights.new("Sun", "SUN"); sl.energy = 4.5; sl.angle = math.radians(0.6)
sl.color = (1.0, 0.66, 0.40)
so = link(bpy.data.objects.new("Sun", sl)); so.rotation_euler = sun_dir.to_track_quat("Z", "Y").to_euler()

# ---------- camera: eye height, long lens, horizon a little below centre ----------
cd = bpy.data.cameras.new("Cam"); cd.lens = 26; cd.sensor_width = 36; cd.shift_y = 0.02; cd.clip_end = 8000
cam = link(bpy.data.objects.new("Cam", cd)); cam.location = (0, 0, 1.55)
cam.rotation_euler = (math.radians(89.3), 0, 0); sc.camera = cam

# ---------- terrain: grid remapped so it is dense near the camera ----------
def height(x, y):
    far = min(1.0, max(0.0, (y - 120) / 1800.0)) ** 1.4
    h = 0.35 * noise.noise(Vector((x / 35, y / 35, 0.3))) + 0.12 * noise.noise(Vector((x / 6, y / 6, 1.7)))
    h += far * (26 * noise.fractal(Vector((x / 900, y / 700, 2.0)), 0.6, 2.0, 3) + 10)
    return h

bpy.ops.mesh.primitive_grid_add(x_subdivisions=520, y_subdivisions=360, size=1)
ground = bpy.context.active_object; ground.name = "Ground"
bm = bmesh.new(); bm.from_mesh(ground.data)
for v in bm.verts:
    t = v.co.y + 0.5; s = v.co.x
    y = -6 + 4200 * t ** 2.3
    x = s * (180 + y * 2.2)
    v.co = Vector((x, y, height(x, y)))
bm.to_mesh(ground.data); bm.free()
for p in ground.data.polygons: p.use_smooth = True

gm = bpy.data.materials.new("Veld"); gm.use_nodes = True; n = gm.node_tree.nodes; L = gm.node_tree.links
P = n["Principled BSDF"]; P.inputs["Roughness"].default_value = 0.95
tc = n.new("ShaderNodeTexCoord")
nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.035; nz.inputs["Detail"].default_value = 8
nz2 = n.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 0.9; nz2.inputs["Detail"].default_value = 10
L.new(tc.outputs["Object"], nz.inputs["Vector"]); L.new(tc.outputs["Object"], nz2.inputs["Vector"])
ramp = n.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
cr.elements[0].color = (0.28, 0.20, 0.10, 1); cr.elements[1].color = (0.62, 0.47, 0.25, 1)
e = cr.elements.new(0.55); e.color = (0.44, 0.40, 0.20, 1)
mx = n.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.5; mx.inputs[2].default_value = 0.25
L.new(nz.outputs["Fac"], mx.inputs[0])
add = n.new("ShaderNodeMath"); add.operation = "ADD"; L.new(mx.outputs[0], add.inputs[0])
sc2 = n.new("ShaderNodeMath"); sc2.operation = "MULTIPLY"; sc2.inputs[1].default_value = 0.5; L.new(nz2.outputs["Fac"], sc2.inputs[0]); L.new(sc2.outputs[0], add.inputs[1])
L.new(add.outputs[0], ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], P.inputs["Base Color"])
bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; L.new(nz2.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], P.inputs["Normal"])
ground.data.materials.append(gm)

# grass hair, thick near the camera and fading out by ~120 m
vg = ground.vertex_groups.new(name="near")
for v in ground.data.vertices:
    d = v.co.y
    wgt = 1.0 if d < 25 else max(0.0, 1 - (d - 25) / 110)
    if wgt > 0: vg.add([v.index], wgt, "REPLACE")
ps = ground.modifiers.new("Grass", "PARTICLE_SYSTEM").particle_system.settings
ps.type = "HAIR"; ps.count = 420000; ps.hair_length = 0.55; ps.use_advanced_hair = True
ps.render_type = "PATH"; ps.child_type = "INTERPOLATED"; ps.rendered_child_count = 4; ps.child_length = 0.85
ps.length_random = 0.7; ps.factor_random = 0.25; ps.brownian_factor = 0.06
ps.root_radius = 0.6; ps.tip_radius = 0.0; ps.radius_scale = 0.006; ps.use_hair_bspline = True
ground.particle_systems[0].vertex_group_density = "near"; ground.particle_systems[0].vertex_group_length = "near"
hm = bpy.data.materials.new("Grass"); hm.use_nodes = True; hn = hm.node_tree.nodes; hl = hm.node_tree.links
HP = hn["Principled BSDF"]; HP.inputs["Roughness"].default_value = 0.7
key = "Transmission Weight" if "Transmission Weight" in HP.inputs else "Transmission"
HP.inputs[key].default_value = 0.12
hi = hn.new("ShaderNodeHairInfo"); hr = hn.new("ShaderNodeValToRGB"); c2 = hr.color_ramp
c2.elements[0].color = (0.30, 0.20, 0.08, 1); c2.elements[1].color = (0.62, 0.46, 0.22, 1)
e = c2.elements.new(0.6); e.color = (0.50, 0.46, 0.22, 1)
hl.new(hi.outputs["Random"], hr.inputs["Fac"]); hl.new(hr.outputs["Color"], HP.inputs["Base Color"])
ground.data.materials.append(hm); ps.material = 2

# ---------- umbrella-thorn acacia ----------
bark = mat("Bark", (0.07, 0.05, 0.04), 0.9)
leaf = bpy.data.materials.new("Leaf"); leaf.use_nodes = True; ln = leaf.node_tree.nodes; ll = leaf.node_tree.links
LP = ln["Principled BSDF"]; LP.inputs["Base Color"].default_value = (0.10, 0.13, 0.05, 1); LP.inputs["Roughness"].default_value = 0.8
LP.inputs[key].default_value = 0.3
tcl = ln.new("ShaderNodeTexCoord"); vn = ln.new("ShaderNodeTexNoise"); vn.inputs["Scale"].default_value = 3.2; vn.inputs["Detail"].default_value = 12; vn.inputs["Roughness"].default_value = 0.7
ll.new(tcl.outputs["Object"], vn.inputs["Vector"])
th = ln.new("ShaderNodeMath"); th.operation = "GREATER_THAN"; th.inputs[1].default_value = 0.47; ll.new(vn.outputs["Fac"], th.inputs[0])
tr = ln.new("ShaderNodeBsdfTransparent"); mixs = ln.new("ShaderNodeMixShader")
out = ln["Material Output"]
ll.new(th.outputs[0], mixs.inputs["Fac"]); ll.new(tr.outputs[0], mixs.inputs[1]); ll.new(LP.outputs[0], mixs.inputs[2]); ll.new(mixs.outputs[0], out.inputs["Surface"])
leaf.blend_method = "HASHED"

def branch(p0, p1, r0, r1, name="b"):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 2
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(1)
    mid = (p0 + p1) / 2 + Vector((random.uniform(-.3, .3), random.uniform(-.3, .3), .2))
    for bp, co, rad in ((sp.bezier_points[0], p0, r0), (sp.bezier_points[1], p1, r1)):
        bp.co = co; bp.radius = rad; bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(bark); return o

def acacia(loc, s=1.0, lean=0.0):
    parts = []
    base = Vector(loc); fork = base + Vector((lean, 0, 1.6 * s))
    parts.append(branch(base, fork, 0.22 * s, 0.17 * s))
    tops = []
    for i in range(5):
        a = i / 5 * 2 * math.pi + random.uniform(-.3, .3); r = random.uniform(1.6, 3.2) * s
        top = base + Vector((math.cos(a) * r + lean * 1.5, math.sin(a) * r * .8, random.uniform(3.8, 4.8) * s))
        parts.append(branch(fork, top, 0.12 * s, 0.05 * s)); tops.append(top)
    for k in range(34):
        t = random.choice(tops); a = random.uniform(0, 2 * math.pi); r = random.uniform(0, 1.9) * s
        c = t + Vector((math.cos(a) * r, math.sin(a) * r * .8, random.uniform(0.2, 0.75) * s))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=c)
        b = bpy.context.active_object; b.scale = (random.uniform(1.1, 1.9) * s, random.uniform(1.1, 1.7) * s, random.uniform(.32, .5) * s)
        d = b.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("c", "CLOUDS"); tx.noise_scale = 0.45; d.texture = tx; d.strength = 0.5 * s
        b.data.materials.append(leaf); parts.append(b)
    return parts

BIG = [((24, 72), 1.2, -0.3), ((-58, 118), 0.9, 0.2)] if HEAD else [((-27, 62), 1.25, 0.3), ((-18.5, 70), 0.8, -0.2)]
for (bx, by), bs, bl in BIG: acacia((bx, by, height(bx, by)), bs, bl)
WX, WY = (-30, 150) if HEAD else (30, 150)
for i in range(18):
    y = random.uniform(220, 1100); x = random.uniform(-0.9, 0.9) * (y * 0.75)
    if abs(x - WX) < 40 and y < 400: continue
    acacia((x, y, height(x, y) - 0.3), random.uniform(0.8, 1.4), random.uniform(-.4, .4))
# low bush clumps along the middle distance
for i in range(60):
    y = random.uniform(90, 500); x = random.uniform(-1, 1) * y * 0.8
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(x, y, height(x, y)))
    b = bpy.context.active_object; sz = random.uniform(.6, 1.6); b.scale = (sz * 1.6, sz * 1.2, sz * .7)
    b.data.materials.append(leaf)

# ---------- farm windpump with a round reservoir ----------
steel = mat("Steel", (0.30, 0.31, 0.32), 0.45, 0.85)
def rod(p0, p1, r, m=steel):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r, depth=d.length, location=(p0 + p1) / 2)
    o = bpy.context.active_object; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(m); return o

gz = height(WX, WY); TH = 10.5
legs = []
for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    b = Vector((WX + sx * 1.6, WY + sy * 1.6, gz)); t = Vector((WX + sx * 0.32, WY + sy * 0.32, gz + TH))
    rod(b, t, 0.075); legs.append((b, t))
levels = [0.0, 0.2, 0.42, 0.62, 0.8, 1.0]
for i, f in enumerate(levels):
    ring = [b.lerp(t, f) for b, t in legs]
    for k in range(4): rod(ring[k], ring[(k + 1) % 4], 0.035)
    if i < len(levels) - 1:
        nxt = [b.lerp(t, levels[i + 1]) for b, t in legs]
        for k in range(4):
            rod(ring[k], nxt[(k + 1) % 4], 0.018); rod(ring[(k + 1) % 4], nxt[k], 0.018)
hub = Vector((WX, WY, gz + TH + 0.35))
bpy.ops.mesh.primitive_cube_add(size=1, location=hub); hb = bpy.context.active_object; hb.scale = (0.5, 0.9, 0.45); hb.data.materials.append(steel)
face = Vector((0.45 if HEAD else -0.55, -1, 0)).normalized()          # wheel turned partly toward the camera
wc = hub + face * 0.6; R = 1.7
right = face.cross(Vector((0, 0, 1))).normalized(); upv = Vector((0, 0, 1))
for i in range(18):
    a = i / 18 * 2 * math.pi; dirv = right * math.cos(a) + upv * math.sin(a)
    p_in, p_out = wc + dirv * 0.45, wc + dirv * R
    bpy.ops.mesh.primitive_plane_add(size=1); bl = bpy.context.active_object
    bl.scale = ((R - 0.45), 0.36, 1); bl.location = (p_in + p_out) / 2
    m = Matrix((dirv, dirv.cross(face).normalized(), face)).transposed().to_4x4()
    bl.rotation_euler = (m @ Matrix.Rotation(math.radians(28), 4, "X")).to_euler(); bl.data.materials.append(steel)
    bl.modifiers.new("s", "SOLIDIFY").thickness = 0.01
for rr in (R, 0.95):
    prev = None
    for i in range(37):
        a = i / 36 * 2 * math.pi; pt = wc + (right * math.cos(a) + upv * math.sin(a)) * rr
        if prev is not None: rod(prev, pt, 0.03)
        prev = pt
tail_end = hub - face * 3.4 + Vector((0, 0, 0.1))
rod(hub, tail_end, 0.04)
bpy.ops.mesh.primitive_plane_add(size=1, location=tail_end - face * 0.5); tv = bpy.context.active_object
tv.scale = (1.4, 0.9, 1); tv.rotation_euler = Matrix((face, upv, right)).transposed().to_euler(); tv.data.materials.append(steel)
tv.modifiers.new("s", "SOLIDIFY").thickness = 0.02
rod((WX, WY, gz), hub, 0.035)
concrete = mat("Concrete", (0.42, 0.38, 0.33), 0.9)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=3.2, depth=1.3, location=(WX + (-7.5 if HEAD else 7.5), WY - 3, gz + 0.45))
tank = bpy.context.active_object; tank.data.materials.append(concrete)

# ---------- fence line ----------
wood = mat("Post", (0.18, 0.13, 0.09), 0.9)
FY = 30
for i in range(-22, 23):
    x = i * 3.2 + random.uniform(-.2, .2); z = height(x, FY)
    rod((x, FY, z - 0.1), (x + random.uniform(-.05, .05), FY, z + 1.25), 0.045, wood)
for hgt in (0.45, 0.8, 1.15):
    pts = [Vector((i * 3.2, FY, height(i * 3.2, FY) + hgt + 0.03 * math.sin(i))) for i in range(-22, 23)]
    for a, b in zip(pts, pts[1:]): rod(a, b, 0.006, steel)

# ---------- compositor: haze on distance ----------
sc.view_layers[0].use_pass_mist = True
sc.use_nodes = True; ct = sc.node_tree; ct.nodes.clear()
rl = ct.nodes.new("CompositorNodeRLayers"); co = ct.nodes.new("CompositorNodeComposite")
mix = ct.nodes.new("CompositorNodeMixRGB"); mix.blend_type = "SCREEN"
mix.inputs[2].default_value = (0.95, 0.62, 0.40, 1)
mul = ct.nodes.new("CompositorNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.35
ct.links.new(rl.outputs["Mist"], mul.inputs[0])
if ALPHA:   # scale the haze by coverage so part-covered edge pixels get no bright fringe
    mul2 = ct.nodes.new("CompositorNodeMath"); mul2.operation = "MULTIPLY"
    ct.links.new(mul.outputs[0], mul2.inputs[0]); ct.links.new(rl.outputs["Alpha"], mul2.inputs[1])
    ct.links.new(mul2.outputs[0], mix.inputs["Fac"])
else:
    ct.links.new(mul.outputs[0], mix.inputs["Fac"])
ct.links.new(rl.outputs["Image"], mix.inputs[1]); ct.links.new(mix.outputs[0], co.inputs["Image"])

sc.render.filepath = OUT; sc.render.image_settings.file_format = "PNG"
if ALPHA: sc.render.image_settings.color_mode = "RGBA"
bpy.ops.render.render(write_still=True)
print("WROTE", OUT)
