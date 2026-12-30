"""Generate a small, editable lunar set in a fresh background session of Blender."""

import argparse
import hashlib
import json
import math
import random
import shutil
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args():
    split = sys.argv.index("--") if "--" in sys.argv else len(sys.argv)
    if not bpy.app.background or "--factory-startup" not in sys.argv[:split] or bpy.data.filepath:
        raise RuntimeError("Use --background --factory-startup with no input .blend file.")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("lunar-demo"),
                        help="A new output directory. Existing paths are refused.")
    parser.add_argument("--lens", type=int, default=44, metavar="MM",
                        help="Camera A focal length, 18 to 85 mm (default 44)")
    parser.add_argument("--movies", action="store_true",
                        help="Also render all 100 frames and make both MP4s with FFmpeg.")
    args = parser.parse_args(sys.argv[split + 1:])
    if not 18 <= args.lens <= 85:
        parser.error("--lens must be between 18 and 85 mm")
    if args.movies and not shutil.which("ffmpeg"):
        parser.error("--movies requires ffmpeg on PATH")
    return args


args = parse_args()
output = args.out.expanduser().absolute()
output.mkdir(exist_ok=False)

# Only the disposable factory session reaches this point.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.use_overwrite = False


def collection(n):
    c = bpy.data.collections.new(n)
    scene.collection.children.link(c)
    return c


landset = collection('01 / EAGLE - editable lander rig')
geo = collection('02 / LUNAR STAGE - terrain and props')
cams = collection('03 / TWO CAMERAS')
lights = collection('04 / LIGHTING')


def move(obj, c):
    for cc in list(obj.users_collection):
        cc.objects.unlink(obj)
    c.objects.link(obj)
    return obj


def mat(name, color, metal=0, rough=0.65):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    m.diffuse_color = (*color, 1)
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    return m


gold = mat('Foil / amber alloy', (0.51, 0.27, 0.045), 0.64, 0.38)
white = mat('Thermal blanket / bone', (0.77, 0.74, 0.64), 0.18, 0.48)
silver = mat('Landing struts / brushed aluminum', (0.54, 0.62, 0.67), 0.58, 0.32)
dark = mat('Nozzle and trim / graphite', (0.035, 0.048, 0.062), 0.4, 0.53)
glass = mat('Windows / ink blue', (0.015, 0.06, 0.095), 0.32, 0.19)

# Give the lunar dust a rough texture using noise.

mterrain = mat('Regolith / procedural rough dust', (0.24, 0.235, 0.22), 0, 0.93)
nt = mterrain.node_tree
n = nt.nodes.new('ShaderNodeTexNoise')
n.inputs['Scale'].default_value = 11
n.inputs['Detail'].default_value = 4
r = nt.nodes.new('ShaderNodeValToRGB')
r.color_ramp.elements[0].position = 0.16
r.color_ramp.elements[0].color = (0.1, 0.105, 0.107, 1)
r.color_ramp.elements[1].position = 0.88
r.color_ramp.elements[1].color = (0.39, 0.36, 0.31, 1)
nt.links.new(n.outputs['Fac'], r.inputs[0])
bs = nt.nodes.get('Principled BSDF')
nt.links.new(r.outputs[0], bs.inputs['Base Color'])
bump = nt.nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value = 0.32
bump.inputs['Distance'].default_value = 0.09
nt.links.new(n.outputs['Fac'], bump.inputs['Height'])
nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
rockmat = mat('Basalt / charcoal', (0.15, 0.15, 0.14), 0, 0.94)
rig = bpy.data.objects.new('Eagle MASTER / animated Z only', None)
landset.objects.link(rig)


def assign(o, m, c=landset, parent=True):
    move(o, c)
    o.data.materials.append(m)
    if parent:
        o.parent = rig
    return o


def cube(n, loc, dim, m, bevel=0.03, c=landset, parent=True):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name = n
    o.dimensions = dim
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new('Soft machined edge', 'BEVEL')
        b.width = bevel
        b.segments = 2
    assign(o, m, c, parent)
    return o


def cyl(n, loc, radius, depth, m, verts=16, c=landset, parent=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.name = n
    assign(o, m, c, parent)
    return o


def rod(n, a, b, radius, m):
    a, b = (Vector(a), Vector(b))
    o = cyl(n, tuple((a + b) / 2), radius, (a - b).length, m, 12)
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return o


def sphere(n, loc, scale, m, c=landset, parent=True, ico=False):
    if ico:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=loc)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=loc)
    o = bpy.context.object
    o.name = n
    o.scale = scale
    assign(o, m, c, parent)
    return o

# Assemble the lander from individually editable parts.

cyl('Descent stage / octagonal foil base', (0, 0, 1.0), 1.05, 0.62, gold, 8)
cyl('Underbody / dark bell', (0, 0, 0.54), 0.31, 0.36, dark, 16)
cube('Ascent module / main cabin', (0, 0, 1.84), (1.43, 1.3, 1.23), white, 0.14)
cube('Aft service panel', (0, 0.62, 1.78), (1.2, 0.44, 0.95), silver, 0.09)
cube('Front lower avionics trim', (0, -0.64, 1.49), (1.31, 0.1, 0.25), dark, 0.05)
for x in (-0.37, 0.37):
    o = cube('Observation window', (x, -0.671, 2.01), (0.47, 0.05, 0.32), glass, 0.06)
    o.rotation_euler[1] = math.radians(8 if x < 0 else -8)
cube('Top hatch', (0, -0.18, 2.52), (0.52, 0.52, 0.13), silver, 0.06)
rod('Dish mast', (0.4, 0.1, 2.43), (0.68, 0.25, 2.88), 0.045, silver)
o = sphere('High-gain dish', (0.68, 0.25, 2.92), (0.37, 0.37, 0.075), silver)
o.rotation_euler[0] = math.radians(23)
rod('Dish center feed', (0.68, 0.25, 2.92), (0.68, 0.12, 3.16), 0.018, dark)
rod('RF whip', (-0.5, 0.5, 2.3), (-0.79, 0.86, 3.24), 0.018, silver)
for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)], 1):
    a = (0.68 * sx, 0.68 * sy, 1.08)
    b = (1.52 * sx, 1.52 * sy, 0.16)
    rod(f'Leg {i} / primary strut', a, b, 0.065, silver)
    rod(f'Leg {i} / cross brace', (0.36 * sx, 0.81 * sy, 0.82), b, 0.04, silver)
    cyl(f'Leg {i} / landing foot', (b[0], b[1], 0.08), 0.24, 0.13, silver, 16)
for x in (-0.22, 0.22):
    rod('Access ladder / rail', (x, -0.95, 1.05), (x, -1.28, 0.15), 0.025, silver)
for i in range(6):
    t = i / 5
    y = -0.95 - 0.33 * t
    z = 1.05 - 0.9 * t
    rod('Access ladder / rung', (-0.22, y, z), (0.22, y, z), 0.021, silver)

# Shallow panel seams for distinct readable geometry.

for i in range(8):
    a = math.tau * (i / 8 + 0.03125)
    x = 0.995 * math.cos(a)
    y = 0.995 * math.sin(a)
    rod('Foil seam', (x, y, 0.72), (x, y, 1.27), 0.018, silver)

# Build a flat landing area, a crater and irregular low ridges.


def ht(x, y):
    rr = math.hypot(x, y)
    k = min(1, max(0, (rr - 2) / 2))
    base = (
        0.13 * math.sin(x * 0.82 + y * 0.47)
        + 0.09 * math.sin(y * 1.69 - x * 0.44)
        + 0.04 * math.sin(x * 3.15 + y * 2.37)
    ) * k
    q = math.hypot(x - 4.6, y - 3.2)
    crater = -0.28 * math.exp(-q * q / 1.4) + 0.12 * math.exp(-((q - 1.55) / 0.42) ** 2)
    return base + crater + max(0, y - 5) * 0.032


N = 55
step = 0.52
verts = []
faces = []
for j in range(N):
    for i in range(N):
        x = (i - (N - 1) / 2) * step
        y = (j - (N - 1) / 2) * step
        verts.append((x, y, ht(x, y)))
for j in range(N - 1):
    for i in range(N - 1):
        a = j * N + i
        faces.append((a, a + 1, a + N + 1, a + N))
mesh = bpy.data.meshes.new('Regolith editable mesh')
mesh.from_pydata(verts, [], faces)
mesh.update()
o = bpy.data.objects.new('Regolith / relief surface', mesh)
geo.objects.link(o)
mesh.materials.append(mterrain)
rng = random.Random(19)
for i in range(25):
    x = rng.uniform(-11, 11)
    y = rng.uniform(-7, 12)
    if math.hypot(x, y) < 2.7:
        continue
    a = rng.uniform(0.075, 0.28)
    scale = (a, a * rng.uniform(0.6, 1.45), a * rng.uniform(0.4, 0.8))
    o = sphere(f'Rock {i:02d}', (x, y, ht(x, y) + a * 0.4), scale, rockmat,
               c=geo, parent=False, ico=True)
    o.rotation_euler[2] = rng.random() * math.tau

# Paint a stylized Earth with procedural clouds.

earth = mat('Earth / conceptual procedural blue and green', (0.055, 0.24, 0.41), 0.06, 0.55)
nt = earth.node_tree
n = nt.nodes.new('ShaderNodeTexNoise')
n.inputs['Scale'].default_value = 4
n.inputs['Detail'].default_value = 3
r = nt.nodes.new('ShaderNodeValToRGB')
e = r.color_ramp.elements
e[0].position = 0.25
e[0].color = (0.02, 0.09, 0.19, 1)
e[1].position = 0.73
e[1].color = (0.64, 0.78, 0.82, 1)
a = e.new(0.54)
a.color = (0.04, 0.27, 0.46, 1)
a = e.new(0.62)
a.color = (0.23, 0.36, 0.16, 1)
nt.links.new(n.outputs['Fac'], r.inputs[0])
bs = nt.nodes.get('Principled BSDF')
nt.links.new(r.outputs[0], bs.inputs['Base Color'])
nt.links.new(r.outputs[0], bs.inputs['Emission Color'])
bs.inputs['Emission Strength'].default_value = 0.43
o = sphere('Earth / stylized backdrop', (-5, 12, 4.0), (1.13, 1.13, 1.13), earth, geo, False)
for poly in o.data.polygons:
    poly.use_smooth = True

# Animate the lander as one unit and keyframe two camera paths.

scene.frame_start = 1
scene.frame_end = 50
scene.render.fps = 10
for fr, z in [(1, 1.23), (30, 0.22), (42, 0), (50, 0)]:
    rig.location.z = z
    rig.keyframe_insert(data_path='location', frame=fr)


def camera(n, positions, lens):
    data = bpy.data.cameras.new(n)
    o = bpy.data.objects.new(n, data)
    cams.objects.link(o)
    data.lens = lens
    data.clip_end = 100
    data.clip_start = 0.05
    for fr, pos, target in positions:
        o.location = pos
        o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
        o.keyframe_insert(data_path='location', frame=fr)
        o.keyframe_insert(data_path='rotation_euler', frame=fr)
    return o


A = camera('Camera A / incoming dolly', [
    (1, (7.7, -10.8, 3.8), (0, 0, 1.95)),
    (50, (6.4, -9.3, 3.25), (0, 0, 1.38)),
], args.lens)
B = camera('Camera B / low side tracking', [
    (1, (-8.6, -8.0, 2.1), (0, 0, 1.65)),
    (50, (-6.7, -8.7, 2.56), (0, 0, 1.33)),
], 48)


def lamp(n, kind, energy, loc=(0, 0, 0)):
    light = bpy.data.lights.new(n, kind)
    light.energy = energy
    o = bpy.data.objects.new(n, light)
    lights.objects.link(o)
    o.location = loc
    return o


sun = lamp('Sun / hard key - editable', 'SUN', 3.2)
sun.data.angle = math.radians(0.5)
sun.rotation_euler = (math.radians(35), math.radians(-25), math.radians(-28))
sun.data.color = (1, 0.84, 0.66)
fill = lamp('Fill / cold Earth bounce', 'AREA', 55, (1, -6, 3.6))
fill.data.shape = 'DISK'
fill.data.size = 6
fill.rotation_euler = (Vector((0, 0, 1.6)) - fill.location).to_track_quat('-Z', 'Y').to_euler()
fill.data.color = (0.53, 0.71, 1)
if scene.world.node_tree is None:
    scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value = (0.006, 0.01, 0.018, 1)
bg.inputs[1].default_value = 0.13
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 4
scene.cycles.use_denoising = True
scene.render.resolution_x = 480
scene.render.resolution_y = 270
scene.render.resolution_percentage = 100
scene.render.threads_mode = 'FIXED'
scene.render.threads = 3
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'

scene.view_settings.view_transform = 'AgX'


def mesh_signature():
    """Compare source vertices, faces and local transforms between the two passes."""
    digest = hashlib.sha256()
    for obj in sorted(bpy.data.objects, key=lambda o: o.name):
        if obj.type != "MESH":
            continue
        digest.update(obj.name.encode())
        for value in (obj.location, obj.rotation_euler, obj.scale):
            digest.update(str(tuple(value)).encode())
        digest.update(str([tuple(v.co) for v in obj.data.vertices]).encode())
        digest.update(str([tuple(p.vertices) for p in obj.data.polygons]).encode())
    return digest.hexdigest()


def render_pass(label, camera_obj):
    scene.frame_set(1)
    scene.camera = camera_obj
    scene.render.filepath = f"//frames-{label}/f####"
    bpy.ops.wm.save_as_mainfile(filepath=str(output / f"{label}.blend"), relative_remap=False)
    scene.frame_set(25)
    scene.render.filepath = str(output / f"{label}.png")
    bpy.ops.render.render(write_still=True)
    if not args.movies:
        return

    frames = output / f"frames-{label}"
    frames.mkdir()
    scene.render.filepath = str(frames / "f####")
    bpy.ops.render.render(animation=True)
    subprocess.run([
        "ffmpeg", "-nostdin", "-n", "-v", "error", "-framerate", "10",
        "-i", str(frames / "f%04d.png"), "-map_metadata", "-1", "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "2",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output / f"{label}.mp4")
    ], check=True)


scene.frame_set(1)
baseline = mesh_signature()
render_pass("a", A)

# Keep every mesh in place. Change the camera, shadows and color of the fill.
sun.rotation_euler = tuple(math.radians(x) for x in (55, 38, 42))
sun.data.color = (0.65, 0.80, 1)
sun.data.energy = 3.6
fill.data.color = (1, 0.73, 0.46)
fill.data.energy = 90
scene.frame_set(1)
if mesh_signature() != baseline:
    raise RuntimeError("Geometry changed between shots")
render_pass("b", B)

report = {
    "blender": bpy.app.version_string,
    "meshes": sum(obj.type == "MESH" for obj in scene.objects),
    "shared_mesh_sha256": baseline,
    "camera_lens_mm": [A.data.lens, B.data.lens],
    "frames_per_shot": scene.frame_end - scene.frame_start + 1,
    "frames_per_second": scene.render.fps,
    "movies_rendered": args.movies,
}
with (output / "summary.json").open("x", encoding="utf-8") as file:
    json.dump(report, file, indent=2)
print("Created", output)
