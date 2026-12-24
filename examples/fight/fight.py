"""Boom vs Shadow Boom: the preview fight for the roblox-animation skill. Every pose is a function of time; every hit is solved on the real meshes.
blender -t N -b --factory-startup -P fight.py -- fit | still=0,40,90 | check=2 | render=0:290   out=<folder> res=854 spp=16"""
import sys, os, math, random, time, json; HERE = os.path.dirname(os.path.abspath(__file__)); ar = [a for a in sys.argv[sys.argv.index("--") + 1:]]; opt = dict(a.split("=", 1) if "=" in a else (a, "") for a in ar); sys.argv = sys.argv[:sys.argv.index("--") + 1]
sys.path[:0] = [r"C:\Users\ASUS\.claude\skills\roblox-animation\scripts", r"C:\Users\ASUS\RobloxShorts\story_string\anim"]
import bpy, film, lib, importlib.util
def skill(n):
    """the skill's own file, by path: the film folder has a look.py too"""
    sp = importlib.util.spec_from_file_location("sk_" + n, os.path.join(r"C:\Users\ASUS\.claude\skills\roblox-animation\scripts", n + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
look, knees, M, I, TC, HA, BD = (skill(n) for n in ("look", "knees", "motion", "interact", "touch_check", "hair", "body")); import numpy as np
from mathutils import Vector as V, Matrix, Euler
K, W, OUT = M.keys, math.radians, opt.get("out", HERE); FPS, G = 24, .05
# ---------------------------------------------------------------- stage
film.openset("street", ["Boom"]); sc = film.sc; bA = film.C["Boom"]
for o in bA.objs + [bA.A]: o.name = o.name.replace("Boom", "Shadow"); 
bA.name = "Shadow"; film.C.clear(); bB = film.loadone("Boom"); film.C["Boom"] = bB; WR = film.loadone("Wren"); film.C["Wren"] = WR; lib.tidy(); [(film.wire(c), film.hair_over_coat(c)) for c in (bB, WR)]; B, S, BOOM = bB, bA, bB
for c in (B, S, WR): knees.add(c)
for c in (B, S, WR): c.reset(); c.place((0, 0, 0), 0)
print("FT ankle points", knees.ankles(WR)); [BD.add(c) for c in (B, S, WR)]
WHO = dict(Boom=BOOM, Shadow=S, Wren=WR); CAST = (BOOM, S, WR)
for o in sc.objects:
    if o.type in ("MESH", "CURVE", "FONT") and not o.name.startswith("solid_") and not any(o in c.objs for c in CAST): o.hide_viewport = True      # the set is only needed in the render
TAILS = HA.Tails(WR, [["Wren_twin-1"], ["Wren_twin1"], ["Wren_tieEnd-1_0"], ["Wren_tieEnd-1_1"], ["Wren_tieEnd1_0"], ["Wren_tieEnd1_1"]]); [HA.solids(c) for c in (S, BOOM)]
def dye(c):
    """Shadow Boom: the same boy, night colours"""
    for o in c.objs:
        if o.type != "MESH": continue
        for i, m in enumerate(o.data.materials):
            if not m or "face" in o.name: continue
            n = o.name.lower(); mm = m.name.lower(); m = m.copy(); o.data.materials[i] = m; b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
            if not b: continue
            col = (.50, .55, .78) if "hair" in mm or "hair" in n or mm.startswith("handle30") else (.16, .008, .014) if any(k in n for k in ("strap", "bag", "toggle")) else (.016, .014, .034) if any(k in n for k in ("coat", "slv", "tail", "hood", "collar", "placket")) else (.012, .012, .02) if any(k in n for k in ("bleg", "shoe", "sole")) else None
            if col: inp = b.inputs["Base Color"]; [m.node_tree.links.remove(l) for l in list(inp.links)]; inp.default_value = (*col, 1)
    if "mats" in opt: print("MATS", sorted({(o.name, m.name) for o in c.objs if o.type == "MESH" for m in o.data.materials if m}))
dye(S)
def pbr(n, col, r=.7, em=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = r
    if em: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = em
    return m
def mesh(n, vs, fs, mats, idx=None):
    me = bpy.data.meshes.new(n); me.from_pydata(vs, [], fs); [me.materials.append(m) for m in mats]
    if idx: me.polygons.foreach_set("material_index", idx)
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
def crate(n, s=.34):
    """planks, frame and a cross on each side"""
    wood, dark = bpy.data.materials.get("crateA") or pbr("crateA", (.36, .19, .08)), bpy.data.materials.get("crateB") or pbr("crateB", (.20, .095, .035)); vs, fs, ix = [], [], []
    def box(c, d, m, R=Matrix()):
        k = len(vs); vs.extend((R @ V((c[0] + x * d[0] / 2, c[1] + y * d[1] / 2, c[2] + z * d[2] / 2))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)); fs.extend([k + a for a in q] for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))); ix.extend([m] * 6)
    h = s / 2; t = .035; box((0, 0, 0), (s - .03,) * 3, 1)
    for ax in range(3):
        for e in (-1, 1):
            R = (Matrix.Rotation(W(90), 4, "Y") if ax == 0 else Matrix.Rotation(W(90), 4, "X") if ax == 1 else Matrix())
            for i in range(4): box(((i - 1.5) * s / 4, 0, e * (h - .012)), (s / 4 - .008, s - .01, .018), 0, R)
            if ax < 2:
                for q in (-1, 1): box((q * (h - t / 2), 0, e * (h - .004)), (t, s, .012), 1, R); box((0, q * (h - t / 2), e * (h - .004)), (s, t, .012), 1, R)
    o = mesh(n, vs, fs, [wood, dark], ix); return o
CR = crate("Crate"); CX, CY = 2.15, 3.80; ST = [crate("Stack%d" % i) for i in range(3)]; ST[0].location = (CX, CY, G + .17); ST[1].location = (CX + .42, CY + .1, G + .17); ST[1].rotation_euler.z = .3; ST[2].location = (CX + .40, CY + .08, G + .51); ST[2].rotation_euler.z = -.15
# ---------------------------------------------------------------- time: hit-stop. HITS = moment in the action, seconds held, shake, size of the flash
HITS = [(.25, .07, .5, .45), (.72, .07, .5, .45), (2.10, .20, 1.2, 1.), (3.95, .05, .5, 0), (6.95, .27, 1.0, .8), (7.90, .34, 1.9, 1.5), (8.55, .04, 1.3, 0)]
TW, INS = 5.30, 1.40                                                             # Wren jumps in here: before it Boom fights, after it she does (inside, her part runs on t = T - INS)
END = 12.9
def act_time(r):
    for h, d, *_ in HITS:
        if r <= h: return r
        if r < h + d: return h + (r - h) * .05
        r -= d * .95
    return r
def real_time(t): return t + sum(d * .95 for h, d, *_ in HITS if h < t - 1e-6)
N = int(real_time(END) * FPS)
# ---------------------------------------------------------------- how far apart they stand at each contact (found by `fit`)
D = dict(b1=1.0, b2=1.0, body=.95, catch=1.15, ko=.95, bump=1.15, up=.835)
fp = os.path.join(HERE, "dist.json")
if os.path.exists(fp): D.update(json.load(open(fp)))
if "D" in opt: k_, v_ = opt["D"].split(":"); D[k_] = float(v_)
Y0 = 3.0
def xB(t): return K(t, (0, -.60), (.26, -.60), (.42, -.70), (.74, -.70), (.92, -.82), (1.28, -1.02), (1.72, -1.02), (2.08, -.58), (2.6, -.58), (3.95, -.62), (4.15, -.76), (5.3, -.72), (5.56, -.72), (5.72, -.80), (6.15, -.72), (6.42, -.60), (6.50, -.56), (7.4, -.50), (7.75, -.50), (8.65, LX - 1.02), (9.4, LX - 1.02), (9.9, LX - 1.06), (11.5, LX - 1.06))
def xS(t):
    b1, b2, bd, ca, ko = -.60 + D["b1"], -.70 + D["b2"], -.58 + D["body"], -.72 + D["catch"], -.56 + D["ko"]
    return K(t, (0, b1 + .16), (.24, b1), (.45, b1), (.71, b2), (1.0, b2 + .05), (1.45, .34), (1.75, .34), (2.09, bd), (2.12, bd + .02), (2.20, bd + .20), (2.45, bd + .64), (2.9, CX), (3.3, CX), (3.62, 1.95), (4.35, 1.95), (4.5, 2.0), (5.52, ca), (5.72, ca - .095), (6.15, ca + .025), (6.49, ko), (6.52, ko + .012), (6.535, ko + .05), (6.57, ko + .28), (6.61, ko + .52), (6.70, ko + .74), (7.15, LX - .24), (7.55, LX), (9.25, LX), (9.95, LX - 1.06 + D["up"]), (10.02, LX - 1.06 + D["up"]), (10.34, LX - 1.06 + D["bump"]), (11.5, LX - 1.06 + D["bump"]))
LX = 1.95
def yS(t): return K(t, (2.2, Y0), (2.9, CY - .54), (3.35, CY - .54), (3.7, Y0 + .1), (4.6, Y0), (6.5, Y0), (7.15, Y0 - .30), (9.25, Y0 - .30), (9.95, Y0 - .20))
def yB(t): return K(t, (7.6, Y0), (8.6, Y0 - .24), (11, Y0 - .24))
CH = 66                                                                         # not 90: both bodies are turned a little to the camera so the faces show
def yawB(t): return K(t, (4.15, CH), (4.38, 122), (4.62, 122), (4.9, CH))
def yawS(t): return K(t, (2.3, -CH), (2.85, -180), (3.22, -180), (3.5, -CH))
OR = {"R": (-.17, -.12), "L": (.17, .15)}; SQ = {"R": (-.17, -.02), "L": (.17, .03)}
OW, SW = {"R": (-.10, -.12), "L": (.10, .13)}, {"R": (-.09, -.02), "L": (.09, .03)}
def pW(T):
    """Wren: spins in past Boom, then stands on the same marks he would"""
    if T >= TW + INS: return V((xB(T - INS), yB(T - INS), G))
    u = M.sm((T - TW) / 1.02); return V((-2.15, 2.05, G)).lerp(V((xB(TW), Y0, G)), u) + V((.10 * math.sin(math.pi * u), -.12 * math.sin(math.pi * u), 0))
def yW(T): return yawB(T - INS) if T >= TW + INS else K(T, (TW, CH - 385), (TW + .14, CH - 385), (TW + .98, CH + 8), (TW + 1.2, CH))
def stW(T): return {k: tuple(a + (b - a) * M.sm((T - INS - 7.6) / .8) for a, b in zip(OW[k], SW[k])) for k in "RL"}
def stB(t): return {k: tuple(a + (b - a) * M.sm((t - 7.6) / .8) for a, b in zip(OR[k], SQ[k])) for k in "RL"}
stepBoom = I.Steps(lambda t: (xB(t), yB(t), G), yawB, 0, TW, stB); stepWren = I.Steps(pW, yW, TW, END, stW, thr=.09, dur=.13, lift=.05); stepB = stepBoom
def build(): global stepS, stepS2; stepS = I.Steps(lambda t: (xS(t), yS(t), G), yawS, 0, 6.5, OR); stepS2 = I.Steps(lambda t: (xS(t), yS(t), G), yawS, 9.30, END - INS, SQ, thr=.08, dur=.22)
build(); GR, GL = V((-.20, -.41, 1.20)), V((.19, -.45, 1.17))
MISS = {}
def q_(p):
    """a point written for Boom's body, moved to the same place on whoever is fighting (Wren: narrow shoulders, lower, same reach)"""
    x, y, z = p
    if B is not WR: return V(p)
    a = abs(x); return V((math.copysign(min(a, .39) * .40 + max(0, a - .39) * .8, x), y * (.94 if y < 0 else .8), z * .855))
def wp(x, y, yaw, l): a = W(yaw); return V((x + l[0] * math.cos(a) - l[1] * math.sin(a), y + l[0] * math.sin(a) + l[1] * math.cos(a), G + l[2]))
def body(c, t, x, y, yaw, drop=0, hy=0, hips=(0, 0, 0), chest=(0, 0, 0), curl=0, sq=1.):
    c.reset(); c.place((x, y, G), yaw); i = M.idle(t * 1.3, c.name); [knees.plant(c, s) for s in "RL"]; bob = .012 * math.sin(t * 9 + (0 if c is B else 2)) * (t < 6.4); c.move("hips", (i["sway"], hy, -drop - .035 + bob)); c.rot("hips", *hips); c.rot("chest", chest[0] + i["chest_nod"], chest[1], chest[2] + i["chest_turn"]); c.rot("hair", 3 * M.n1(t * 1.1, 7), 2 * M.n1(t, 9), 0); BD.curl(c, curl); BD.squash(c, sq); I.upd()
KEY = {}
def cr(t):
    """the crate's matrix: it always leads, the hands follow. Held = fixed to the CHEST, so it can never drift out of reach when he leans"""
    def on(c, y, z, tilt=0): return c.A.matrix_world @ c.pb["chest"].matrix @ c.rest["chest"].inverted() @ Matrix.Translation((0, y, z)) @ Matrix.Rotation(W(tilt), 4, "X")
    home = Matrix.Translation((CX, CY, G + .51)) @ Matrix.Rotation(W(-180), 4, "Z")
    if t < 3.02: return home, ""
    if t < 3.62: return I.blend(home, on(S, K(t, (3.02, -.45), (3.14, -.58), (3.30, -.50), (3.45, -.455), (3.62, -.47)), K(t, (3.02, .88), (3.20, .97), (3.62, 1.05))), (t - 3.02) / .26), "S"
    if t < 3.95: u = (t - 3.62) / .33; m = KEY["let"].to_quaternion().slerp(KEY["got"].to_quaternion(), u).to_matrix().to_4x4(); m.translation = I.toss(KEY["let"].translation, KEY["got"].translation, 3.62, 3.95, t); return m, ""
    if t < 4.50: return on(B, K(t, (3.95, -.46), (4.1, -.45), (4.3, -.44), (4.5, -.46)), K(t, (3.95, 1.04), (4.15, .95), (4.3, .93), (4.5, 1.0))), "B"
    f = V((math.sin(W(122)), -math.cos(W(122)), 0)); a = KEY["thrown"].translation; b = a + V((1.0 * f.x, 1.35 * f.y, 0)); b.z = G + .17; u = min(1, (t - 4.5) / .42); p = I.toss(a, b, 4.5, 4.92, t); q = KEY["thrown"].to_quaternion().slerp((Matrix.Rotation(W(180), 4, "Z")).to_quaternion(), M.sm(u))
    if t > 4.92: p = V((b.x + .10 * M.sm((t - 4.92) / .3), b.y + .16 * M.sm((t - 4.92) / .3), G + .17))
    m = q.to_matrix().to_4x4(); m.translation = p; return m, ""
def keys_():
    """where the crate is at the three moments it changes hands, read from the posed bodies"""
    KEY.update({k: Matrix() for k in ("let", "got", "thrown")})
    for k, t in (("let", 3.6199), ("got", 3.95), ("thrown", 4.4999)): KEY[k] = act(t).copy()
def act(t):
    """the two who are fighting, at action time t. B is Boom, then Wren"""
    sB, sS = 1., 1.; hx = V((1, 0, 0))
    # ---- both bodies
    duck = K(t, (1.22, 0), (1.42, 1), (1.80, 1), (1.97, .35), (2.05, .3), (2.3, 0)); guard = K(t, (0, 1), (.9, 1), (1.2, .3))
    turnB = K(t, (0, -4), (.22, -4), (.3, -10), (.6, 0), (.72, 4), (.8, 9), (1.1, 0), (1.45, -18), (1.85, -30), (2.08, 44), (2.35, 40), (2.7, 0), (4.15, 0), (5.35, 0), (5.55, -16), (6.1, -22), (6.32, -34), (6.48, 46), (6.95, 40), (7.4, 4), (8.6, 0), (8.95, 20), (9.4, 16), (9.95, 6), (10.1, 0), (10.45, 18), (10.85, 18), (11.2, 10))
    leanB = K(t, (0, 8), (.25, 8), (.33, 0), (.6, 8), (.72, 8), (.8, 0), (1.1, 8), (1.42, 30), (1.84, 28), (2.08, 10), (2.5, 12), (2.8, 6), (3.93, 8), (4.08, -6), (4.4, 6), (5.3, 6), (5.55, 8), (5.72, 2), (6.15, 14), (6.32, 2), (6.48, 16), (7.0, 14), (7.4, 4), (8.6, 4), (8.95, 22), (9.30, 20), (9.60, -5), (10.0, 2), (10.45, 7))
    dropB = K(t, (0, .06), (1.2, .05), (1.42, .20), (1.84, .20), (2.08, .07), (2.6, .05), (3.93, .05), (4.08, .11), (4.4, .05), (5.55, .06), (5.72, .12), (6.32, .10), (6.48, .05), (7.4, .02), (8.6, .0), (8.95, .08), (9.35, .09), (9.8, .03), (10.2, 0))
    x, y = xB(t), yB(t); tre = .006 * math.sin(t * 70) * (5.6 < t < 6.15)
    cB = K(t, (0, 12), (.25, 12), (.30, 8), (.5, 12), (.72, 12), (.77, 7), (1.05, 12), (1.42, 30), (1.66, 32), (1.92, 16), (2.08, -12), (2.3, -8), (2.6, 9), (3.93, 6), (4.05, 26), (4.22, 10), (4.40, -15), (4.52, 16), (4.8, 8), (5.55, 8), (5.70, 20), (6.1, 9), (6.33, -16), (6.48, 13), (6.95, 10), (7.4, 0), (8.6, 0), (8.95, 16), (9.30, 20), (9.62, 4), (10.0, 0), (10.24, -6), (10.45, 6), (10.9, 0))
    qB = K(t, (.25, 1), (.29, .95), (.45, 1), (.72, 1), (.76, .95), (.95, 1), (1.30, 1), (1.45, .92), (1.72, .93), (2.05, 1.07), (2.25, 1.03), (2.5, 1), (6.15, 1), (6.33, .94), (6.47, 1.06), (6.9, 1.02), (7.3, 1), (8.95, .97), (9.5, 1.04), (9.95, 1))
    hB_ = K(t, (1.95, 0), (2.08, 40), (2.32, 34), (2.6, 0), (6.34, 0), (6.47, 44), (7.0, 38), (7.38, 0))      # the back heel leaves the ground: the punch comes from the floor
    kd = .62 if B is WR else 1; body(B, t, x + tre, y, yawB(t), dropB * kd, .05 * duck, (6 * duck, 0, turnB * .3), (leanB, 6 * duck, turnB), cB, qB); fB = stepB.put(B, t + (INS if B is WR else 0)); BD.roll(B, "R", hB_)
    if t < 6.50 or t >= 9.95:
        tS = K(t, (0, -14), (.24, 24), (.5, 0), (.71, -50), (.95, 0), (1.18, -34), (1.4, -34), (1.62, 34), (1.8, 26), (2.05, 6), (2.7, 0), (5.2, -26), (5.53, 25), (6.15, 20), (6.4, 8), (6.49, 0), (9.95, 10), (10.1, 0), (10.45, 18), (11.2, 16)) if t < 6.5 else K(t, (9.95, 24), (10.14, 14), (10.42, 42), (10.85, 42), (11.2, 10))
        lS = K(t, (0, 4), (.24, 14), (.5, 6), (.71, 14), (1.1, 4), (1.6, 10), (2.09, -2), (2.13, 2), (2.22, 18), (2.5, 14), (2.8, 16), (3.02, 36), (3.09, 35), (3.32, 4), (3.44, -4), (3.56, 14), (4.0, 10), (4.5, 8), (4.7, 18), (5.3, 18), (5.53, 15), (5.72, 18), (6.15, 6), (6.4, 4), (6.49, -2)) if t < 6.5 else K(t, (9.95, 6), (10.45, 7))
        dS = K(t, (0, .04), (.24, .07), (.5, .04), (.71, .07), (1.2, .04), (2.1, .04), (2.24, .12), (2.6, .08), (2.85, .09), (3.02, .10), (3.12, .10), (3.32, .06), (3.47, .10), (3.62, .04), (4.5, .06), (5.5, .08), (6.49, .04)) if t < 6.5 else K(t, (9.95, .03), (10.2, 0))
        cS = K(t, (0, -12), (.15, -14), (.25, 13), (.48, 8), (.60, -13), (.72, 14), (1.0, 8), (1.36, -16), (1.60, 18), (1.85, 4), (2.095, -6), (2.115, 12), (2.20, 36), (2.40, 36), (2.75, 20), (3.02, 14), (3.20, 4), (3.36, -4), (3.50, -14), (3.60, 20), (3.8, 14), (4.2, 8), (4.7, 12), (5.25, -14), (5.40, -14), (5.54, 16), (5.72, 12), (6.12, 2), (6.38, -10), (6.499, -5)) if t < 6.5 else K(t, (9.95, 0), (10.24, -6), (10.45, 6), (10.9, 0))
        qS = K(t, (2.10, 1), (2.115, .93), (2.17, .88), (2.34, 1.03), (2.5, 1), (5.36, 1.03), (5.54, 1), (5.60, .95), (5.75, 1)) if t < 6.5 else 1
        hS_ = K(t, (.12, 0), (.25, 32), (.46, 0), (1.38, 0), (1.58, 34), (1.88, 0), (5.42, 0), (5.54, 36), (6.12, 24), (6.36, 0)) if t < 6.5 else 0
        body(S, t, xS(t) - tre, yS(t), yawS(t), dS, 0, (0, 0, tS * .3), (lS, 0, tS), cS, qS); fS = (stepS if t < 6.5 else stepS2).put(S, t); BD.roll(S, "R", hS_)
    else: fS = fall(t)
    MISS["feet"] = max(fB, fS if t < 6.5 or t > 9.9 else 0); gB = {s: I.local(B, q_(p)) for s, p in (("R", GR), ("L", GL))}; gS = {s: I.local(S, p) for s, p in (("R", GR), ("L", GL))}
    # ---- eyes
    hB, hS = I.local(B, (0, -.1, 1.62 if B is not WR else 1.36), "head"), I.local(S, (0, -.1, 1.62), "head"); C_, who = cr(t); CR.matrix_world = C_; eye = K(t, (2.35, 0), (2.8, 1), (3.2, 1), (3.4, 0))
    if t > 10.6: lens = K(t, (10.60, 0), (10.86, 1)); eye_ = V((1.25, .3, G + 1.05)); hS = hS.lerp(eye_, lens); hB = hB.lerp(eye_, lens)      # after the bump both turn and smile at us
    I.look_at(B, hS.lerp(C_.translation, K(t, (3.62, 0), (3.8, .8), (4.45, .9), (4.6, 0))) if t < 6.6 else hS, .6, add=(0, 0, 0)); I.look_at(S, hB.lerp(C_.translation, eye) if t < 6.5 or t > 8.1 else hB, .6 if t < 6.5 else K(t, (6.5, 0), (6.51, 0), (8.0, 0), (8.4, 1)), add=(K(t, (2.09, 0), (2.16, 16), (2.6, 0), (6.49, 0), (6.56, -20), (7.1, 14), (7.4, 0)), 0, 0)); I.upd()
    if t < 3: gB["L"] = gB["L"].lerp(I.local(B, (.17, -.30, 1.14)), K(t, (1.65, 0), (1.82, 1), (2.2, 1), (2.5, 0)))
    # ---- hands. MISS keeps every contact's error for the checks
    MISS.update({k: 0 for k in list(MISS) if k != "feet"})
    def free(c, s, g): I.reach(c, s, g[s], tries=3)
    if t < 1.15:                                                                    # two punches on Boom's closed guard
        cl = {"R": I.local(B, (-.105, -.43, 1.25 + .03 * guard)), "L": I.local(B, (.105, -.44, 1.25 + .03 * guard))}
        for s in "RL": I.reach(B, s, gB[s].lerp(cl[s], guard))
        for s, tg, h, k in (("R", "L", .25, "b1"), ("L", "R", .72, "b2")):
            u = K(t, (h - .25, -.8 if h < .5 else 0), (h - .17, -.9), (h - .01, 1), (h + .012, 1), (h + .24, 0)); m = I.press(S, s, gS[s], I.outside(B, tg, hx) + hx * .016, hx, u if t > h - .26 else 0); MISS[k] = m if u >= 1 else 0
    elif t < 1.98:                                                                  # wide hook over his head
        [free(B, s, gB) for s in "RL"]; I.reach(S, "L", gS["L"].lerp(I.local(S, (.66, -.14, 1.22)), M.sm((t - 1.80) / .18)), tries=3); P = K(t, (1.15, tuple(GR)), (1.36, (-.62, -.10, 1.50)), (1.48, (-.40, -.36, 1.60)), (1.56, (0, -.44, 1.60)), (1.64, (.26, -.36, 1.58)), (1.78, (.20, -.40, 1.44)), (1.88, (-.40, -.44, 1.53)), (1.98, (-.66, -.14, 1.22))); I.reach(S, "R", I.local(S, P), tries=4)
    elif t < 2.75:                                                                  # up out of the duck into the body
        free(B, "L", gB); low = I.local(B, (-.30, -.22, .98)); u = K(t, (1.98, -.5), (2.02, 0), (2.09, 1), (2.17, 1), (2.40, 0)); g0 = low.lerp(gB["R"], M.sm((t - 2.2) / .3)); m, _ = I.strike(B, "R", g0, S, I.local(S, (0, -.1, .98)), u); MISS["body"] = m if u >= 1 else 0
        ho = M.sm((t - 2.30) / .30); op = K(t, (1.80, 0), (1.98, 1), (2.22, 1), (2.60, 0)); [I.reach(S, s, gS[s].lerp(I.local(S, (e * .66, -.14, 1.22)), op).lerp(I.local(S, (e * .16, -.45, .98)), ho * (1 - op) * K(t, (2.52, 1), (2.75, 0)) if s == "L" else 0), tries=3) for s, e in (("R", -1), ("L", 1))]
    else:
        # Boom
        if 3.72 < t < 4.72:
            w = K(t, (3.72, 0), (3.95, 1), (4.49, 1), (4.72, 0)); Mb = cr(max(3.95, min(4.499, t)))[0]; e = {}
            if 3.95 <= t < 4.5: MISS["crateB"] = I.two_hands(B, C_, .352, y=.10)
            else:
                spread = .06 if t < 3.95 else .10; x_ = Mb.to_3x3().col[0].normalized()
                for s, q in (("R", -1), ("L", 1)): I.reach(B, s, gB[s].lerp(Mb @ V((q * (.176 + .11 + spread * (1 - (w if t < 3.95 else 0))), .10, 0)), w), face=x_ * q, fw=w, part="inside")
        elif 5.25 < t < 6.42: pass
        elif 6.42 <= t < 7.5:
            free(B, "L", gB); u = K(t, (6.2, 0), (6.34, -1), (6.42, -.6), (6.49, 1), (6.60, 1), (7.3, 0)); m, _ = I.strike(B, "R", gB["R"], S, I.local(S, (0, -.1, 1.06)), u) if t < 6.53 else (I.reach(B, "R", I.local(B, (-.18, -.33, 1.14)).lerp(I.local(B, (-.09, -.35, 1.04)), M.sm((t - 6.53) / .16)).lerp(gB["R"], M.sm((t - 6.8) / .5)), face=-hx, fw=1 - M.sm((t - 6.53) / .3), part="knuckles"), 0)
        elif t >= 7.5:
            dn = {"R": V((-.53, -.07, .72)), "L": V((.54, -.03, .70))}; w = M.sm((t - 7.5) / .5); sw = 16 * math.sin((xB(t) + .5) / .5 * math.pi) * K(t, (7.6, 0), (7.9, 1), (8.4, 1), (8.65, 0)); [I.reach(B, s, gB[s].lerp(I.local(B, q_(dn[s] + V((0, -e * sw * .008, abs(sw) * .001)))), w), tries=4) for s, e in (("R", 1), ("L", -1))]
        else: [free(B, s, gB) for s in "RL"]
        # Shadow
        if 2.75 <= t < 4.4:
            if 3.02 <= t < 3.62: MISS["crateS"] = I.two_hands(S, C_, .352, y=.10, z=.07 * (1 - M.sm((t - 3.1) / .3)))
            else:
                if t < 3.02: Mc = CR.matrix_world; w = K(t, (2.75, 0), (3.02, 1)); [I.reach(S, s, gS[s].lerp(Mc @ V((q * (.285 + .36 * (1 - w) + .16 * math.sin(math.pi * w)), .10, .10 * math.sin(math.pi * w))), w), face=Mc.to_3x3().col[0] * q, fw=w, part="inside") for s, q in (("R", -1), ("L", 1))]
                else: w = K(t, (3.62, 1), (3.80, .9), (4.2, 0)); [I.reach(S, s, gS[s].lerp((KEY["let"] @ V((q * .285, .10, 0))).lerp(I.local(S, (q * .40, -.55, 1.20)), M.sm((t - 3.62) / .16)), w), face=KEY["let"].to_3x3().col[0] * q, fw=1 - M.sm((t - 3.62) / .2), part="inside", tries=4) for s, q in (("R", -1), ("L", 1))]
        elif t < 5.25: r_ = K(t, (4.4, 0), (4.75, 1)); a = math.sin((xS(t)) * 6.0); wd = K(t, (5.0, 0), (5.25, 1)); [I.reach(S, s, gS[s].lerp(I.local(S, (-.62, -.02, .98)), wd if s == "R" else 0).lerp(I.local(S, (e * .58, -.18 - q * .22 * a, .98 + .10 * q * a)), r_ * K(t, (5.0, 1), (5.25, 0))), tries=4) for s, e, q in (("R", -1, 1), ("L", 1, -1))]
        if 5.25 <= t < 6.42:                                                        # the fist is caught
            I.reach(S, "L", gS["L"].lerp(I.local(S, (.70, -.18, 1.21)), M.sm((t - 6.05) / .36)), tries=3); u = K(t, (5.25, 0), (5.30, -.6), (5.37, 0), (5.54, 1), (6.30, 1)); pt = V((K(t, (5.55, -.72 + .38), (5.72, -.80 + .365), (6.15, -.62 + .305), (6.40, -.50 + .26)), K(t, (5.55, Y0 + .03), (6.12, Y0 + .03), (6.36, Y0 + .22)), G + K(t, (5.55, 1.07), (6.12, 1.04), (6.36, .92)))) + V((tre, 0, 0)); rel = M.sm((t - 6.30) / .12)
            wB = K(t, (5.30, 0), (5.52, 1), (6.30, 1), (6.42, 0)); ready = I.local(B, q_((.06, -.42, 1.30))); mb = I.reach(B, "L", gB["L"].lerp(pt - hx * (.08 + .10 * (t > 6.3) * (1 - wB)), wB), face=-hx, fw=wB, part="knuckles") if wB < 1 else I.reach(B, "L", pt, -hx, part="knuckles"); free(B, "R", {"R": gB["R"].lerp(I.local(B, q_((-.32, -.12, 1.08))), K(t, (5.27, 0), (5.45, .8), (6.1, .8), (6.34, 1)))})
            if t < 6.30: ms = I.press(S, "R", gS["R"].lerp(I.local(S, (-.62, -.02, .98)), K(t, (5.0, 0), (5.25, 1))), I.outside(B, "L", hx), hx, u, (0, .26, .04))
            else: ms = I.reach(S, "R", (pt + hx * .15).lerp(I.local(S, (-.70, -.20, 1.22)), rel), face=hx, fw=1 - rel, part="knuckles")
            if 5.54 < t < 6.30: ms = I.reach(S, "R", pt, hx, part="knuckles"); mb = I.follow(B, "L", S, "R", -hx, part="knuckles"); ms = 0      # his fist leads, her palm stays on it wherever it really is
            MISS["catch"] = max(mb, ms) if 5.54 < t < 6.30 else 0; MISS["c2"] = (round(mb, 3), round(ms, 3))
        elif 6.42 <= t < 6.50: [I.reach(S, s, I.local(S, (e * .70, -.18, 1.21)), tries=4) for s, e in (("R", -1), ("L", 1))]
    if t >= 6.50 and t < 9.95: arms_fall(t)
    if t >= 8.60:                                                                   # the hand up
        P0 = V((LX - .54, Y0 - .27, G + .74)); q = K(t, (9.30, tuple(P0)), (9.95, (LX - 1.06 + D["up"] / 2, Y0 - .22, G + 1.02)))
        if t < 10.08:
            w = K(t, (8.60, 0), (8.92, 1), (9.98, 1), (10.08, .5)); ax = ((S.A.matrix_world @ S.pb["arm.R"].head) - (B.A.matrix_world @ B.pb["arm.R"].head)).normalized(); base = I.local(B, q_((-.53, -.07, .72))); mb = I.reach(B, "R", base.lerp(V(q) - ax * .07, w), face=-ax, fw=w * K(t, (9.95, 1), (10.08, 0)), part="knuckles"); wS = K(t, (8.85, 0), (9.12, 1), (9.98, 1), (10.08, .5)); rest = SH["R"] if t < 9.95 else I.local(S, (-.53, -.07, .72)); ms = I.reach(S, "R", V(rest).lerp(I.palm(B, "R") + ax * (I.skin(B, "R", ax) + I.skin(S, "R", -ax) + .012 + .10 * (t > 9.9) * (1 - wS)), wS), face=ax, fw=wS * K(t, (9.95, 1), (10.08, 0)), part="knuckles") if wS < 1 else I.follow(S, "R", B, "R", ax, part="knuckles"); MISS["help"] = max(mb if w >= 1 else 0, ms if wS >= 1 else 0)
        else:
            lo = lambda c, p: q_(p) if c is B else p; u = K(t, (10.08, 0), (10.20, -.5), (10.28, -.25), (10.42, 1), (10.85, 1), (11.15, 0)); mid = ((S.A.matrix_world @ S.pb["arm.R"].head) + (B.A.matrix_world @ B.pb["arm.R"].head)) / 2 + V((0, -.03, -.05)); ax = ((S.A.matrix_world @ S.pb["arm.R"].head) - (B.A.matrix_world @ B.pb["arm.R"].head)).normalized(); a = B.A.matrix_world.translation; r = []
            for c, n in ((B, -ax), (S, ax)): r.append(I.press(c, "R", I.local(c, lo(c, V((-.24, -.26, 1.05) if c is B else (-.36, -.20, 1.0)).lerp(V((-.53, -.09, .72)), M.sm((t - 10.85) / .3)))), mid - n * .001, n, u))
            MISS["bump"] = max(r) if u >= 1 else 0
    if t >= 9.95: I.reach(S, "L", I.local(S, (.54, -.03, .70)), tries=4)
    faces(t); I.upd(); return C_
def frame(T):
    """the whole film at film time T"""
    global B, stepB
    if T <= TW or 6.5 <= T - INS < 9.96: BD.light(CAST, all_of=(S,) if T > TW else ())
    else: BD.light(CAST)
    dx = .38 if 2.78 <= T < 4.22 else 0; ST[1].location.x = CX + .42 + dx; ST[2].location.x = CX + .40 + dx           # room for his hand beside the crate he lifts
    if T < TW: B, stepB = BOOM, stepBoom; WR.place((9, 0, -20), 0); return act(T)
    if T < TW + INS:
        B, stepB = BOOM, stepBoom; u = T - TW; c = act(4.70 + .32 * u); CR.matrix_world = cr(TW)[0]; aside(T); enter(T, u); I.upd(); return c                                       # the crate has landed: only Shadow is held back while she spins
    B, stepB = WR, stepWren; c = act(T - INS); aside(T); I.upd(); return c
def aside(T):
    """Boom behind her: braced, amazed, then cheering. Never frozen"""
    c = BOOM; t = T - TW; up = K(T, (7.95, 0), (8.2, 1), (9.6, 1), (10.0, 0)); hop = abs(math.sin(T * 8.5)) * up; body(c, T, -1.78, Y0 + .62, CH - 8, .05 - .05 * up + .03 * (1 - hop) * up, 0, (0, 0, 0), (K(T, (TW, -6), (TW + .5, 4), (7.9, 4), (8.2, -4), (10, 3)), 0, 0), K(T, (TW, -10), (TW + .4, 10), (7.8, 14), (7.98, 20), (8.2, -12), (9.6, -8), (10, 2)), 1 + .05 * up * (hop - .5)); look_ = K(T, (7.8, 0), (8.1, 1)); I.look_at(c, (WR.A.matrix_world @ WR.pb["head"].head).lerp(S.A.matrix_world @ S.pb["head"].head, look_), .9 * K(T, (TW + .45, 0), (TW + 1.0, 1)))
    for s, e in (("R", -1), ("L", 1)): I.reach(c, s, I.local(c, V((e * .20, -.42, 1.18)).lerp(V((e * .62, -.16, 1.66 + .07 * hop)), up).lerp(V((e * .54, -.05, .70)), K(T, (9.6, 0), (10.0, 1)))), tries=4)
    film.face(c, "shock" if T < 6.9 else "happy" if T < 7.9 else "laugh" if T < 9.6 else "happy", None, (0, 0), T)
def enter(T, u):
    """Wren spins in: arms fly out with the turn, then snap to an open left hand"""
    c = WR; p = pW(T); sp = K(T, (TW, .3), (TW + .35, 1), (TW + .80, 1), (TW + 1.08, 0)); body(c, T, p.x, p.y, yW(T), K(T, (TW, .02), (TW + .2, .06), (TW + .55, .0), (TW + 1.0, .09), (TW + 1.25, .05)), 0, (0, 0, 0), (K(T, (TW, 12), (TW + .5, 4), (TW + 1.0, 12), (TW + 1.3, 6)), 5 * sp, K(T, (TW, 26), (TW + .22, 30), (TW + .6, -14), (TW + .95, -30), (TW + 1.12, 12), (TW + 1.3, 0))), K(T, (TW, 24), (TW + .45, -9), (TW + .85, -8), (TW + 1.02, 24), (TW + 1.25, 9)), K(T, (TW, .95), (TW + .45, 1.06), (TW + .85, 1.04), (TW + 1.02, .92), (TW + 1.2, 1))); MISS["feet"] = stepWren.put(c, T); hS = I.local(S, (0, -.1, 1.62), "head")
    if u > .62: I.look_at(c, hS, .85 * M.sm((u - .62) / .25))
    for s, e in (("R", -1), ("L", 1)): g = I.local(c, q_(GR if s == "R" else GL)); w = I.local(c, (e * .50, -.10 - e * .10, .93 + .03 * e)); I.reach(c, s, g.lerp(w, sp), tries=4)
    film.face(c, "angry" if u > .5 else "neutral", None, (0, 0), None)
SH = {}
def fall(t):
    """knocked off his feet, down on his back, sitting up, pulled up"""
    x, y = xS(t), yS(t); p = K(t, (6.50, 0), (6.60, 2), (6.72, -14), (6.90, -52), (7.10, -84), (7.9, -86), (8.40, -18), (9.30, -14), (9.62, 16), (9.95, 0)); h = K(t, (6.50, 0), (6.78, .30), (7.0, .10), (7.15, -.38), (9.3, -.40), (9.95, -.035)); S.reset(); S.place((x, y, G), -90); i = M.idle(t, "Shadow"); S.move("hips", (0, 0, h)); S.rot("hips", p, 0, 0); S.rot("chest", K(t, (6.5, -2), (6.52, 2), (6.62, 14), (7.05, 4), (7.2, -2), (7.9, 0), (8.4, 12), (9.3, 10), (9.62, 12), (9.95, 6)) + i["chest_nod"], 0, K(t, (6.5, 0), (8.9, 0), (9.12, 20), (9.40, 26), (9.95, 24))); BD.curl(S, K(t, (6.499, -5), (6.514, 14), (6.56, 26), (6.67, 56), (6.80, 50), (6.98, 16), (7.13, -14), (7.24, 9), (7.45, 0), (7.95, 0), (8.35, 24), (9.0, 18), (9.35, 22), (9.70, 8), (9.95, 0))); BD.squash(S, K(t, (6.499, 1), (6.514, .86), (6.64, .95), (6.85, 1.05), (7.08, 1.04), (7.16, .88), (7.30, 1.03), (7.5, 1)))
    if t < 8.45:
        a = K(t, (6.50, 2), (6.56, 10), (6.70, 58), (6.86, 74), (7.05, 58), (7.18, 22), (7.32, 36), (7.6, 14), (7.95, 14), (8.4, 78)); b = K(t, (6.50, 6), (6.60, 34), (6.74, 26), (7.05, 34), (7.18, 18), (7.32, 30), (7.6, 12), (7.95, 12), (8.4, 92)); knees.free(S, "R", a, b); knees.free(S, "L", a * .8, b * 1.1 + 4); hold = K(t, (6.50, 1), (6.515, .9), (6.66, 0))
        if hold > 0: stepS.put(S, 6.499); [knees.plant(S, s, hold) for s in "RL"]
    m = 0
    if t >= 7.95:                                                                   # feet down in front of him, knees up
        w = K(t, (7.95, 0), (8.45, 1)); st = K(t, (9.35, 0), (9.85, 1))
        for s, e in (("R", 1), ("L", -1)): knees.plant(S, s, w); q = V((LX - .37, Y0 - .30 + e * .17, G + S.rest["ik_foot.R"].translation.z)); f = stepS2.at(s, 9.95)[0]; f = V((f.x, f.y, q.z)); S.to("ik_foot." + s, q.lerp(f, st) + V((0, 0, .05 * math.sin(math.pi * st))))
    knees.rest_on_floor(S, G, 8 if t > 9.3 else 3, only_up=t < 7.1 or t > 9.3); return m
def arms_fall(t):
    out = {"R": K(t, (6.5, (-.70, -.18, 1.21)), (6.64, (-.36, -.54, 1.14)), (6.82, (-.42, -.56, 1.30)), (7.0, (-.62, -.34, 1.50)), (7.14, (-.72, -.08, 1.36)), (7.9, (-.72, .06, 1.10)), (8.35, (-.50, .04, .80))), "L": K(t, (6.5, (.70, -.18, 1.21)), (6.64, (.34, -.55, 1.10)), (6.84, (.42, -.56, 1.26)), (7.03, (.62, -.32, 1.46)), (7.16, (.72, -.08, 1.32)), (7.9, (.72, .06, 1.05)), (8.35, (.55, .16, .80)), (9.3, (.55, .16, .80)), (9.95, (.54, -.03, .70)))}
    for s in "RL":
        p = I.local(S, out[s]); p.z = max(p.z, G + .085); SH[s] = p.copy()
        if s == "L" or t < 8.85: I.reach(S, s, p, tries=4)
def faces(t):
    b = "angry" if t < 2.05 else "yell" if t < 2.6 else "angry" if t < 3.9 else "shock" if t < 4.1 else "angry" if t < 5.55 else "smug" if t < 6.2 else "yell" if t < 6.95 else "neutral" if t < 8.9 else "happy"; s = "yell" if t < 2.1 else "shock" if t < 2.6 else "angry" if t < 3.45 else "yell" if t < 5.55 else "shock" if t < 6.5 else "dazed" if t < 8.3 else "worried" if t < 8.95 else "shock" if t < 9.3 else "happy"
    film.face(B, b, None, (0, 0), t if t > 7.5 else None); film.face(S, s, None, (0, 0), t if t > 9.5 else None)
keys_()
exec(open(os.path.join(HERE, "stage.py"), encoding="utf8").read())
