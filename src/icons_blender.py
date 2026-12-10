"""Render the status-strip icons in Blender (clay style, crest colours).

Run with Blender's Python module:  pip install bpy  then  python src/icons_blender.py
Writes assets/icons/<name>.png (256x256, transparent). The site uses trimmed 128px .webp copies of these.
"""
import math, os
import bpy
from mathutils import Vector

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "icons")
os.makedirs(OUT, exist_ok=True)

def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)

MATS = {}
def mat(name, hexc, rough=.55, metal=0., trans=0., emit=0.):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(hexc)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans
    if emit:
        b.inputs["Emission Color"].default_value = lin(hexc); b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m; return m

def finish(o, m, bevel=.03, segs=3, smooth=True):
    o.data.materials.append(m)
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = segs; md.limit_method = "ANGLE"
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o

def box(loc, size, m, bevel=.03, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, bevel)

def cyl(loc, r, h, m, verts=32, rot=(0, 0, 0), bevel=.02, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    return finish(bpy.context.object, m, bevel)

def rod(a, b, r, m):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return finish(o, m, 0)

def sphere(loc, r, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16)
    o = bpy.context.object; o.scale = scale
    return finish(o, m, 0)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 128; s.cycles.use_denoising = True
    s.render.resolution_x = s.render.resolution_y = 256; s.render.film_transparent = True
    s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = lin("#fff4ea")
    w.node_tree.nodes["Background"].inputs[1].default_value = .55
    # camera: orthographic, three-quarter view from above
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 3.5
    co = bpy.data.objects.new("c", cam); s.collection.objects.link(co); s.camera = co
    az, el, dist = math.radians(38), math.radians(30), 12
    co.location = (dist * math.cos(el) * math.sin(az), -dist * math.cos(el) * math.cos(az), dist * math.sin(el) + .95)
    co.rotation_euler = (Vector((0, 0, .95)) - co.location).to_track_quat("-Z", "Y").to_euler()
    def light(name, loc, power, size, hexc):
        L = bpy.data.lights.new(name, "AREA"); L.energy = power; L.size = size; L.color = lin(hexc)[:3]
        o = bpy.data.objects.new(name, L); s.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0, 0, .6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    light("key", (-3.5, -4, 6), 900, 4, "#fff0dc")
    light("rim", (4, 3.5, 3), 350, 3, "#ffd2a8")
    # base: soft sand disc, shared by every icon
    cyl((0, 0, .09), 1.32, .18, mat("base", "#ecdccb", .8), verts=64, bevel=.07)

def render(name):
    bpy.context.scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)

MAROON, MAROON2, SUN, GREEN, GREEN2, PAPER = "#5e2213", "#7a2e1a", "#e8782c", "#003a33", "#0d5a4f", "#fbf1e6"

# ---- electricity: lattice pylon with orange insulators and a glowing bolt plate
reset()
steel = mat("steel", MAROON, .5)
legs = [(x, y) for x in (-1, 1) for y in (-1, 1)]
pos = lambda sx, sy, z: (sx * (.5 - .2 * (z - .18) / 1.9), sy * (.5 - .2 * (z - .18) / 1.9), z)
for sx, sy in legs: rod(pos(sx, sy, .18), pos(sx, sy, 2.08), .045, steel)
lv = [.18, .62, 1.06, 1.5, 2.08]
for i in range(len(lv) - 1):
    z0, z1 = lv[i], lv[i + 1]
    for (ax, ay), (bx, by) in [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]:
        rod(pos(ax, ay, z0), pos(bx, by, z1), .022, steel); rod(pos(bx, by, z0), pos(ax, ay, z1), .022, steel)
        rod(pos(ax, ay, z1), pos(bx, by, z1), .026, steel)
for z, half in ((1.55, .95), (1.95, .7)):
    box((0, 0, z), (half * 2, .13, .09), steel, .02)
    for x in (-half + .06, half - .06):
        cyl((x, 0, z - .16), .055, .22, mat("ins", SUN, .35), verts=16, bevel=.01)
        for k in range(3): cyl((x, 0, z - .08 - k * .07), .08, .025, mat("ins", SUN), verts=16, bevel=0)
cyl((0, 0, 2.18), .05, .2, steel, verts=12)
# little warning plate with a lightning bolt
box((0, -.43, .55), (.34, .04, .34), mat("plate", "#ffd84d", .4), .02, rot=(0, 0, 0))
verts = [(-.02, 0, .14), (.07, 0, .14), (.015, 0, .02), (.08, 0, .02), (-.06, 0, -.15), (-.01, 0, -.02), (-.07, 0, -.02)]
me = bpy.data.meshes.new("bolt"); me.from_pydata([(x, -.455, z + .55) for x, _, z in verts], [], [list(range(7))])
bo = bpy.data.objects.new("bolt", me); bpy.context.scene.collection.objects.link(bo)
bo.data.materials.append(mat("boltm", "#1d0f05", .5))
sol = bo.modifiers.new("s", "SOLIDIFY"); sol.thickness = .02
render("electricity")

# ---- refuse: green wheelie bin with an orange stripe
reset()
R1, R2, H, Z0 = .56, .68, 1.3, .18           # tapered square body (cone with 4 sides)
hw = lambda z: (R1 + (R2 - R1) * (z - Z0) / H) * math.cos(math.radians(45))
tilt = math.atan((R2 - R1) * math.cos(math.radians(45)) / H)
cyl((0, 0, Z0 + H / 2), R1, H, mat("bin", GREEN2, .5), verts=4, rot=(0, 0, math.radians(45)), r2=R2, bevel=.06)
top = Z0 + H
box((0, -.03, top + .05), (2 * hw(top) + .08, 2 * hw(top) + .14, .1), mat("lid", GREEN, .45), .04)
box((0, hw(top) + .04, top - .06), (.8, .08, .08), mat("lid", GREEN), .03)
cyl((0, hw(top) + .08, top - .12), .045, .86, mat("tyre", "#2a1a12", .6), rot=(0, math.radians(90), 0), verts=16)
for x in (-.42, .42):
    cyl((x * 1.05, hw(.36) + .02, .36), .19, .1, mat("tyre", "#2a1a12", .6), rot=(0, math.radians(90), 0), bevel=.03)
    cyl((x * 1.17, hw(.36) + .02, .36), .08, .04, mat("hub", "#b9b0a8", .3, .6), rot=(0, math.radians(90), 0), bevel=.01)
for z, size, m in ((1.2, (.84, .05, .14), mat("stripe", SUN, .4)), (.8, (.36, .04, .28), mat("label", PAPER, .5))):
    box((0, -hw(z) - .012, z), size, m, .02, rot=(tilt, 0, 0))
render("refuse")

# ---- water: brass standpipe tap with a drop and a little puddle
reset()
brass = mat("brass", "#c98a4b", .28, .7)
cyl((-.15, 0, .7), .1, 1.05, brass, verts=24)
cyl((-.15, 0, .26), .16, .1, brass, verts=24)
cyl((-.15, 0, 1.28), .17, .24, brass, verts=24, bevel=.04)
cu = bpy.data.curves.new("spout", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .075; cu.bevel_resolution = 6
sp = cu.splines.new("BEZIER"); sp.bezier_points.add(1)
p0, p1 = sp.bezier_points
p0.co = (-.05, 0, 1.3); p0.handle_left = (-.2, 0, 1.3); p0.handle_right = (.25, 0, 1.32)
p1.co = (.42, 0, 1.0); p1.handle_left = (.42, 0, 1.25); p1.handle_right = (.42, 0, .9)
so = bpy.data.objects.new("spout", cu); bpy.context.scene.collection.objects.link(so); so.data.materials.append(brass)
cyl((.42, 0, .97), .085, .08, brass, verts=24)
cyl((-.15, 0, 1.5), .04, .22, mat("handle", SUN, .35), verts=12)
for a in (0, 90):
    cyl((-.15, 0, 1.6), .045, .52, mat("handle", SUN), verts=12, rot=(0, math.radians(90), math.radians(a)), bevel=.02)
water = mat("water", "#3b9be0", .05, 0, .55)
sphere((.42, 0, .62), .11, water, (1, 1, 1.25))
cyl((.42, 0, .78), .1, .14, water, verts=24, r2=.0, bevel=0)
sphere((.42, 0, .19), .38, water, (1, .8, .05))
render("water")

# ---- offices: civic building with columns, maroon pediment and an orange flag
reset()
wall, roof = mat("wall", PAPER, .6), mat("roof", MAROON, .5)
box((0, 0, .24), (1.9, 1.3, .1), mat("step", "#d9c3ae", .7), .02)
box((0, -.05, .33), (1.7, 1.15, .1), mat("step", "#d9c3ae"), .02)
box((0, .1, .78), (1.5, .8, .8), wall, .03)
for x in (-.6, -.2, .2, .6): cyl((x, -.45, .78), .07, .8, wall, verts=20)
box((0, -.1, 1.23), (1.66, 1.15, .1), roof, .02)
pv = [(x, y, z) for y in (-.67, .47) for x, z in ((-.83, 1.28), (.83, 1.28), (0, 1.64))]
me = bpy.data.meshes.new("ped"); me.from_pydata(pv, [], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
ped = bpy.data.objects.new("ped", me); bpy.context.scene.collection.objects.link(ped)
finish(ped, roof, .02, 2, False)
box((0, -.68, 1.4), (.24, .02, .12), mat("crest", SUN, .4), .01)
box((0, -.31, .64), (.32, .05, .52), mat("door", MAROON2, .5), .02)
for x in (-.45, .45): box((x, -.31, .86), (.22, .04, .26), mat("win", GREEN2, .3), .015)
cyl((.55, .3, 1.9), .022, .9, mat("pole", "#8a7d72", .3, .5), verts=12)
box((.73, .3, 2.2), (.34, .03, .2), mat("flag", SUN, .5), .01)
sphere((.55, .3, 2.36), .04, mat("pole", "#8a7d72"))
render("offices")
print("done")
