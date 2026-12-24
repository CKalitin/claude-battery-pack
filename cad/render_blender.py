"""Studio renders of v17 in Blender Cycles ("beautiful render").
~/.cache/blend/app/blender -b -P cad/render_blender.py -- hero rear module exploded harness top section feet [--samples 96] [--w 2400]
Reads cad/out_tower17/stl (run_tower17.py), cad/harness17_paths.json (wire_router.py), ~/.cache/bms/bms.glb (kicad-cli, optional)."""
import bpy, sys, os, glob, json, math, random
from mathutils import Vector, Matrix
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(k, d):
    return type(d)(A[A.index(k) + 1]) if k in A else d
SAMPLES, RW = opt("--samples", 96), opt("--w", 2400)
VIEWS = [a for i, a in enumerate(A) if not a.startswith("--") and not (i and A[i - 1] in ("--samples", "--w", "--look", "--nexp", "--threads", "--glow", "--frames"))]
HERE = os.path.dirname(os.path.abspath(__file__)); STL = os.path.join(HERE, "out_tower17", "stl")
OUT = os.path.join(HERE, "out_tower17", "img_blender"); os.makedirs(OUT, exist_ok=True)
S = 0.01                                                    # mm -> scene units
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception as e: print("no OIDN", e)
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 8; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.threads_mode = "FIXED"; sc.render.threads = opt("--threads", 6)
LOOKS = {"agx": ("AgX", "AgX - Medium High Contrast", 0.0), "neutral": ("Khronos PBR Neutral", "None", opt("--nexp", 0.0))}
LOOK = opt("--look", "neutral")
def look(k, base=0.0):
    a, b, e = LOOKS[k]; sc.view_settings.view_transform = a; sc.view_settings.look = b; sc.view_settings.exposure = base + e

# ------------------------------------------------------------------ materials
MATS = {}
def hexc(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)
def mat(name, color, metal=0.0, rough=0.5, coat=0.0, bump=None, bevel=0.25, emit=0.0, trans=0.0, aniso=0.0, alpha=1.0, spec=0.5, weave=None, brushed=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    I = b.inputs
    I["Base Color"].default_value = hexc(color); I["Metallic"].default_value = metal; I["Roughness"].default_value = rough
    I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = 0.12; I["Specular IOR Level"].default_value = spec
    if trans: I["Transmission Weight"].default_value = trans
    if emit: I["Emission Color"].default_value = hexc(color); I["Emission Strength"].default_value = emit
    if aniso: I["Anisotropic"].default_value = aniso
    if alpha < 1: I["Alpha"].default_value = alpha
    nrm = None
    if bevel:
        bv = nt.nodes.new("ShaderNodeBevel"); bv.samples = 4; bv.inputs["Radius"].default_value = bevel * S; nrm = bv.outputs[0]
    if bump or brushed:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); nz = nt.nodes.new("ShaderNodeTexNoise"); bp = nt.nodes.new("ShaderNodeBump")
        nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        if brushed: mp.inputs["Scale"].default_value = brushed; nz.inputs["Scale"].default_value = 45; bp.inputs["Strength"].default_value = 0.05
        else: nz.inputs["Scale"].default_value = bump[0]; bp.inputs["Strength"].default_value = bump[1]
        nz.inputs["Detail"].default_value = 3; bp.inputs["Distance"].default_value = 0.002
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        if nrm: nt.links.new(nrm, bp.inputs["Normal"])
        nrm = bp.outputs[0]
        if brushed:
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = rough - 0.07; mr.inputs["To Max"].default_value = rough + 0.07
            nt.links.new(nz.outputs["Fac"], mr.inputs[0]); nt.links.new(mr.outputs[0], I["Roughness"])
    if weave:
        tc = nt.nodes.new("ShaderNodeTexCoord"); ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = weave
        c0 = hexc(color); ck.inputs["Color1"].default_value = c0; ck.inputs["Color2"].default_value = tuple(x * 0.9 for x in c0[:3]) + (1,)
        nt.links.new(tc.outputs["Object"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], I["Base Color"])
    if nrm: nt.links.new(nrm, I["Normal"])
    MATS[name] = m; return m
RED = lambda: mat("powder_red", "#A80C12", 0, 0.30, 0.18, (900, 0.06), 0.6, spec=0.3)
GRA = lambda: mat("powder_matte_black", "#1A1B1D", 0.15, 0.62, 0.0, (1100, 0.10), 0.35)      # SCS Matte Black powder, both plates (Chris MB-22 Decision A)
ALU = lambda: mat("alu_brushed", "#C9CDD2", 1, 0.32, 0, None, 0.35, brushed=(1, 40, 1))
ALF = lambda: mat("alu_formed", "#D4D7DB", 1, 0.28, 0, None, 0.4, brushed=(1, 30, 30))
STE = lambda: mat("steel", "#C6C8CC", 1, 0.22, 0, None, 0.15)
BLKS = lambda: mat("black_screw", "#0E0E10", 0.7, 0.35, 0, None, 0.2)
BRA = lambda: mat("brass", "#C79B3B", 1, 0.25, 0, None, 0.2)
COP = lambda: mat("copper", "#C8693A", 1, 0.24, 0, None, 0.3, brushed=(30, 1, 1))
G10 = lambda: mat("g10", "#232528", 0, 0.42, 0.15, None, 0.2, weave=150)      # ordered in black G10
PET = lambda: mat("pet_blue", "#0F4FA8", 0, 0.28, 0.4, (40, 0.03), 0.9)
BLK = lambda: mat("black_plastic", "#101012", 0, 0.45, 0, (700, 0.06), 0.4)
GRY = lambda: mat("grey_plastic", "#6E7177", 0, 0.45, 0, (700, 0.06), 0.5)
NYL = lambda: mat("nylon", "#E6E1D4", 0, 0.5, 0, None, 0.3)
MYL = lambda: mat("mylar", "#F2F0EA", 0, 0.18, 0.2, None, 0, trans=0.5, alpha=0.45)
PCB = lambda: mat("pcb_black", "#0B0C0D", 0, 0.32, 0.4, None, 0.1)
GRN = lambda: mat("pcb_green", "#0C3B1E", 0, 0.32, 0.4, None, 0.1)
REDP = lambda: mat("red_plastic", "#B3201B", 0, 0.4, 0.1, None, 0.4)
CER = lambda: mat("fuse_body", "#E9E2D0", 0, 0.35, 0.2, None, 0.3)
CASE = lambda: mat("psu_case", "#A7ABB0", 1, 0.38, 0, None, 0.3, brushed=(1, 30, 30))
CASE2 = lambda: mat("inv_case", "#34373C", 0.4, 0.42, 0, (900, 0.08), 0.4)
DIF = lambda: mat("diffuser_acr", "#F4F0E8", 0, 0.35, bevel=0)                    # unlit between pixels (honest: 309 pixels, pipe dark)
LED = lambda: mat("diffuser_glow", "#FFE2B4", 0, 0.4, emit=opt("--glow", 1.6), bevel=0)
PIPE = lambda: mat("pipe_acr", "#E9EEF0", 0, 0.1, trans=0.6, alpha=0.6, bevel=0)
def sil(c): return mat("sil_" + c, c, 0, 0.42, 0.05, None, 0)
TAB = [("side_pads", BLK), ("chg_pads", BLK), ("chg_brackets", ALF), ("body_half", RED), ("lid", RED), ("screws_lid", BLKS), ("plate_", GRA), ("screws", BLKS), ("screws_term", STE), ("screws_tap", STE), ("feet", BLK), ("tie_", lambda: mat("tie", "#16171A", 0, 0.4, 0, None, 0)), ("pem", STE),
       ("rail_", ALF), ("cell_", PET), ("g10", G10), ("deck", G10), ("mylar", MYL), ("module_endplates", ALU), ("rods", STE), ("rodnuts", STE), ("tnuts", STE),
       ("so_", BRA), ("bus_", COP), ("strap_main", COP), ("flex", lambda: mat("kapton", "#C9791B", 0, 0.3, 0.3, None, 0)), ("posts_d2", NYL), ("bay_standoffs", NYL), ("bms_posts", NYL),
       ("bms_standoffs", BRA), ("bms_pcb", PCB), ("bms_esp32", STE), ("bms_", BLK), ("charger", CASE), ("inverter", CASE2), ("fan", BLK), ("nuts", STE), ("nut_", STE), ("term_", BLK), ("relay_body", BLK), ("relay_", STE),
       ("panel_", BLK), ("panel_standoffs", BRA), ("panel_spacers", NYL), ("shunt_bar", COP), ("shunt_pcb", GRN), ("sb175_housing", GRY), ("sb175_contact", STE), ("contactor", BLK),
       ("bs2151_body", REDP), ("bs5191_body", REDP), ("bs2151_fuse", CER), ("bs5191_fuse", CER), ("bs2151_", COP), ("bs5191_", COP), ("bolt_", STE), ("hw_", STE),
       ("lug_", STE), ("ring_", STE), ("pe_", STE), ("imd_", STE), ("plug_", BLK), ("plug_j", NYL), ("plug_pp45_pos", REDP), ("fuseholder", BLK), ("ntc", BLK),
       ("ledboard", PCB), ("diffuser", DIF), ("pipe", PIPE), ("ant_", BLK), ("ant_bulkhead", BRA), ("ant_nut", BRA), ("ant_insul", NYL), ("screw_nodeC", STE), ("washer_nodeC", STE), ("w_pe_brl", REDP), ("w_a1_ac_rib", lambda: sil("#131315")), ("w_ring", REDP)]
def mat_of(n):
    b = max((t for t in TAB if n.startswith(t[0])), key=lambda t: len(t[0]), default=None)
    return (b[1] if b else NYL)()

# ------------------------------------------------------------------ geometry
OBJ = {}
def load():
    for f in sorted(glob.glob(os.path.join(STL, "*.stl"))):
        n = os.path.basename(f)[:-4]
        if n.startswith("w_") and n in PATHS: continue
        if os.path.getsize(f) < 100: continue
        bpy.ops.wm.stl_import(filepath=f, global_scale=S); o = bpy.context.selected_objects[0]; o.name = n
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
        for p in o.data.polygons: p.use_smooth = True
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(28))
        except Exception: pass
        o.data.materials.clear(); o.data.materials.append(mat_of(n))
        if n.startswith("cell_") and n[5:].isdigit():                  # poles in bare aluminium
            o.data.materials.append(ALU()); zt = max(v_.co.z for v_ in o.data.vertices)
            for p in o.data.polygons:
                if p.center.z > zt - 4.8 * S: p.material_index = 1
        o.select_set(False); OBJ[n] = o
PATHS = json.load(open(os.path.join(HERE, "harness17_paths.json")))
R_, K_, Y_, B_, G_, W_, O_, GR_, V_ = "#C4161C", "#131315", "#E0B41E", "#1E5FC2", "#1E8E46", "#ECEAE4", "#E46A1B", "#8A8D92", "#7A4BB0"
COND = {"w_p1a": [R_], "w_p1b": [R_], "w_p3": [R_], "w_p2": [K_], "w_p4": [K_], "w_h1_shunt": [R_, K_, Y_, B_, G_, W_, O_, V_], "w_h2_bplus_a": [R_], "w_h2_bplus_b": [R_], "w_h2_load_a": [O_], "w_h2_load_b": [O_],
        "w_h2_gnd": [K_], "w_h2b_chassis": [G_], "w_h3_coil": [R_, K_], "w_h3_relay_86": [Y_], "w_h3_relay_85": [K_], "w_h5_acsense_a": [W_], "w_h5_acsense_b": [W_], "w_h3_cn301": [B_, K_],
        "w_h4_btn": [W_, K_], "w_h4_led": [R_, K_, G_], "w_h4_ntc": [V_, K_], "w_h6_fan": [R_, K_], "w_h7_coax": [K_], "w_a1_ac_in": [K_, W_], "w_a2_ac_out": [K_, W_], "w_a3_pe_in": [G_], "w_a3_pe_out": [G_],
        "w_p3b": [R_], "w_p4b": [K_], "w_a2_l": [K_], "w_a2_n": [W_], "w_a2_fg": [G_], "w_a1_pe": [G_], "w_a3_pe_ch": [G_], "w_pe_bf": [G_], "w_pe_la": [G_], "w_pe_lb": [G_]}
def smooth_path(pts, step=1.5):
    p = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(8, int(s[-1] / step)); t = np.linspace(0, s[-1], n)
    # Catmull-Rom on the 3 mm nodes
    out = []
    P_ = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    for x in t:
        i = min(np.searchsorted(s, x, side="right") - 1, len(p) - 2); u = (x - s[i]) / max(s[i + 1] - s[i], 1e-9); a, b, c, d = P_[i], P_[i + 1], P_[i + 2], P_[i + 3]
        out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - 3 * c + d - a) * u ** 3))
    return np.array(out)
def frames(p):
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.cross(t[0], [0, 0, 1.0]); n = n if np.linalg.norm(n) > 0.1 else np.cross(t[0], [0, 1.0, 0]); n /= np.linalg.norm(n); N = [n]
    for i in range(1, len(p)):
        v = N[-1] - t[i] * np.dot(N[-1], t[i]); N.append(v / np.linalg.norm(v))
    N = np.array(N); return t, N, np.cross(t, N)
def curve(name, p, r, material):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r * S; cu.bevel_resolution = 5; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(p) - 1)
    for k, q in enumerate(p): sp.points[k].co = (q[0] * S, q[1] * S, q[2] * S, 1)
    sp.use_smooth = True; o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); cu.materials.append(material); OBJ[name] = o; return o
def wires():
    for n, w in PATHS.items():
        p = smooth_path(w["pts"]); cols = COND.get(n, [GR_]); k = len(cols); r = w["r"]
        if k == 1: curve(n, p, r, sil(cols[0])); continue
        t, N, B = frames(p); rs = {2: r / 2, 3: r / 2.15, 8: r / 3.3}.get(k, r / 2.5); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        ring = k - 1 if k == 8 else k; rr = r - rs; pitch = 34.0 if k < 8 else 55.0
        for j, c in enumerate(cols):
            if k == 8 and j == 0: q = p
            else:
                a = 2 * math.pi * ((j - (1 if k == 8 else 0)) / ring + s / pitch); q = p + rr * (np.cos(a)[:, None] * N + np.sin(a)[:, None] * B)
            curve(f"{n}#{j}", q, rs, sil(c))
def pixels():
    """309 lit spots on the diffuser front face (LED 4.6 mm behind it; spot radius is a guess for 3 mm opal acrylic)."""
    d = json.load(open(os.path.join(HERE, "led_pixels17.json"))); v, f = [], []; xf = max((OBJ["diffuser_f"].matrix_world @ Vector(c)).x for c in OBJ["diffuser_f"].bound_box) + 0.05 * S
    for y, z in d["px"]:
        n0 = len(v); v += [(xf, (y + 2.9 * math.cos(a)) * S, (z + 2.9 * math.sin(a)) * S) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]; f.append(tuple(range(n0, n0 + 24)))
    me = bpy.data.meshes.new("diffuser_px"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("diffuser_px", me); sc.collection.objects.link(o); me.materials.append(LED()); OBJ["diffuser_px"] = o
def bms_glb():
    f = next((f_ for f_ in (os.path.join(HERE, "bms.glb"), os.path.expanduser("~/.cache/bms/bms.glb")) if os.path.exists(f_)), "")
    if not os.path.exists(f) or "--nobms" in A: return
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in before]; ms = [o for o in new if o.type == "MESH"]
    bpy.context.view_layer.update()
    def bb(os_):
        P_ = [o.matrix_world @ Vector(c) for o in os_ for c in o.bound_box]; return np.array([[min(q[i] for q in P_), max(q[i] for q in P_)] for i in range(3)])
    brd = [o for o in ms if max(o.dimensions) > 0.12] or ms
    b = bb(brd); print("bms glb board bbox", b.tolist())
    root = bpy.data.objects.new("bms_root", None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    k = 1000 * S; tx, ty = (BMS[0] + BMS[1]) / 2 * S, (BMS[2] + BMS[3]) / 2 * S
    zb = min(bb(brd)[2]); root.scale = (k, k, k)
    root.location = (tx - b[0].mean() * k, ty - b[1].mean() * k, BMSZ[0] * S - b[2][0] * k)
    for n in [n for n in OBJ if n.startswith(("bms_pcb", "bms_hdr_j1", "bms_usbc", "bms_ac05", "bms_k1101", "bms_esp32", "bms_l301", "bms_f"))]:
        bpy.data.objects.remove(OBJ.pop(n), do_unlink=True)
    for i, o in enumerate(new):
        if o.type == "MESH": OBJ[f"bmsglb_{i}"] = o
    for m in bpy.data.materials:                                   # black solder mask (Chris 2026-11-30)
        if m.use_nodes and "Principled BSDF" in m.node_tree.nodes and m.name not in MATS:
            b_ = m.node_tree.nodes["Principled BSDF"]; c = b_.inputs["Base Color"].default_value
            if "mask" in m.name.lower() or (0.38 < c[0] < 0.46 and 0.4 < c[1] < 0.5 and 0.25 < c[2] < 0.33) or (c[1] > c[0] * 1.15 and c[1] > c[2] * 1.02 and b_.inputs["Metallic"].default_value < 0.5):
                b_.inputs["Base Color"].default_value = hexc("#0A0B0C"); b_.inputs["Roughness"].default_value = 0.35; b_.inputs["Alpha"].default_value = 1.0
            print("bms material", m.name, [round(x, 2) for x in c[:]], round(b_.inputs["Alpha"].default_value, 2))
def bms_fuses():
    """F201 / F202: KiCad has no 3517 clip model, so draw the cartridge and two clips inside the 26.4 x 7.0 x 8.7 envelope of tower17."""
    if "--nobms" in A: return
    for nm, yf in (("bms_fuse201", 17.5), ("bms_fuse202", 29.0)):
        z = BMSZ[1]
        def add(kind, n, loc, m, **k):
            getattr(bpy.ops.mesh, "primitive_" + kind)(location=[v * S for v in loc], **k); o = bpy.context.object; o.name = n; o.data.materials.append(m); OBJ[n] = o; return o
        g = add("cylinder_add", nm + "_glass", (94.3, yf, z + 4.6), mat("glass", "#DDE6EA", 0, 0.05, 0, None, 0, alpha=0.28), radius=2.4 * S, depth=13.0 * S, rotation=(0, math.pi / 2, 0))
        add("cylinder_add", nm + "_wire", (94.3, yf, z + 4.6), STE(), radius=0.25 * S, depth=13.0 * S, rotation=(0, math.pi / 2, 0))
        for sx in (-1, 1):
            add("cylinder_add", f"{nm}_cap{sx}", (94.3 + sx * 8.2, yf, z + 4.6), STE(), radius=2.6 * S, depth=3.4 * S, rotation=(0, math.pi / 2, 0))
            o = add("cube_add", f"{nm}_clip{sx}", (94.3 + sx * 8.4, yf, z + 3.4), STE(), size=1.0); o.scale = (5.0 * S, 6.2 * S, 6.8 * S)
def decals():
    W_ = mat("print_white", "#D9DBDE", 0, 0.5, 0, None, 0)
    def top_z(n):
        o = OBJ.get(n); return max((o.matrix_world @ Vector(c)).z for c in o.bound_box) / S if o else None
    for n, txt, x, y, size, rot in (("inverter_nts400p", "NTS-400P-112", 30, 67, 7.5, 0), ("inverter_nts400p", "400 W  PURE SINE  120 VAC", 30, 57, 3.6, 0), ("contactor", "GV14", 126, -50, 9, 0),
                                    ("fuseholder_bplus", "B+ 5A", None, None, 2.6, 90), ("fuseholder_load", "LOAD+ 2A", None, None, 4.4, 90), ("fuseholder_acsense", "AC 1A", None, None, 5.0, 0)):
        z = top_z(n)
        if z is None: continue
        if x is None: o_ = OBJ[n]; x, y = [sum((o_.matrix_world @ Vector(c))[k] for c in o_.bound_box) / 8 / S for k in (0, 1)]
        cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.size = size * S; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.02 * S
        o = bpy.data.objects.new(f"decal_{txt}", cu); sc.collection.objects.link(o); o.location = (x * S, y * S, (z + 0.05) * S); o.rotation_euler = (0, 0, math.radians(rot)); cu.materials.append(W_)
        OBJ[f"{n}~{txt}"] = o
BMS, BMSZ = (-105.0, 108.4, -20.0, 45.0), (321.3, 322.9)

# ------------------------------------------------------------------ stage
def stage():
    """world: soft vertical gradient so metal has something to reflect; the camera sees a plain backdrop colour."""
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; out = nt.nodes["World Output"]; bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], cr.inputs[0]); e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, hexc("#3A3B3F"); e[1].position, e[1].color = 1.0, hexc("#F4F6FA"); m = e.new(0.35); m.color = hexc("#8E9298")
    nt.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.75
    bg2 = nt.nodes.new("ShaderNodeBackground"); bg2.name = "backdrop"; bg2.inputs[0].default_value = hexc(BACK); bg2.inputs[1].default_value = 1.0
    lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(bg2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
DARK = "--dark" in A
BACK, FLOOR = ("#33363B", "#3B3E44") if DARK else ("#E9EBEE", "#DADDE1")
def area(loc, target, size, power, color="#FFFFFF", sy=None):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size = size; l.size_y = sy or size; l.energy = power; l.color = hexc(color)[:3]
    o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc; d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); return o
def set_scene(zfloor, focal, view, floor=None):
    floor = floor or FLOOR
    for o in list(sc.collection.objects):
        if o.name.startswith(("a.", "floor")) or o.type == "LIGHT": bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, zfloor * S)); f = bpy.context.object; f.name = "floor"; fm = mat("floor" + floor, floor, 0, 0.38, 0, None, 0, spec=0.35); f.data.materials.append(fm)
    nt = fm.node_tree                                             # fade the floor into the backdrop: no hard horizon
    if "fade" not in nt.nodes:
        out = nt.nodes["Material Output"]; tc = nt.nodes.new("ShaderNodeTexCoord"); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; mr = nt.nodes.new("ShaderNodeMapRange"); mr.name = "fade"
        mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = 2.6; mr.inputs["From Max"].default_value = 8.5; em = nt.nodes.new("ShaderNodeEmission"); em.name = "fade_em"; em.inputs[0].default_value = hexc(BACK); mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tc.outputs["Object"], ln.inputs[0]); nt.links.new(ln.outputs["Value"], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(nt.nodes["Principled BSDF"].outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    v = Vector(view).normalized(); rt = v.cross(Vector((0, 0, 1))).normalized(); ft = Vector(focal) * S
    area(ft + v * 5 - rt * 6.5 + Vector((0, 0, 7)), ft, 4.5, 900, "#FFF6EC")                # key
    fl = area(ft + v * 4 + rt * 8 + Vector((0, 0, 3)), ft, 5.0, 260, "#E6EEFF"); fl.visible_glossy = False                  # fill
    area(ft - v * 6 - rt * 4 + Vector((0, 0, 6)), ft, 3.0, 700, "#FFFFFF", 6)               # rim
    area(ft - v * 5 + rt * 6 + Vector((0, 0, 4)), ft, 2.5, 420, "#FFEBDD", 6)               # rim 2
    area(ft + Vector((0, 0, 9)), ft, 7.0, 600)                                                # top softbox
    fr = area(ft + v * 10 + Vector((0, 0, 1.5)), ft, 7.0, 650); fr.visible_glossy = False      # no white sheen on the red paint
                                        # front: fills the faces the camera sees
def cam(focal, view, dist, lens=70, dof=None, up=None):
    c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); v = Vector(view).normalized(); ft = Vector(focal) * S
    o.location = ft + v * dist * S; d = ft - o.location; o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); c.clip_end = 1000
    if dof: c.dof.use_dof = True; c.dof.focus_distance = dist * S; c.dof.aperture_fstop = dof
    sc.camera = o
def glow(v):
    for k in ("diffuser_glow",):
        if k in MATS: MATS[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
def vis(keep=None, hide=()):
    for n, o in OBJ.items():
        k = (keep is None or n.startswith(tuple(keep))) and not n.startswith(tuple(hide)) if hide else (keep is None or n.startswith(tuple(keep)))
        o.hide_render = not k
def move(off):
    for n, o in OBJ.items():
        k = max((p for p in off if n.startswith(p)), key=len, default=None)
        o.delta_location = Vector(off[k]) * S if k else Vector((0, 0, 0))
LIDOFF = ("lid", "ant_", "w_h7_coax", "tie_w_h7", "screws_lid", "panel_in", "panel_out", "panel_push", "screws_panel", "pem_lid", "w_a1", "w_a2", "w_a3", "tie_w_a1", "tie_w_a3", "w_h4_btn", "tie_w_h4_btn")
SHELL_ = ("body_half", "lid", "plate_", "screws_front", "screws_rear", "screws_lid", "pem_", "feet", "screws_pe", "pe_", "w_pe_", "w_h2b", "ring_chassis", "w_ring_chassis", "screws_imd", "imd_", "diffuser", "pipe", "panel_", "screws_panel")
# name: (keep, hide, focal, view direction, distance, lens, floor z, aspect, exposure)
CLOSE = {
    "bms": (None, LIDOFF + SHELL_ + ("side_pads",), (0, 15, 322), (0.35, -0.75, 1.0), 620, 85, 200, 0.62, -0.7),
    "bms_fuses": (None, LIDOFF + SHELL_ + ("side_pads",), (94, 20, 325), (0.6, 0.5, 0.95), 190, 85, 200, 0.75, -0.7),
    "bms_conn": (None, LIDOFF + SHELL_ + ("side_pads",), (90, -20, 320), (0.5, -1.0, 0.8), 260, 85, 200, 0.75, -0.5),
    "powerbay": (None, LIDOFF + SHELL_ + ("side_pads", "bms", "inverter", "deck2", "posts_d2", "w_", "tie_", "plug_j", "bmsglb", "fan", "screws_bms"), (60, -40, 265), (0.4, -0.9, 0.9), 480, 85, 200, 0.7, -0.5),
    "contactor_sb": (None, LIDOFF + SHELL_ + ("side_pads",), (70, -55, 275), (0.7, -0.9, 0.7), 420, 85, 200, 0.75, -0.6),
    "mrbf": (None, LIDOFF + SHELL_ + ("side_pads",), (60, -40, 280), (0.5, -1.0, 0.55), 300, 85, 200, 0.72, -0.5),
    "fuse5191": (None, LIDOFF + SHELL_ + ("side_pads", "ledboard", "panel_", "plug_led", "w_h4_led", "tie_w_h4_led", "tie_w_a3_pe_ch"), (118, 22, 275), (1.0, 0.25, 0.8), 270, 85, 200, 0.75, -0.3),
    "shunt": (None, LIDOFF + SHELL_ + ("side_pads",), (-105, -45, 262), (-0.8, -0.8, 0.8), 260, 85, 200, 0.75, -0.5),
    "relay": (None, LIDOFF + SHELL_ + ("side_pads", "flex_", "fan", "screws_fan", "w_h6_fan", "bms", "bmsglb", "screws_bms", "posts_bms", "plug_j", "w_h5", "w_h1"), (-128, 28, 283), (-0.8, 0.75, 0.8), 290, 85, 200, 0.75, -0.1),
    "charger_mount": (("deck1", "charger", "chg_", "screws_chg", "term_chg", "screws_deck1"), (), (-24, -25, 236), (0.35, -1.0, 0.7), 420, 85, 200, 0.6, 0.0),
    "decks": (("deck1", "deck2", "charger", "inverter", "chg_", "screws_chg", "posts_d2", "screws_d2", "screws_deck1", "relay", "bay_standoffs", "bms", "bmsglb", "fan", "screws_inv"), (), (0, 10, 270), (0.7, -1.0, 0.55), 900, 85, 200, 0.75, -0.5),
    "flex": (("cell_", "bus_pack", "bus_A", "bus_B", "bus_C", "rail_", "module_endplates", "mylar", "screws_t", "flex_", "g10_floor"), (), (-20, 6, 212), (-0.35, -0.55, 1.0), 800, 85, 0.5, 0.65, -0.4),
    "flex_tap": (("cell_", "bus_", "mylar", "screws_t", "flex_ccs"), (), (-74, 24, 211), (-0.5, -0.4, 0.8), 130, 85, 100, 0.78, -0.4),
    "flex_bend": (None, LIDOFF + SHELL_ + ("side_pads",), (-150, 36, 270), (-1.0, 0.55, 0.4), 360, 85, 150, 0.9, -0.4),
    "led": (None, (), (178, 0, 170), (1.0, -0.38, 0.10), 900, 85, -19.5, 1.15, -0.7),
    "led_back": (("ledboard", "panel_spacers", "panel_standoffs", "plug_led", "w_h4_led"), (), (160, -60, 290), (-1.0, -0.6, 0.35), 260, 85, 100, 0.78, -0.3),
    "busbars": (("bus_pack", "bus_A", "bus_B", "bus_C", "cell_", "screws_term", "screws_tap", "mylar", "rail_", "module_endplates", "g10_floor", "so_deck1"), (), (0, 0, 205), (0.5, -0.9, 0.8), 860, 85, 0.5, 0.7, -0.4),
    "bus_joint": (("bus_pack", "bus_A", "bus_B", "bus_C", "cell_", "screws_term", "screws_tap", "mylar"), (), (104, -26, 214), (0.5, -0.8, 0.8), 210, 85, 100, 0.75, -0.4),
    "endplate": (("module_endplates", "cell_", "rail_", "g10_floor", "rods", "rodnuts", "tnuts", "so_deck1", "mylar"), (), (130, -20, 105), (1.0, -0.8, 0.5), 800, 85, 0.5, 0.9, -0.3),
    "sidestop": (("body_half_B", "side_pads", "module_endplates", "cell_", "rail_", "g10_floor", "rods", "rodnuts"), (), (150, 72, 190), (0.9, -0.8, 0.9), 260, 85, 100, 0.75, -0.3),
    "harness_front": (None, LIDOFF + SHELL_ + ("side_pads", "ledboard", "panel_", "plug_led", "w_h4_led", "tie_w_h4_led", "tie_w_a3_pe_ch"), (105, -10, 295), (1.0, -0.55, 0.75), 470, 85, 200, 0.75, -0.4),
    "harness_rear": (None, LIDOFF + SHELL_ + ("side_pads",), (-120, 20, 300), (-1.0, -0.5, 0.75), 380, 85, 200, 0.75, -0.5),
    "lid": (("lid", "ant_", "screws_lid", "panel_inlet", "panel_outlet", "panel_push", "screws_panel", "sb175", "pem_lid"), (), (5, 0, 330), (0.5, -0.8, 0.9), 1200, 85, 255, 0.62, -0.2),
    "antenna": (None, (), (56, -47, 392), (0.75, -0.9, 0.55), 330, 85, -20, 0.75, -0.2),
    "antenna_top": (None, (), (30, 0, 380), (0.55, -0.8, 0.75), 900, 85, -20, 0.7, -0.2),
    "fan_rear": (None, ("lid", "ant_", "w_h7_coax", "tie_w_h7", "screws_lid"), (-150, 8, 290), (-1.0, -0.25, 0.25), 520, 85, -20, 0.85, 0.7),
    "feet_bot": (("body_half", "feet", "screws_hold", "module_endplates", "plate_"), (), (0, 0, 0), (0.4, -0.8, -0.55), 900, 85, -3000, 0.8, -0.1),
}
ORTHO = {"ortho_front": ((0, 0, 187), (1, 0, 0), 470, 0.1), "ortho_side": ((4, 0, 187), (0, -1, 0), 520, -0.9), "ortho_top": ((4, 0, 187), (0, 0, 1), 470, -2.0)}
CUTTERS = []
def section(y, keep_parts=None):
    """boolean-cut everything at y (keeps +y side)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, (y - 200) * S, 150 * S)); c = bpy.context.object; c.scale = (8, 4, 8); c.name = "cutter"; c.hide_render = True
    for n, o in OBJ.items():
        if o.type != "MESH" or o.hide_render: continue
        bb = [o.matrix_world @ Vector(q) for q in o.bound_box]; lo, hi = min(q.y for q in bb) / S, max(q.y for q in bb) / S
        if hi < y: o.hide_render = True
        elif lo < y:
            md = o.modifiers.new("cut", "BOOLEAN"); md.object = c; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    for n, o in OBJ.items():
        if o.type == "CURVE":
            q = np.array([p.co[:3] for p in o.data.splines[0].points]) / S
            if q[:, 1].mean() < y: o.hide_render = True
def shot(name, ar=0.75):
    sc.render.resolution_x = RW; sc.render.resolution_y = int(RW * ar); sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.path.join(OUT, name + ".png")
    import time; t = time.time(); e0 = sc.view_settings.exposure; look(LOOK, e0); bs = 1.02 * 2 ** -sc.view_settings.exposure   # same light backdrop in every view
    sc.world.node_tree.nodes["backdrop"].inputs[1].default_value = bs
    for m_ in bpy.data.materials:
        if m_.name.startswith("floor") and "fade_em" in m_.node_tree.nodes: m_.node_tree.nodes["fade_em"].inputs[1].default_value = bs
    bpy.ops.render.render(write_still=True)
    if "--both" in A:                                          # same render saved in the other colour settings too
        for k, de in (("agx", 0.0), ("neutral", -0.7), ("neutral", -1.4)):
            look(k, e0); sc.view_settings.exposure += de; bpy.data.images["Render Result"].save_render(os.path.join(OUT, f"{name}__{k}{de:+.1f}.png"), scene=sc)
    print(f"RENDERED {name} {time.time() - t:.0f} s", flush=True)

SHELL = ("body_half", "lid", "ant_", "w_h7_coax", "tie_w_h7", "plate_", "screws_front", "screws_rear", "screws_lid", "screws_pe", "screws_imd", "pem_", "feet", "panel_in", "panel_out", "panel_push", "screws_panel", "pipe", "w_a3", "tie_w_a3", "w_pe_", "w_h2b", "pe_", "imd_", "ring_chassis", "w_ring_chassis")
MODULE = ("cell_", "g10_floor", "module_endplates", "rods", "rodnuts", "tnuts", "rail_", "mylar", "g10_spacers", "so_", "bus_pack", "bus_A", "bus_B", "bus_C", "screws_term", "screws_tap")
if __name__ == "__main__":
    load(); wires(); pixels(); bms_glb(); bms_fuses(); decals(); stage(); print("objects", len(OBJ), flush=True)
    for v in VIEWS:
        for o in list(OBJ.values()):                             # a section must not leave its cut in the views after it
            for m_ in [m_ for m_ in o.modifiers if m_.name.startswith("cut")]: o.modifiers.remove(m_)
        for o in [o for o in bpy.data.objects if o.name.startswith("cutter")]: bpy.data.objects.remove(o, do_unlink=True)
        move({}); vis(); glow(0.8); sc.view_settings.exposure = 0.0
        if v == "hero":
            glow(7.0); set_scene(-19.5, (0, 0, 190), (1.0, -0.72, 0.34)); cam((0, 0, 182), (1.0, -0.62, 0.27), 1800, 85); shot("v17b_01_hero")
        elif v == "rear":
            set_scene(-20, (0, 0, 190), (-1.0, -0.75, 0.4)); cam((0, 0, 182), (-1.0, -0.75, 0.36), 1800, 85); shot("v17b_02_rear")
        elif v == "open":
            vis(hide=("lid", "ant_", "w_h7_coax", "tie_w_h7", "screws_lid", "panel_in", "panel_out", "panel_push", "screws_panel", "pem_lid", "w_a1", "w_a2", "w_a3", "tie_w_a1", "tie_w_a3", "w_h4_btn", "tie_w_h4_btn"))
            set_scene(-19.5, (0, 0, 250), (0.62, -1.0, 0.95)); cam((8, 0, 300), (0.42, -0.8, 1.25), 1150, 85); shot("v17b_03_open")
        elif v == "harness":
            vis(hide=SHELL + LIDOFF + ("screws_hold",)); set_scene(0.5, (0, 0, 230), (-0.55, -1.0, 0.7)); cam((0, 0, 172), (-0.55, -1.0, 0.55), 1620, 85); shot("v17b_04_harness")
        elif v == "top":
            sc.view_settings.exposure = -0.7; vis(hide=SHELL + LIDOFF + ("screws_hold",)); set_scene(-2, (0, 0, 300), (0, -0.25, 1)); cam((0, 0, 290), (0.0, -0.14, 1), 1150, 85); shot("v17b_05_top", 0.6)
        elif v in ("current", "current_code", "conv", "conv_code"):                         # high-current path only (run alone: the cells are cut down to their poles)
            import bmesh
            P_ = ("bus_pack_pos", "bolt_5191", "nut_5191_m10", "bs5191_", "strap_main", "nut_strap_top", "nut_foot", "bolt_foot", "bus_mod_in", "hw_ct_stud", "nut_ct", "bus_mod_pos", "bs2151_", "bolt_2151", "nut_2151",
                  "lug_pos", "w_p1a", "w_p1b", "w_p3", "plug_pp45_pos", "relay_tab_30", "relay_tab_87", "plug_relay_30", "plug_relay_87", "sb175_contact_pos", "hw_sb_stud_pos", "hw_sb_nut_pos")
            N_ = ("bus_pack_neg", "bolt_nodeA", "nut_nodeA", "shunt_bar", "bolt_nodeB", "nut_nodeB", "bus_mod_neg", "lug_neg", "w_p2", "w_p4", "plug_pp45_neg", "sb175_contact_neg", "hw_sb_stud_neg", "hw_sb_nut_neg")
            X_ = ("bus_A", "bus_B", "bus_C", "screws_term", "cell_")
            G_ = ("contactor", "sb175_housing", "relay_body")
            for n, o in OBJ.items():
                if n.startswith("cell_") and n[5:].isdigit() and not o.get("poles"):
                    zt = max(q.co.z for q in o.data.vertices); bm = bmesh.new(); bm.from_mesh(o.data)
                    bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.z < zt - 4.6 * S], context="VERTS"); bm.to_mesh(o.data); bm.free(); o["poles"] = 1; o.data.materials.clear(); o.data.materials.append(ALU())
            ghost = mat("ghost", "#9AA3AD", 0, 0.25, 0.2, None, 0, alpha=0.13)
            for n, o in OBJ.items():
                if n.startswith(G_) and o.type == "MESH": o.data.materials.clear(); o.data.materials.append(ghost)
            if v in ("current_code", "conv_code"):
                cp, cn, cx = mat("cc_pos", "#C8241B", 0.75, 0.3, 0.3, None, 0), mat("cc_neg", "#1D5FC4", 0.75, 0.3, 0.3, None, 0), mat("cc_ser", "#D9A03A", 0.85, 0.3, 0.2, None, 0)
                for n, o in OBJ.items():
                    m_ = cp if n.startswith(P_) else cn if n.startswith(N_) else cx if n.startswith(X_) and n != "g10_floor" else None
                    if m_ is not None and not n.startswith(G_) and o.type in ("MESH", "CURVE"): o.data.materials.clear(); o.data.materials.append(m_)
            if v.startswith("conv"):                                   # how the high current reaches the charger and inverter: seen from the rear, +y side
                C_ = ("charger_npb360", "inverter_nts400p", "term_chg_tb")
                vis(keep=P_ + N_ + X_ + G_ + C_ + ("relay_body",), hide=("g10_floor",))
                set_scene(190, (-60, 10, 260), (-1.0, 0.7, 0.6)); sc.view_settings.exposure = -0.2
                cam((-70, 8, 262), (-1.0, 0.62, 0.62), 900, 85); shot("v17b_12_" + v, 0.68); continue
            vis(keep=P_ + N_ + X_ + G_, hide=("g10_floor", "bs5191_body~", "contactor~", "nut_ct~")); set_scene(190, (0, 0, 250), (0.4, -1.0, 0.75)); sc.view_settings.exposure = -0.2
            cam((2, -8, 250), (0.42, -1.0, 0.78), 1010, 85); shot("v17b_11_" + v, 0.6)
        elif v in CLOSE:
            keep, hide, foc, view, dist, lens, zf, ar, expo = CLOSE[v]
            vis(keep=keep, hide=hide or ()); glow(7.0 if v == "led" else 0.8); set_scene(zf, foc, view); sc.view_settings.exposure = min(expo + 0.2, 0.3)
            cam(foc, view, dist, lens); shot("v17c_" + v, ar)
        elif v in ORTHO:
            foc, view, sca, ex = ORTHO[v]; vis(); set_scene(-20, foc, view); sc.view_settings.exposure = ex
            cam(foc, view, 3000, 50); sc.camera.data.type = "ORTHO"; sc.camera.data.ortho_scale = sca * S; shot("v17c_" + v, 0.95)
        elif v == "module":
            vis(keep=MODULE); set_scene(0.5, (0, 0, 100), (1.0, -1.0, 0.6)); cam((0, 0, 100), (0.9, -1.0, 0.62), 1400, 85); shot("v17b_06_module")
        elif v == "exploded":
            vis(keep=MODULE + ("deck1", "screws_deck1")); move({"g10_floor": (0, 0, -110), "mylar_liner": (0, 0, -60), "mylar_cap": (0, 0, 70), "mylar_cap": (0, 0, 62), "rail_": (0, 0, 110), "bus_": (0, 0, 165), "screws_term": (0, 0, 190), "screws_tap": (0, 0, 187), "so_": (0, 0, 225), "deck1": (0, 0, 265), "screws_deck1": (0, 0, 295), "rodnuts": (0, 0, 0), "cell_": (0, 0, 0), "g10_floor": (0, 0, -110)})
            # end plates apart
            set_scene(-115, (0, 0, 150), (1.0, -1.0, 0.5)); cam((0, 0, 195), (0.9, -1.0, 0.40), 2000, 85); shot("v17b_07_exploded", 1.1)
        elif v == "feet":
            set_scene(-4000, (110, -40, 20), (1, -0.8, -0.6)); area((2, -3, -3), (1.4, -0.4, 0), 4, 350); cam((60, 0, 40), (0.8, -0.9, -0.5), 1100, 70); shot("v17b_08_feet")
        elif v == "section":
            vis(hide=("w_", "tie_")); set_scene(-20, (0, 0, 180), (0.15, -1.0, 0.2)); section(10.0); cam((0, 0, 184), (0.12, -1.0, 0.16), 1320, 85); shot("v17b_09_section", 0.95)
        elif v in ("turntable", "explode"):
            N = opt("--frames", 120); d_ = os.path.join(OUT, v); os.makedirs(d_, exist_ok=True); sc.render.resolution_x, sc.render.resolution_y = 1280, 960; sc.render.image_settings.file_format = "PNG"; sc.render.use_persistent_data = True
            if v == "turntable":
                glow(7.0); set_scene(-19.5, (0, 0, 190), (1.0, -0.72, 0.34)); cam((0, 0, 182), (1.0, -0.62, 0.27), 1800, 85)
                for i in range(N):
                    f = os.path.join(d_, f"{i:04d}.png")
                    if os.path.exists(f): continue
                    a = 2 * math.pi * i / N - math.atan2(0.62, 1.0); vw = Vector((math.cos(a), math.sin(a), 0.27)).normalized(); ft = Vector((0, 0, 182)) * S
                    sc.camera.location = ft + vw * 1800 * S; sc.camera.rotation_euler = (ft - sc.camera.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
            else:
                vis(hide=("screws_hold", "tie_w_a", "w_a1", "w_a2", "w_a3")); set_scene(-19.5, (0, 0, 190), (0.9, -1.0, 0.4)); cam((0, 0, 330), (0.9, -1.0, 0.33), 2700, 85)
                G = {"lid": 420, "ant_": 420, "w_h7_coax": 420, "tie_w_h7": 420, "screws_lid": 430, "panel_": 420, "pem_lid": 420, "screws_panel": 430, "plate_front": (170, 0, 0), "screws_front": (230, 0, 0), "pipe": (170, 0, 0), "screws_pe": (230, 0, 0), "plate_rear": (-170, 0, 0), "screws_rear": (-230, 0, 0), "screws_imd": (-230, 0, 0),
                     "body_half_A": (0, -230, 0), "body_half_B": (0, 230, 0), "pem_body": 0, "diffuser": (110, 0, 0), "ledboard": (70, 0, 0), "panel_standoffs": (45, 0, 0), "panel_spacers": (90, 0, 0), "screws_panelmount": (130, 0, 0), "antenna": (70, 0, 0), "feet": (0, 0, 0)}
                for i in range(N):
                    f = os.path.join(d_, f"{i:04d}.png")
                    if os.path.exists(f): continue
                    u = i / (N - 1); e = u * u * (3 - 2 * u); e2 = max(0, (u - 0.35) / 0.65); e2 = e2 * e2 * (3 - 2 * e2)
                    off = {k: (tuple(x * e for x in g) if isinstance(g, tuple) else (0, 0, g * e)) for k, g in G.items()}
                    up = {k: (0, 0, 170 * e2) for k in ("deck", "charger", "inverter", "g10_b", "g10_sb", "bus_mod", "bus_pack", "strap", "sb175", "contactor", "bs2", "bs5", "hw_", "nut_", "bolt_", "shunt", "relay", "term_", "posts_d2", "bay_", "bridge", "bms", "plug", "fuseh", "w_", "tie_", "lug", "ring", "fan", "nuts_fan", "screws_fan", "screws_deck1", "screws_chg", "screws_relay", "screws_d2", "screws_bay", "screws_bridge", "screws_bms", "screws_inv", "screws_sb", "flex", "ntc", "decal", "imd_", "pe_")}
                    up.update({"rail_": (0, 0, 80 * e2), "mylar_cap": (0, 0, 40 * e2), "bus_A": (0, 0, 110 * e2), "bus_B": (0, 0, 110 * e2), "bus_C": (0, 0, 110 * e2), "screws_term": (0, 0, 125 * e2), "screws_tap": (0, 0, 122 * e2), "so_": (0, 0, 135 * e2), "g10_floor": (0, 0, -60 * e2), "mylar_liner": (0, 0, -30 * e2)})
                    off.update({k: x for k, x in up.items() if k not in off}); move(off); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
            print("FRAMES", v, flush=True)
        elif v == "corner":
            vis(keep=MODULE + ("cell_",), hide=("bus_", "screws_t", "so_", "mylar_cap")); set_scene(0.5, (140, -60, 190), (1, -0.9, 0.7)); cam((140, -62, 188), (0.8, -1.0, 0.75), 330, 60, 8); shot("v17b_10_corner")
