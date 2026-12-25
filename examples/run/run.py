"""Running with a two-handed blaster and long hair worn down: test shot for the roblox-animation skill.
blender -t N -b --factory-startup -P run.py -- sim=1 | check=2 | still=0,40 out=<absolute> | render=0:192 out=<absolute>    wrong=1 = the blaster stuck to his hand, the mistake
sim=1 is for the coat hems, once and first; without it they just do not swing"""
import sys, os, math, random, json; HERE = os.path.dirname(os.path.abspath(__file__)); opt = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:]); sys.argv = sys.argv[:sys.argv.index("--") + 1]
sys.path[:0] = [r"C:\Users\ASUS\.claude\skills\roblox-animation\scripts", r"C:\Users\ASUS\RobloxShorts\story_string\anim"]
import bpy, film, lib, importlib.util, numpy as np
SK = r"C:\Users\ASUS\.claude\skills\roblox-animation\scripts"
def skill(n): sp = importlib.util.spec_from_file_location("sk_" + n, os.path.join(SK, n + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
look, knees, M, I, TC, HA, BD, PC = (skill(n) for n in ("look", "knees", "motion", "interact", "touch_check", "hair", "body", "pop_check"))
from mathutils import Vector as V, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view as w2c
K, FPS, G, END = M.keys, 24, .05, 8.; N = int(END * FPS); OUT = opt.get("out", HERE); WRONG = "wrong" in opt
film.openset("street", ["Boom"]); sc = film.sc; B = film.C["Boom"]; W = film.loadone("WrenDown"); film.C["WrenDown"] = W; film.wire(W); CAST = (B, W)
for c in CAST: knees.add(c)
for c in CAST: c.reset(); c.place((0, 0, 0), 0)
knees.ankles(W); [BD.add(c) for c in CAST]; HAIR = HA.Down(W, ["WrenDown_hair"]); HA.solids(B); print("RN hair strands", len(HAIR.L), [len(l["p"]) for l in HAIR.L], flush=True)
for o in sc.objects:
    if o.type in ("MESH", "CURVE", "FONT") and not o.name.startswith("solid_") and not any(o in c.objs for c in CAST): o.hide_viewport = True
    if o.type == "CURVE" and o.name.startswith("string"): o.hide_render = True
# ---------------------------------------------------------------- the blaster: grip at the origin, muzzle along -Y, top +Z
def pbr(n, col, r=.45, metal=0., em=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = metal
    if em: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = em
    return m
MW, MD, MO, MG = pbr("blWhite", (.62, .64, .68), .35), pbr("blDark", (.035, .038, .05), .4, .5), pbr("blOrange", (.9, .20, .02), .4), pbr("blGlow", (.12, .75, 1.), .3, 0, 7.)
def blaster():
    vs, fs, ix = [], [], []
    def box(c_, d, m, tilt=0.):
        j = len(vs); R = Matrix.Rotation(math.radians(tilt), 3, "X"); vs.extend(V(c_) + R @ V((x * d[0] / 2, y * d[1] / 2, z * d[2] / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)); fs.extend([j + a for a in q] for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))); ix.extend([m] * 6)
    box((0, .0, .045), (.032, .042, .14), 1, 10); box((0, -.09, .155), (.075, .30, .105), 0); box((0, .085, .14), (.05, .07, .06), 1); box((0, .125, .135), (.06, .035, .12), 2); box((0, -.30, .15), (.055, .16, .07), 1); box((0, -.44, .155), (.042, .16, .045), 0); box((0, -.535, .155), (.075, .05, .075), 2); box((0, -.09, .225), (.028, .15, .035), 1); box((0, -.15, .25), (.02, .03, .03), 2)
    for e in (-1, 1): box((e * .039, -.09, .165), (.006, .19, .028), 3); box((e * .029, -.31, .158), (.006, .10, .018), 3)
    me = bpy.data.meshes.new("Blaster"); me.from_pydata(vs, [], fs); [me.materials.append(m) for m in (MW, MD, MO, MG)]; me.polygons.foreach_set("material_index", ix); o = bpy.data.objects.new("Blaster", me); sc.collection.objects.link(o); b = o.modifiers.new("b", "BEVEL"); b.width = .008; b.segments = 2; return o
GUN = blaster(); MUZ = V((0, -.57, .155)); GRIP, FORE = (0, .005, -.02), (0, -.25, .05)
# ---------------------------------------------------------------- the run: distance leads, so the feet cannot slide
AO = float(opt.get("ao", 1)); V_, T0, T1 = 2.75, 4.15, 4.85                                        # speed, starts braking, stands
def dist(t): return V_ * t if t < T0 else V_ * T0 + V_ * (T1 - T0) * .5 * (1 - (1 - min(1, (t - T0) / (T1 - T0))) ** 2)
def fade(t): return 1 - M.sm((t - T0 - .12) / (T1 - T0 - .12))
Y1, XB, XW = 3.0, .40, -.52; DB, DW = dist(99), dist(99); LAG = .10      # she runs a little behind
def yB(t): return Y1 + DB - dist(t)
def yW(t): return Y1 + .12 + DW - dist(t - LAG) if t > LAG else Y1 + .12 + DW - V_ * (t - LAG)
def yawB(t): return K(t, (T1 - .28, 0), (T1 + .10, 78))
def yawW(t): return K(t, (T1 - .02, 0), (T1 + .34, 70), (6.9, 70), (7.25, 30))
OR = {"R": (-.14, -.15), "L": (.13, .17)}; OW = {"R": (-.09, -.09), "L": (.09, .10)}
stB = I.Steps(lambda t: (XB, yB(t), G), yawB, T1 - .26, END, OR, thr=.07, dur=.15); stW = I.Steps(lambda t: (XW, yW(t), G), yawW, T1 - .02, END, OW, thr=.06, dur=.15)
SHOTS_AT = (5.75, 6.15, 6.55); TGT = V((9., Y1 + 1.6, 1.25)); AHEAD = lambda t: V((XB + .10, yB(t) - 8, 1.15))
MISS = {}
def frame(t):
    BD.light(CAST)
    for c in CAST: c.reset()
    # Boom
    mv = t < T1 - .26; brk = K(t, (T0, 0), (T0 + .25, 1), (T1 + .1, 1), (T1 + .5, 0)); kick = max([0] + [math.exp(-(t - s) * 11) for s in SHOTS_AT if t >= s]); aimed = K(t, (T1 - .1, 0), (T1 + .32, 1)); low = K(t, (6.95, 0), (7.35, 1)); rg = K(t, (1.95, 0), (2.25, 1), (3.95, 1), (4.2, 0)); br = math.sin(t * 2.6) * .8
    if mv: MISS["feetB"] = M.go(B, (XB, yB(t), G), yawB(t), dist(t), stride=.74, run=1., fade=fade(t), arms="", body=BD, drop=.035 + .05 * brk, chest=(-9 * brk, 0, -12 - 30 * rg)); [knees.plant(B, s) for s in "RL"]
    else:
        B.place((XB, yB(t), G), yawB(t)); [knees.plant(B, s) for s in "RL"]; dp = .07 + .035 * brk; B.move("hips", (0, .02 * brk + .025 * kick, -dp)); B.rot("hips", 4 - 9 * brk, 0, -6); B.rot("chest", 7 + 3 * brk - 6 * kick + br * .5, 0, -12 - 30 * aimed + 30 * low); MISS["feetB"] = stB.put(B, t)
    # Wren
    tw = t - LAG; mw = t < T1 - .02
    if mw: MISS["feetW"] = M.go(W, (XW, yW(t), G), yawW(t), max(0, dist(tw)) if tw > 0 else V_ * tw, stride=.58, run=1., fade=fade(tw), body=BD, swing=.6, drop=.03, chest=(-8 * K(tw, (T0, 0), (T0 + .25, 1), (T1 + .3, 0)), 0, 0)); [knees.plant(W, s) for s in "RL"]
    else:
        pant = math.sin(t * 9) * K(t, (T1, 0), (T1 + .3, 1), (END, .5)); W.place((XW, yW(t), G), yawW(t)); [knees.plant(W, s) for s in "RL"]; W.move("hips", (0, 0, -.035 - .005 * pant)); W.rot("chest", 9 + 2.5 * pant - 5 * K(t, (5.3, 0), (5.8, 1)), 0, 0); MISS["feetW"] = stW.put(W, t); [BD.shoulder(W, s, 5 + 4 * pant, 0) for s in "RL"]; [(W.rot("arm." + s, (4 + 1.5 * pant) * K(t, (T1, .2), (T1 + .4, 1)), (-1 if s == "R" else 1) * AO, 0), W.rot("fore." + s, -7, 0, 0)) for s in "RL"]
    I.upd()
    # heads
    I.look_at(B, AHEAD(t) if mv else TGT, 1. if mv else .95, add=(4 * aimed, 5 * aimed, 0)); sh = 1 if K(t, (0, 0), (1.5, 0), (1.75, 1), (2.7, 1), (3.0, 0)) > .5 else 0; back = K(t, (.75, 0), (1.0, 1), (1.5, 1), (1.8, 0)); W.rot("head", *(0, 0, 0)) if False else None
    I.look_at(W, (V((XW, yW(t) - 6, 1.2))).lerp(B.A.matrix_world.translation + V((0, 0, 1.45)), back) if t < T1 else TGT if t < 6.9 else B.A.matrix_world.translation + V((0, 0, 1.4)), .9)
    # the blaster leads, the hands follow
    if WRONG:                                                        # what goes wrong: the arm swings, the barrel swings with it
        w = M.walk(dist(t), .74, 30., 1.); [(B.rot("arm." + s, -w["arm" + s], 0, 0), B.rot("fore." + s, -(w["elbow" + s] + 42), 0, 0), B.ik(s, 0.)) for s in "RL"]; I.upd(); H = B.A.matrix_world @ B.pb["fore.R"].matrix @ B.rest["fore.R"].inverted(); GUN.matrix_world = H @ (Matrix.Translation(B.rest["hand.R"].translation + V((0, -.03, -.05))) @ Matrix.Rotation(math.radians(-90 + 90), 4, "X"))
    else:
        how = ("ready", "aim", rg) if t < T1 - .15 else ("ready", "aim", aimed) if t < 6.95 else ("aim", "ready", low); tg = AHEAD(t) if t < T1 - .15 else TGT; MISS["hold"] = I.hold(B, GUN, how, tg, fore=FORE, grip=GRIP, kick=kick, sway=1.)
        MISS["aim"] = I.points_at(GUN, tg) if (2.25 < t < 3.95 or T1 + .35 < t < 6.9) and kick < .05 else 0
    film.face(B, "angry", "yell" if any(0 <= t - s < .22 for s in SHOTS_AT) else None, (0, 0), None if t > 5.3 else t); film.face(W, "worried" if t < 7.2 else "happy", None, (0, 0), t); I.upd()
LF = os.path.join(HERE, "sim.npz"); JF = os.path.join(HERE, "loose.json"); SIM = dict(np.load(LF)) if os.path.exists(LF) else {}; LOOSE = json.load(open(JF)) if os.path.exists(JF) else {}
def cut(q, n=None): k = 0; st = []; [st.append(q[a:a + len(l["p"])]) for a, l in zip(np.cumsum([0] + [len(l["p"]) for l in HAIR.L]), HAIR.L)]; return st
def trail(x):
    a = max(0, min(N - 1, int(math.floor(x)))); b = min(N - 1, a + 1); u = x - a
    if HAIR.physics and str(a) in SIM: HAIR.load(cut(SIM[str(a)] + (SIM[str(b)] - SIM[str(a)]) * u))
    HAIR.apply()                                                          # stiff hair needs no simulation
    if str(a) in LOOSE:
        for c in CAST: p, q = LOOSE[str(a)][c.name], LOOSE[str(b)][c.name]; BD.Loose.apply(c, {k: [i + (j - i) * u for i, j in zip(p[k], q[k])] for k in p}, hair=None if c is W else 1.)
    I.upd()
def simulate():
    sp = {c.name: BD.Loose() for c in CAST}; L, out = {}, {}; [frame(k / 24) for k in (0, 1, 0)]
    for f in range(-20, N):
        frame(f / FPS); L[f] = {c.name: {k: [round(float(q), 3) for q in v] for k, v in sp[c.name].step(BD.Loose.sample(c)).items()} for c in CAST}; HAIR.settle() if f == -20 else HAIR.step(1 / FPS, wind=(.4 * M.n1(f / FPS * 1.3, 4), .3 * M.n1(f / FPS, 6), 0)); out[str(f)] = np.concatenate(HAIR.state())
    json.dump({str(f): v for f, v in L.items() if f >= 0}, open(JF, "w")); np.savez(LF, **{k: v for k, v in out.items() if int(k) >= 0}); print("RN simulated", N, "fastest tip %.2f" % max(np.linalg.norm(out[str(f)] - out[str(f - 1)], axis=1).max() for f in range(1, N)), "MISS", MISS, flush=True)
# ---------------------------------------------------------------- light, bolts, camera
LIT = bpy.data.collections.new("Lit"); sc.collection.children.link(LIT); [LIT.objects.link(o) for c in CAST for o in c.objs]; LIT.objects.link(GUN); RIG = look.rig(sc, (0, 3, 1.), 1.7, "night_city", only=LIT, k=.34); RG = [o.location - V((0, 3, 1.)) for o in RIG]; look.grade(sc, exposure=.18); cam = film.cam; cam.data.dof.use_dof = True
bolt = pbr("bolt", (.25, .85, 1.), em=45); BO = []
for i in range(3): bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1, location=(0, 0, -50)); o = bpy.context.object; o.data.materials.append(bolt); o.visible_shadow = False; BO.append(o)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(0, 0, -50)); FLA = bpy.context.object; FLA.data.materials.append(pbr("mflash", (.6, .95, 1.), em=60)); FLA.visible_shadow = False; FL = bpy.data.objects.new("FxLight", bpy.data.lights.new("FxLight", "POINT")); sc.collection.objects.link(FL); FL.data.color = (.35, .8, 1); FL.data.shadow_soft_size = .12
def fx(t):
    m = GUN.matrix_world; p = m @ MUZ; FLA.location = (0, 0, -50); FL.data.energy = 0
    for o, s in zip(BO, SHOTS_AT):
        x = t - s; o.location = (0, 0, -50)
        if 0 <= x < .5: d = (TGT - V((XB, Y1, 1.2))).normalized(); q = V((XB + .75, Y1 + .1, 1.12)) if not hasattr(o, "x") else None; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("X", "Z"); o.scale = (.26, .028, .028); o.location = p + d * (.3 + 14 * x)
        if 0 <= x < .085: k = 1 - x / .085; FLA.location = p; FLA.scale = (.11 * k + .02,) * 3; FL.location = p + V((.05, -.25, .1)); FL.data.energy = 26 * k
CUTS = [(0, 1.95), (1.95, 3.0), (3.0, 4.1), (4.1, 6.85), (6.85, 99)]
def camera(t):
    if t < 1.95: y = yB(t); p, q, l, fs = V((-.45 + .30 * t / 1.95, y - 2.62, .68)), V((-.05, y + .1, 1.0)), 27, 8
    elif t < 3.0: y = yB(t); u = (t - 1.95) / 1.05; p, q, l, fs = V((2.45 - .2 * u, y - 1.55 + .4 * u, .95)), V((.10, y - .14, .98)), 27, 5.6
    elif t < 4.1: y = yW(t); u = (t - 3.0) / 1.1; p, q, l, fs = V((-2.25 + .25 * u, y + .95 - .75 * u, 1.22)), V((-.36, y - .06, 1.06)), 28, 5.6
    elif t < 6.85: u = M.sm((t - 4.1) / 2.6); p, q, l, fs = V((.16 + .15 * u, Y1 - 2.70 + .30 * u, .80)), V((.08, Y1 + .05, 1.0)), 28, 8
    else: u = M.sm((t - 6.85) / 1.1); p, q, l, fs = V((1.40 - .08 * u, Y1 - 2.72 + .14 * u, 1.05)), V((-.04, Y1 + .1, .96)), 31, 5.6
    sh = sum(math.exp(-(t - s) * 9) for s in SHOTS_AT if t >= s) + .6 * math.exp(-abs(t - T1) * 8); rd = random.Random(int(t * FPS)); D = (q - p).length; q = q + V((math.sin(t * 3.3), 0, math.sin(t * 4.2 + 1))) * D * .0025 + V([rd.uniform(-1, 1) for _ in range(3)]) * D * .005 * sh
    cam.location = p; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (q - p).to_track_quat("-Z", "Y"); cam.data.lens = l; cam.data.dof.aperture_fstop = fs; m = (B.A.matrix_world.translation + W.A.matrix_world.translation) / 2 + V((0, 0, 1)); cam.data.dof.focus_distance = max(.4, (m - p).dot((q - p).normalized()))
    for o, r in zip(RIG, RG): o.location = m + r
    film.FILL.data.energy = 5; film.FILL.location = p + cam.rotation_quaternion @ V((-.7, .6, 0)); film.FILL.rotation_mode = "QUATERNION"; film.FILL.rotation_quaternion = cam.rotation_quaternion
def show(x): t = x / FPS; frame(t); trail(x); camera(t); fx(t)
def dots(): return [(q.x * res, q.y * res * 9 / 16, q.z) for c in CAST for b in ("head", "hand.R", "hand.L", "foot.R", "foot.L") for q in [w2c(sc, cam, c.A.matrix_world @ c.pb[b].tail)]]
def blurred(f, path, shutter=.5, px=8., most=6):
    shot = lambda x: next(i for i, (a, b) in enumerate(CUTS) if a <= x / FPS < b); e = min(f + shutter, N - 1); e = e if shot(e) == shot(f) else f; n = 1
    if e > f: show(f); a = dots(); show(e); b = dots(); mv = max([math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(a, b) if p[2] > .2] + [0]); n = max(1, min(most, math.ceil(mv / px)))
    if n == 1: show(f); sc.render.filepath = path; bpy.ops.render.render(write_still=True); return 1
    acc = 0.; spp = sc.cycles.samples; sc.cycles.samples = max(5, round(spp * 1.6 / n)); sc.cycles.use_denoising = n < 4; tmp = path[:-4] + "_sub.png"; sc.render.image_settings.file_format = "PNG"
    for i in range(n): show(f + (e - f) * (i + .5) / n); sc.cycles.seed = i; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp, check_existing=False); im.colorspace_settings.name = "Non-Color"; q = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(q); size = im.size[:]; bpy.data.images.remove(im); acc = acc + q ** 2.2
    os.remove(tmp); sc.cycles.samples = spp; sc.cycles.use_denoising = True; q = (acc / n) ** (1 / 2.2); q[3::4] = 1; im = bpy.data.images.new("acc", *size); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(q.astype(np.float32)); im.filepath_raw = path; im.file_format = "JPEG"; im.save(quality=93); bpy.data.images.remove(im); sc.render.image_settings.file_format = "JPEG"; return n
if "street" not in opt: skill("white_box").make(sc, [o for c in CAST for o in c.objs] + [GUN, FLA, FL] + BO, floor=G)
res = int(opt.get("res", 960)); look.final_cycles(sc, res, res * 9 // 16 // 2 * 2, FPS, int(opt.get("spp", 12)), gpu=False); sc.cycles.max_bounces = 4; sc.cycles.adaptive_threshold = .05
if "time" in opt:
    import cProfile, pstats; pr = cProfile.Profile(); pr.enable(); [frame(k / 24) for k in range(8)]; pr.disable(); pstats.Stats(pr).sort_stats("cumtime").print_stats(22)
if "sim" in opt: simulate()
if "check" in opt:
    prs = [("Blaster", "Boom_"), ("Blaster", "WrenDown_"), ("WrenDown_hair", "WrenDown_coat"), ("WrenDown_hair", "WrenDown_slv"), ("WrenDown_hair", "WrenDown_bhand"), ("WrenDown_", "Boom_")]; st, r_ = opt["check"].split("@"); a, b = map(int, r_.split(":")); P = PC.Pops(); frame(max(0, a - 1) / FPS)
    for f in range(a, min(b, N)):
        frame(f / FPS); P.add(f, CAST); ms = {k: round(v, 3) for k, v in MISS.items() if v > (.012 if k != "aim" else 1.5)}
        if (f - a) % int(st) == 0: trail(f); BD.light(CAST, False); I.upd(); r = TC.check(prs, None, quiet=True, lim=.012); r = [q[1:5] for q in r if not (q[1] == "Blaster" and "bhand" in q[2])]
        else: r = []
        if ms or r: print("RN f%d" % f, ms, r[:4], flush=True)
    P.report(); print("RN checked", a, b, flush=True)
if "still" in opt:
    os.makedirs(OUT, exist_ok=True)
    for f in map(int, opt["still"].split(",")): fp = os.path.join(OUT, "s_%04d.jpg" % f); (blurred(f, fp) if "blur" in opt else (show(f), setattr(sc.render, "filepath", fp), bpy.ops.render.render(write_still=True))); print("RN still", f, MISS, flush=True)
if "render" in opt:
    a, b = map(int, opt["render"].split(":")); os.makedirs(OUT, exist_ok=True)
    for f in range(a, min(b, N)):
        fp = os.path.join(OUT, "f_%04d.jpg" % f)
        if not os.path.exists(fp): blurred(f, fp)
    print("RN RENDERED", a, b, flush=True)
