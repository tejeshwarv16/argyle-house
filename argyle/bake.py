"""Calculate the light for world.html with Blender Cycles. Order: node argyle/dump.mjs, then
   "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P argyle/bake.py -- [size] [samples] [map ...]
Writes bake/uv1.bin, bake.json and one .jpg per hour in the page's DAY list, plus lamps.jpg and floor.jpg. Pictures hold light only, scaled and gamma-packed.
With the word options after -- it does the furniture people can swap in: bake/options/, two pictures side by side (every piece in its 2nd style, every piece in its 3rd). Use size 2048."""
import bpy, json, math, sys, time, os
import numpy as np
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bake"); a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; OPT = "options" in a; a = [x for x in a if x != "options"]; B += "/options" if OPT else ""
SIZE, SPP, ONLY = int(a[0]) if a else 4096, int(a[1]) if len(a) > 1 else 128, a[2:]
S = json.load(open(B + "/scene.json")); N = S["verts"]; T0 = time.time(); log = lambda *x: print("BAKE", round(time.time() - T0), *x, flush=True)
pos = np.fromfile(B + "/pos.f32", "f4").reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]; nor = np.fromfile(B + "/nor.f32", "f4").reshape(-1, 3)[:, [0, 2, 1]] * [1, -1, 1]   # y-up to z-up
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; cy = sc.cycles
pr = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = kind; pr.get_devices(); [setattr(d, "use", d.type == kind) for d in pr.devices]
        if any(d.use for d in pr.devices): cy.device = "GPU"; log("device", kind); break
    except TypeError: pass
cy.samples = SPP; cy.use_denoising = False; cy.max_bounces = 10; cy.diffuse_bounces = 8; cy.sample_clamp_indirect = 8; cy.caustics_reflective = cy.caustics_refractive = False
# ---- weld corners, drop zero-area faces, build one mesh for unwrapping
key = np.round(pos, 4); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); V = pos[first]; F = inv.reshape(-1, 3)
ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); e1 = V[F[:, 1]] - V[F[:, 0]]; e2 = V[F[:, 2]] - V[F[:, 0]]; area = np.linalg.norm(np.cross(e1, e2), axis=1)/2; ok &= area > 1e-9
part = np.zeros(len(F), int); ghost = np.zeros(len(F), bool)
for i, q in enumerate(S["parts"]): part[q["at"]//3:(q["at"] + q["n"])//3] = i; ghost[q["at"]//3:(q["at"] + q["n"])//3] = q["ghost"]
flag = np.fromfile(B + "/flag.u8", "u1") if OPT else np.ones(len(F), "u1"); ok &= flag != 2; lit = flag > 0; LAYERS = (3, 4) if OPT else (1,); WIDE = SIZE*len(LAYERS)      # 0 only blocks light, 1 receives it, 2 left out, 3 and 4 the other styles
log("faces", len(F), "kept", ok.sum(), "area m2", round(float(area.sum())))
def mesh(name, sel, uv=None):  # faces keep their order
    m = bpy.data.meshes.new(name); f = F[sel]; used, loc = np.unique(f, return_inverse=True); m.vertices.add(len(used)); m.vertices.foreach_set("co", V[used].astype("f4").ravel()); n = len(f); m.loops.add(n*3); m.loops.foreach_set("vertex_index", loc.reshape(-1).astype("i4")); m.polygons.add(n); m.polygons.foreach_set("loop_start", np.arange(n, dtype="i4")*3); m.polygons.foreach_set("use_smooth", np.ones(n, bool))
    m.update(calc_edges=True); l = m.uv_layers.new(name="bake")
    if uv is not None: l.data.foreach_set("uv", uv.astype("f4").ravel())
    o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
fi = np.where(ok & lit)[0]; tmp = mesh("unwrap", fi); assert len(tmp.data.polygons) == len(fi)
uvf = B + "/uv.npy"
if os.path.exists(uvf) and os.path.getmtime(uvf) > max(os.path.getmtime(f"{B}/{f}") for f in ("pos.f32", "flag.u8") if os.path.exists(f"{B}/{f}")): uv = np.load(uvf); log("reused unwrap")
else:
    bpy.context.view_layer.objects.active = tmp; tmp.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False); log("projected")
    bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", margin_method="FRACTION", margin=2.5/SIZE, shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(fi)*6, "f4"); tmp.data.uv_layers["bake"].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); np.save(uvf, uv); log("packed, uv range", uv.min(0), uv.max(0))
bpy.data.objects.remove(tmp)
u3 = uv.reshape(-1, 3, 2); cov = np.abs(np.cross(u3[:, 1] - u3[:, 0], u3[:, 2] - u3[:, 0])).sum()/2; log("atlas used", round(float(cov), 2), "px per m", round(SIZE*math.sqrt(cov/area[fi].sum())))
full = np.zeros((N, 2), "f4"); full[(fi[:, None]*3 + [0, 1, 2]).ravel()] = uv; full[:, 1] = 1 - full[:, 1]; (np.clip(full, 0, 1)*65535 + .5).astype("<u2").tofile(B + "/uv1.bin")
# ---- objects to light. ghosts (doors, lace) receive light but do not block it
img = bpy.data.images.new("bake", SIZE, SIZE, alpha=False, float_buffer=True); img.colorspace_settings.name = "Non-Color"
mats = []
for q in S["parts"]:
    m = bpy.data.materials.new(q["name"]); m.use_nodes = True; t = m.node_tree; bs = t.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (*[min(.86, c) for c in q["color"]], 1); bs.inputs["Roughness"].default_value = 1; bs.inputs["Specular IOR Level"].default_value = 0; n = t.nodes.new("ShaderNodeTexImage"); n.image = img; t.nodes.active = n; mats.append(m)
def target(name, sel):
    o = mesh(name, np.where(sel)[0], uv[np.repeat(sel[fi], 3)] if lit[sel].all() else None); ids = np.unique(part[sel]); [o.data.materials.append(mats[i]) for i in ids]; o.data.polygons.foreach_set("material_index", np.searchsorted(ids, part[sel]).astype("i4")); o.data.normals_split_custom_set(nor[(np.where(sel)[0][:, None]*3 + [0, 1, 2]).ravel()].tolist()); o.data.update(); return o
sets = [(ok & lit & ~ghost & ((flag == 1) | (flag == k))) for k in LAYERS]; houses = [target("house", q) for q in sets]; ghosts = target("ghosts", ok & ghost); OPT and target("blockers", ok & ~lit & ~ghost); log("objects ready")
def solid_ghost(v): ghosts.visible_diffuse = ghosts.visible_shadow = ghosts.visible_glossy = ghosts.visible_transmission = v
def plane(n, x0, x1, y0, y1, z, c):
    m = bpy.data.meshes.new(n); m.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new(n, m); k = bpy.data.materials.new(n); k.use_nodes = True; k.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1); k.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0; m.materials.append(k); sc.collection.objects.link(o)
plane("lawn", -70, 70, -70, 70, S["ground"] - .01, (.14, .13, .1)); plane("walk", -.2, 1.35, -15.6, -8.4, S["ground"], (.42, .37, .29))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
lights = []
def clear():
    for o in lights: bpy.data.objects.remove(o)
    lights.clear(); bg.inputs[1].default_value = 0
def light(kind, p, power, color=(1, 1, 1), size=.1):
    d = bpy.data.lights.new("l", kind); d.energy = power; d.color = color; o = bpy.data.objects.new("l", d); sc.collection.objects.link(o); lights.append(o); v = (p[0], -p[2], p[1])
    if kind == "SUN": from mathutils import Vector; d.angle = math.radians(1.2); o.rotation_euler = Vector(v).to_track_quat("Z", "Y").to_euler()
    else: o.location = v; d.shadow_soft_size = size
    return o
def bake():
    out = []
    for h in houses:
        bpy.ops.object.select_all(action="DESELECT")
        for o in houses: o.hide_render = o is not h
        for o in (h,) if OPT else (h, ghosts): o.select_set(True)
        bpy.context.view_layer.objects.active = h; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=4, margin_type="EXTEND", use_clear=True); p = np.empty(SIZE*SIZE*4, "f4"); img.pixels.foreach_get(p); out.append(p.reshape(SIZE, SIZE, 4)[:, :, :3].copy())
    return np.hstack(out)
# Which unwrapped patch each texel belongs to. The denoiser gets it as a guide, and tiny patches simply take their average, so light never bleeds between surfaces
def islands():
    k = np.round(uv*65535).astype("i8"); lace = np.isin(part[fi], [i for i, q in enumerate(S["parts"]) if q["name"] == "lace"]); k[np.repeat(lace, 3)] = -1; _, c = np.unique(np.column_stack([k, np.repeat(fi, 3)*0 + F[fi].ravel()]), axis=0, return_inverse=True); c = c.reshape(-1, 3); lab = np.arange(c.max() + 1)
    while True:
        m = lab[c].min(1); new = lab.copy(); np.minimum.at(new, c.ravel(), np.repeat(m, 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    return np.unique(lab[c[:, 0]], return_inverse=True)[1].reshape(-1)
def guide():
    global LACE; isl = islands(); LACE = np.unique(isl[np.isin(part[fi], [i for i, q in enumerate(S["parts"]) if q["name"] == "lace"])]) + 1; col = np.random.default_rng(1).random((isl.max() + 1, 3))*.8 + .1; ids = np.column_stack([(isl + 1) % 256, (isl + 1)//256 % 256, (isl + 1)//65536])/255.; res = []
    for vals, marg, k in [(v, m, k) for v, m in ((col[isl], 4), (ids, 0)) for k in range(len(LAYERS))]:
        objs = []
        for o, sel in ((houses[k], sets[k]),) if OPT else ((houses[k], sets[k]), (ghosts, ok & ghost)):
            q = o.copy(); q.data = o.data.copy(); sc.collection.objects.link(q); at = q.data.color_attributes.new(name="isl", type="FLOAT_COLOR", domain="CORNER"); v = np.repeat(vals[sel[fi]], 3, 0); at.data.foreach_set("color", np.column_stack([v, np.ones(len(v))]).astype("f4").ravel()); m = bpy.data.materials.new("id"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); a = t.nodes.new("ShaderNodeVertexColor"); a.layer_name = "isl"; u = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(a.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], u.inputs[0]); n = t.nodes.new("ShaderNodeTexImage"); n.image = img; t.nodes.active = n; q.data.materials.clear(); q.data.materials.append(m); q.data.polygons.foreach_set("material_index", np.zeros(len(q.data.polygons), "i4")); objs.append(q)
        s0 = cy.samples; cy.samples = 1; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.bake(type="EMIT", margin=marg, use_clear=True); cy.samples = s0; p = np.empty(SIZE*SIZE*4, "f4"); img.pixels.foreach_get(p); res.append(p.reshape(SIZE, SIZE, 4)[:, :, :3].copy()); [bpy.data.objects.remove(o) for o in objs]
    n = len(LAYERS); z = [np.rint(r*255).astype("i8") for r in res[n:]]; z = [q[:, :, 0] + q[:, :, 1]*256 + q[:, :, 2]*65536 for q in z]; return np.hstack(res[:n]), np.hstack([np.where(q > 0, q + k*(isl.max() + 1), 0) for k, q in enumerate(z)])
def settle(raw, dn):
    idx = IDS.ravel(); n = np.bincount(idx, minlength=idx.max() + 1).astype(float); mean = np.stack([np.bincount(idx, raw[:, :, c].ravel(), len(n)) for c in range(3)], 1)/np.maximum(n, 1)[:, None]; k = np.clip((n - 40)/160, 0, 1); k[0] = 1; k[LACE] = 0; w2 = k[idx].reshape(SIZE, WIDE, 1); out = dn*w2 + mean[idx].reshape(SIZE, WIDE, 3)*(1 - w2)
    for _ in range(3):  # grow small patches into their margin
        hole = (IDS == 0) if _ == 0 else hole; src = out.copy(); hit = ~hole
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): m = np.roll(hit, sh, ax) & hole; src[m] = np.roll(out, sh, ax)[m]; hole = hole & ~m
        out = src
    return out
def denoise(p):  # Open Image Denoise, through a tiny compositor scene
    h, wd = p.shape[:2]; i = bpy.data.images.new("noisy", wd, h, alpha=False, float_buffer=True); i.colorspace_settings.name = "Non-Color"; i.pixels.foreach_set(np.dstack([p, np.ones((h, wd))]).astype("f4").ravel()); i.filepath_raw = B + "/noisy.exr"; i.file_format = "OPEN_EXR"; i.save(); bpy.data.images.remove(i); i = bpy.data.images.load(B + "/noisy.exr"); i.colorspace_settings.name = "Non-Color"
    s2 = bpy.data.scenes.new("dn"); s2.render.resolution_x, s2.render.resolution_y, s2.render.resolution_percentage = wd, h, 100; s2.view_settings.view_transform = "Raw"; s2.render.image_settings.file_format = "OPEN_EXR"; s2.render.image_settings.color_depth = "32"; s2.render.filepath = B + "/clean.exr"; s2.render.use_compositing = True
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s2.collection.objects.link(cam); s2.camera = cam
    t = bpy.data.node_groups.new("dn", "CompositorNodeTree"); t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); s2.compositing_node_group = t; a = t.nodes.new("CompositorNodeImage"); a.image = i; d = t.nodes.new("CompositorNodeDenoise"); g = t.nodes.new("CompositorNodeImage"); g.image = GUIDE; t.links.new(g.outputs["Image"], d.inputs["Albedo"]); o = t.nodes.new("NodeGroupOutput"); t.links.new(a.outputs["Image"], d.inputs["Image"]); t.links.new(d.outputs[0], o.inputs[0])
    bpy.ops.render.render(write_still=True, scene="dn"); r = bpy.data.images.load(B + "/clean.exr"); r.colorspace_settings.name = "Non-Color"; q = np.empty(wd*h*4, "f4"); r.pixels.foreach_get(q); q = q.reshape(h, wd, 4)[:, :, :3].copy(); bpy.data.scenes.remove(s2); bpy.data.node_groups.remove(t); bpy.data.images.remove(i); bpy.data.images.remove(r); os.remove(B + "/noisy.exr"); os.remove(B + "/clean.exr"); return np.maximum(q, 0)
LIFT = .42  # daylight indoors is ~50x dimmer than outside. Stored light is L*(L/.5)^-LIFT, as an adapted eye sees it; the page undoes this for outside walls
def lift(p): l = p.mean(2, keepdims=True); return p*np.power(np.maximum(l, 2e-5)/.5, -LIFT)
def clean(p):
    m = p.max(2); pad = np.pad(m, 1, mode="edge"); nb = np.stack([pad[1:-1, :-2], pad[1:-1, 2:], pad[:-2, 1:-1], pad[2:, 1:-1]]); lim = np.sort(nb, 0)[2]*1.6 + .02; k = np.minimum(1, lim/np.maximum(m, 1e-6)); return p*k[:, :, None]
def save(name, p, scale):
    if name in ("night", "dusk", "floor"): p = p.reshape(SIZE//2, 2, WIDE//2, 2, 3).mean((1, 3))      # soft light: half size saves graphics memory
    q = np.clip(p/scale, 0, 1); q = np.where(q <= .0031308, q*12.92, 1.055*np.power(np.maximum(q, 1e-9), 1/2.4) - .055); o = bpy.data.images.new(name, p.shape[1], p.shape[0], alpha=False); o.colorspace_settings.name = "Non-Color"; o.pixels.foreach_set(np.dstack([q, np.ones(q.shape[:2])]).astype("f4").ravel()); o.filepath_raw = f"{B}/{name}.jpg"; o.file_format = "JPEG"; sc.render.image_settings.quality = 92; o.save(quality=92); bpy.data.images.remove(o); log("saved", name, "scale", round(scale, 3))
g_, IDS = guide(); GUIDE = bpy.data.images.new("guide", WIDE, SIZE, alpha=False, float_buffer=True); GUIDE.colorspace_settings.name = "Non-Color"; GUIDE.pixels.foreach_set(np.dstack([g_, np.ones((SIZE, WIDE))]).astype("f4").ravel()); GUIDE.filepath_raw = B + "/guide.exr"; GUIDE.file_format = "OPEN_EXR"; GUIDE.save(); log("patches", IDS.max())
jf = B + "/bake.json"; J = json.load(open(jf)) if os.path.exists(jf) else {}; J = J if J.get("verts") == N else {"verts": N, "scale": {}}
def done(name, p, pct): raw = clean(p); p = settle(raw, denoise(raw)); log('denoised'); p = lift(p) if name not in ('lamps', 'floor') else p; lit = p.max(2); sc_ = float(np.percentile(lit[lit > 1e-5], pct))*1.05; save(name, p, sc_); J["scale"][name] = sc_; json.dump(J, open(jf, "w"))
for ph in S["phases"]:
    name = ph["name"]
    if ONLY and name not in ONLY: continue
    clear(); solid_ghost(False); bg.inputs[0].default_value = (*ph["sky"], 1); bg.inputs[1].default_value = 1; light("SUN", ph["p"], ph["si"], ph["sun"]); done(name, bake(), 99.6); log(name)
if not ONLY or "lamps" in ONLY:
    solid_ghost(True); out = np.zeros((SIZE, WIDE, 3), "f4"); L = {l["id"]: l["p"] for l in S["lamps"]}; W = {"living": 70, "dining": 60, "kitchen": 70, "hall": 26, "bed1": 45, "bed2": 45, "bath": 36, "porch": 34}
    clear(); [light("POINT", [p[0], p[1] - .02, p[2]], W[k], size=.12) for k, p in L.items() if k != "dining"]; out[:, :, 0] = bake().mean(2); log("lamps r")
    clear(); light("POINT", L["dining"], W["dining"], size=.12); out[:, :, 1] = bake().mean(2); log("lamps g")
    clear(); light("POINT", S["fire"], 42, size=.12); out[:, :, 2] = bake().mean(2); done("lamps", out, 99.5)
if not ONLY or "floor" in ONLY:
    solid_ghost(True); clear(); light("POINT", S["floorLamp"], 22, size=.08); p = bake().mean(2); done("floor", np.dstack([p, p, p]), 99.5)
log("finished")
