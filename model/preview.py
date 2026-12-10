"""blender -b -P preview.py -- <model.glb> <out_prefix> [texdir|-] [angles]  (use preview.sh)
Turntable preview with plain texture color. texdir: a folder whose PNGs replace same-named textures (the recolor)."""
import bpy, sys, os, math, mathutils
a = sys.argv[sys.argv.index("--") + 1:]
src, out = a[0], a[1]; texdir = a[2] if len(a) > 2 and a[2] != "-" else None
angles = [float(x) for x in a[3:]] or [0, 180]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
for o in [o for o in sc.objects if o.type == "MESH" and "physics" in o.name.lower()]: bpy.data.objects.remove(o)
for img in bpy.data.images:
    n = os.path.splitext(os.path.basename(img.name))[0] + ".png"
    if texdir and os.path.exists(os.path.join(texdir, n)): new = bpy.data.images.load(os.path.join(texdir, n)); img.user_remap(new); img = new
    img.alpha_mode = "NONE"   # Valve packs other masks into alpha
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree; bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    col = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and "color" in n.image.name.lower()), None)
    if bsdf and col:
        for l in list(bsdf.inputs["Base Color"].links): nt.links.remove(l)
        nt.links.new(col.outputs["Color"], bsdf.inputs["Base Color"])
    if col: nt.nodes.active = col   # Workbench shows the active image node
    emi = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and "emissive" in n.image.name.lower()), None)
meshes = [o for o in sc.objects if o.type == "MESH"]
pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.bound_box]
lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
ctr = (lo + hi) / 2; h = max(hi - lo)
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "TEXTURE"
sc.render.resolution_x, sc.render.resolution_y = 700, 900
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = h * 1.05
cam.location = ctr + mathutils.Vector((0, -h * 3, 0)); cam.rotation_euler = (math.pi / 2, 0, 0)
roots = [o for o in sc.objects if o.parent is None and o != cam]
for o in roots: o.rotation_mode = "XYZ"
base = {o: o.rotation_euler[2] for o in roots}
for i, ang in enumerate(angles):
    for o in roots: o.rotation_euler[2] = base[o] + math.radians(ang)
    sc.render.filepath = f"{out}_{i}.png"; bpy.ops.render.render(write_still=True)
