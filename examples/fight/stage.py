# ---------------------------------------------------------------- light on the two of them, flashes, dust, camera, run modes (part of fight.py)
LIT = bpy.data.collections.new("Lit"); sc.collection.children.link(LIT); [LIT.objects.link(o) for c in (BOOM, S, WR) for o in c.objs]; LIT.objects.link(CR)
RIG = look.rig(sc, (0, Y0, 1.0), 1.7, "night_city", only=LIT, k=.34); RG = [o.location.copy() for o in RIG]; look.grade(sc, exposure=.18)
flash = pbr("flash", (1, .82, .45), em=26); core = pbr("core", (1, .97, .9), em=60); ringm = pbr("ringm", (.55, .8, 1), em=14); FX = []
def star(n, m, k=9, seed=1):
    r = random.Random(seed); vs, fs = [], []
    for i in range(k):
        a = i / k * math.tau + r.uniform(-.2, .2); L = r.uniform(.65, 1.25); w = .11; d = V((math.cos(a), 0, math.sin(a))); q = V((-d.z, 0, d.x)); j = len(vs); vs += [q * w, -q * w, d * L, V((0, -w, 0))]; fs += [(j, j + 2, j + 3), (j + 1, j + 3, j + 2), (j, j + 1, j + 2)]
    return mesh(n, vs, fs, [m])
def ring(n):
    vs, fs, K_ = [], [], 40
    for i in range(K_):
        a = i / K_ * math.tau; c, s = math.cos(a), math.sin(a); vs += [(c, 0, s), (c * .965, 0, s * .965)]; j = 2 * i; q = (2 * i + 2) % (2 * K_); fs.append((j, q, q + 1, j + 1))
    return mesh(n, vs, fs, [ringm])
ST1, ST2, RN = star("FxStar", flash, 9, 1), star("FxCore", core, 7, 5), ring("FxRing"); FL = bpy.data.objects.new("FxLight", bpy.data.lights.new("FxLight", "POINT")); sc.collection.objects.link(FL); FL.data.color = (1, .78, .45); FL.data.shadow_soft_size = .15
for o in (ST1, ST2, RN): o.visible_shadow = False; o.visible_diffuse = False
import numpy as np
dustm = bpy.data.materials.new("dust"); dustm.use_nodes = True; nt = dustm.node_tree; nt.nodes.clear(); oi, tr, df, mx, lw, mu, ou = (nt.nodes.new("ShaderNode" + k) for k in ("ObjectInfo", "BsdfTransparent", "BsdfDiffuse", "MixShader", "LayerWeight", "Math", "OutputMaterial")); df.inputs[0].default_value = (.55, .5, .6, 1); lw.inputs[0].default_value = .35; mu.operation = "MULTIPLY"; iv = nt.nodes.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; nt.links.new(lw.outputs["Facing"], iv.inputs[1]); nt.links.new(iv.outputs[0], mu.inputs[0]); nt.links.new(oi.outputs["Alpha"], mu.inputs[1]); nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(df.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=(0, 0, -50)); pu = bpy.context.object; pu.data.materials.append(dustm); pu.data.shade_smooth(); PUFF = [pu] + [pu.copy() for _ in range(35)]; [sc.collection.objects.link(p) for p in PUFF[1:]]
for i, p in enumerate(PUFF): p.name = "Puff%d" % i; p.visible_shadow = False
LS = None; LOOSE = {}
BURST = [(2.12, "S", 8), (2.45, "S", 5), (4.0, "B", 8), (4.93, "C", 9), (6.25, "B", 8), (6.98, "B", 9), (7.92, "B", 7), (8.56, "S", 14), (8.8, "S", 9)]
def dust(r):
    n = 0
    for k, (t0, who, m) in enumerate(BURST):
        x = r - real_time(t0)
        if not 0 <= x < .9: continue
        rd = random.Random(k * 7 + 3); q0 = t0 if t0 < TW else max(TW, t0 - INS); base = V((xB(q0) if who == "B" else xS(q0) if who == "S" else CR.matrix_world.translation.x, yB(q0) if who == "B" else yS(q0) if who == "S" else CR.matrix_world.translation.y, G))
        for i in range(m):
            if n >= len(PUFF): return n
            a = rd.uniform(0, math.tau); v = rd.uniform(.35, .95); q = 1 - math.exp(-x * 3.2); p = PUFF[n]; n += 1; p.location = base + V((math.cos(a) * v * q, math.sin(a) * v * q * .8, .05 + .22 * q * rd.uniform(.4, 1.2))); z = (.05 + .17 * q) * rd.uniform(.7, 1.3); p.scale = (z, z, z * .8); p.color = (1, 1, 1, .20 * (1 - x / .9) ** 1.4)
    for p in PUFF[n:]: p.location = (0, 0, -50)
def spot(t0):
    """where a hit lands: kept from the moment of contact"""
    return {.25: lambda: I.outside(B, "L", (1, 0, 0)), .72: lambda: I.outside(B, "R", (1, 0, 0)), 2.10: lambda: I.palm(B, "R") + V((.08, 0, 0)), 6.95: lambda: I.outside(B, "L", (1, 0, 0)), 7.90: lambda: I.palm(B, "R") + V((.08, 0, 0))}[t0]()
SPOT = {}
def fx(r, cam):
    for o in (ST1, ST2, RN): o.location = (0, 0, -60)
    FL.data.energy = 0
    for h, d, sh, big in HITS:
        f = (r - real_time(h)) * FPS
        if not big or not 0 <= f < 12 or h not in SPOT: continue
        p = SPOT[h] + (cam.location - SPOT[h]).normalized() * .16; q = cam.rotation_quaternion @ Euler((W(-90), 0, 0)).to_quaternion(); s = big * .46
        for o, n, g in ((ST1, 6, 1.), (ST2, 4, .55), (RN, 7, 1.)):
            if f >= n: continue
            u = f / n; o.location = p; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q @ Euler((0, h * 9 + .12 * f, 0)).to_quaternion(); k = s * g * ((.75 + .5 * u) * (1 - u ** 3) if o is not RN else .3 + 1.25 * (1 - (1 - u) ** 2)); o.scale = (k,) * 3
        if f < 9: FL.location = p + V((0, -.15, .05)); FL.data.energy = 32 * big * (1 - f / 9) ** 2
cam = film.cam; cam.data.dof.use_dof = True
# start, end (action time), from (pos, target), to (pos, target), lens, f-stop
SHOTS = [
 (0, 1.12, ((-.70, .05, .78), (-.12, Y0, 1.12)), ((-.52, .40, .80), (-.16, Y0, 1.14)), 27, 5.6),
 (1.12, 1.96, ((-1.15, .42, .60), (-.30, Y0, 1.08)), ((-.85, .62, .56), (-.26, Y0, 1.04)), 28, 5.6),
 (1.96, 2.78, ((.45, .62, .60), (-.02, Y0, 1.05)), ((.85, .60, .66), (.40, Y0, 1.02)), 29, 4),
 (2.78, 4.22, ((-1.95, 1.30, 1.55), (1.3, 3.35, .95)), ((-1.70, 1.10, 1.42), (.9, 3.2, .98)), 25, 5.6),
 (4.22, TW, ((.10, -.95, .52), (.35, Y0, 1.12)), ((-.05, -.55, .55), (.15, Y0, 1.08)), 23, 8),
 (TW, TW + INS, ((.10, .10, .72), (-1.15, Y0 - .15, .98)), ((.12, .55, .74), (-.80, Y0, .98)), 27, 5.6),
 (TW + INS, 7.56, ((-.30, 1.00, 1.05), (-.22, Y0, 1.10)), ((-.26, 1.28, 1.07), (-.24, Y0, 1.10)), 33, 2.8),
 (7.56, 8.72, ((-.55, .25, .62), (-.20, Y0, 1.02)), ((.50, .05, .62), (1.05, Y0 - .1, .80)), 26, 5.6),
 (8.72, 10.02, ((3.40, .45, .62), (.70, 2.95, .80)), ((3.20, .30, .76), (.90, 2.9, .84)), 26, 5.6),
 (10.02, 11.38, ((2.30, .42, .92), (1.16, Y0 - .20, .80)), ((2.10, .30, 1.00), (1.12, Y0 - .20, .94)), 31, 5.6),
 (11.38, 99, ((1.25, .30, .84), (1.25, Y0 - .2, .98)), ((.62, -.95, .92), (.52, Y0 - .1, 1.00)), 29, 7)]
def camera(t, r):
    a = next(q for q in SHOTS if q[0] <= t < q[1]); u = M.sm((r - real_time(a[0])) / max(.1, real_time(min(a[1], END)) - real_time(a[0]))); p, q = V(a[2][0]).lerp(V(a[3][0]), u), V(a[2][1]).lerp(V(a[3][1]), u)
    if a[0] == 7.56: u = M.sm((t - 7.9) / .62); p, q = V(a[2][0]).lerp(V(a[3][0]), u), V(a[2][1]).lerp(V(a[3][1]), u)
    k = sum(s * math.exp(-(r - real_time(h)) * FPS / 4.2) for h, d, s, b in HITS if real_time(h) <= r < real_time(h) + .8); rd = random.Random(int(r * FPS)); D_ = (q - p).length; q = q + V((math.sin(r * 3.3), 0, math.sin(r * 4.2 + 1))) * D_ * .0022 + V([rd.uniform(-1, 1) for _ in range(3)]) * k * D_ * .010
    cam.location = p; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (q - p).to_track_quat("-Z", "Y"); cam.data.lens = a[4]; cam.data.dof.aperture_fstop = a[5]; m = (B.A.matrix_world.translation + S.A.matrix_world.translation) / 2 if not TW <= t < TW + INS else WR.A.matrix_world.translation.copy(); cam.data.dof.focus_distance = max(.5, (V((m.x, Y0 - .1, 1.1)) - p).dot((q - p).normalized())); mid = V((m.x, 0, 0))
    for o, l in zip(RIG, RG): o.location = l + mid
    film.FILL.data.energy = 3 if a[5] < 4.5 else 5; film.FILL.location = p + cam.rotation_quaternion @ V((-.7, .6, 0)); film.FILL.rotation_mode = "QUATERNION"; film.FILL.rotation_quaternion = cam.rotation_quaternion; return a
HF = os.path.join(HERE, "hair.npz"); HAIR = dict(np.load(HF)) if os.path.exists(HF) else {}
def hair(x):
    f = int(math.floor(x)); u = x - f
    if str(f) in HAIR: q = HAIR[str(f)]; q = q + (HAIR[str(f + 1)] - q) * u if u and str(f + 1) in HAIR else q; k = 0; st = []; [st.append(q[a:a + len(l["p"])]) for a, l in zip(np.cumsum([0] + [len(l["p"]) for l in TAILS.L]), TAILS.L)]; TAILS.load(st)
    else: TAILS.settle(t=.5)
    TAILS.apply([S, BOOM])
F0 = next(f for f in range(N) if act_time(f / FPS) >= TW)
LFN = os.path.join(HERE, "loose.json"); LOOSE = {int(k): v for k, v in json.load(open(LFN)).items()} if os.path.exists(LFN) else {}
def swing(x):
    """coats, short hair and free hands as the springs left them, also between two frames"""
    a = min(N - 1, max(0, int(math.floor(x)))); b = min(N - 1, a + 1); u = x - a
    for n, c in WHO.items():
        p, q = LOOSE.get(a, {}).get(n), LOOSE.get(b, {}).get(n)
        if p: q = q if q and act_time(b / FPS) < TW or q and act_time(a / FPS) >= TW else p; BD.Loose.apply(c, {k: [i + (j - i) * u for i, j in zip(p[k], q[k])] for k in p}, hair=None if n == "Wren" else 1.)
    I.upd()
def collect(a, b):
    import pickle; out = {}; [frame(act_time(max(0, a - k) / FPS)) for k in (3, 2, 1)]
    for f in range(a, min(b, N)): T_ = act_time(f / FPS); frame(T_); out[f] = (TAILS.poses([S, BOOM]) if T_ >= TW else None, {n: BD.Loose.sample(c) for n, c in WHO.items() if c is not WR or T_ >= TW})
    pickle.dump(out, open(os.path.join(HERE, "pose_%d.pkl" % a), "wb")); print("FT poses", a, b, len(out), flush=True)
def simulate():
    """the hair over the whole film, in order. Real time, so it keeps swinging through the hit-stops"""
    import pickle, glob; P = {}; new = os.path.getmtime(os.path.join(HERE, "fight.py")); old = [q for q in glob.glob(os.path.join(HERE, "pose_*.pkl")) if os.path.getmtime(q) < new]; assert not old, ("poses older than the choreography", old); [P.update(pickle.load(open(q, "rb"))) for q in glob.glob(os.path.join(HERE, "pose_*.pkl"))]; out = {}
    assert sorted(P) == list(range(N)), "poses missing"
    sp = {n: BD.Loose() for n in WHO}; L = {}
    for f in sorted(P):
        if f == F0: sp = {n: BD.Loose() for n in WHO}
        L[f] = {n: {k: [round(float(q), 3) for q in v] for k, v in sp[n].step(z).items()} for n, z in P[f][1].items()}
    json.dump(L, open(LFN, "w")); LOOSE.clear(); LOOSE.update(L); print("FT loose parts", {n: {k: "%.0f" % max(max(abs(v) for v in L[f][n][k][:3]) for f in L if n in L[f]) for k in ("hem", "hair", "hand.R")} for n in WHO}, flush=True); P = {f: q[0] for f, q in P.items() if f >= F0}
    for f in sorted(P):
        if f == F0: TAILS.settle(pose=P[f])
        else: TAILS.step(1 / FPS, wind=(.5 * M.n1(f / FPS * 1.3, 4), .3 * M.n1(f / FPS, 6), 0), pose=P[f])
        out[str(f)] = np.concatenate(TAILS.state())
    np.savez(HF, **out); HAIR.clear(); HAIR.update(out); print("FT hair simulated", len(out), "frames, fastest tip %.2f m per frame" % max(np.linalg.norm(out[str(f)] - out[str(f - 1)], axis=1).max() for f in range(F0 + 1, N)), flush=True)
for o in sc.objects:
    if o.type == "CURVE" and o.name.startswith("string"): o.hide_render = True          # the long-form's story strings: not in this film
if "street" not in opt:
    import importlib.util as iu_; sp_ = iu_.spec_from_file_location("sk_white_box", r"C:\Users\ASUS\.claude\skills\roblox-animation\scripts\white_box.py"); wb_ = iu_.module_from_spec(sp_); sp_.loader.exec_module(wb_); wb_.make(sc, [o for c in CAST for o in c.objs] + [CR, *ST, ST1, ST2, RN, FL, *PUFF], floor=G)
LAST = [-9]
def show(f):
    """f may lie between two frames: that is how the motion blur is made"""
    r = f / FPS; t = act_time(r)
    for h, d, s, b in HITS:
        if b and h not in SPOT and t >= h: frame(h + .002); SPOT[h] = spot(h).copy()
    if not 0 <= f - LAST[0] <= 1: [frame(act_time(max(0, f - k) / FPS)) for k in (3, 2, 1)]          # a cold start can put the arms and legs in a wrong solution: walk into the frame
    LAST[0] = f; frame(t); hair(f); swing(f); camera(t, r); fx(r, cam); dust(r); film.wind = None; return t
from bpy_extras.object_utils import world_to_camera_view as w2c
def dots():
    """where hands, feet and heads are on the picture, in pixels"""
    out = []
    for c in (BOOM, S, WR):
        for b in ("head", "hand.R", "hand.L", "foot.R", "foot.L", "chest"): q = w2c(sc, cam, c.A.matrix_world @ c.pb[b].tail); out.append((q.x * res, q.y * res * 9 / 16, q.z))
    return out
def blurred(f, path, shutter=.5, px=8., most=6, tmp=None):
    """true motion blur: the shutter stays open for half a frame and several moments in it are averaged (in light, not in display colours). Slow frames get one picture, fast ones up to `most`"""
    shot = lambda x: next(i for i, q in enumerate(SHOTS) if q[0] <= act_time(x / FPS) < q[1]); e = f + shutter if f + shutter < N and shot(min(f + shutter, N - 1)) == shot(f) else f
    n = 1
    if e > f:
        show(f); a = dots(); show(e); b = dots(); LAST[0] = f; mv = max([math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(a, b) if p[2] > .2 and -.1 * res < p[0] < 1.1 * res] + [0]); n = max(1, min(most, math.ceil(mv / px)))
    if n == 1: show(f); sc.render.filepath = path; bpy.ops.render.render(write_still=True); return 1
    acc = 0.; spp0 = sc.cycles.samples; sc.cycles.samples = max(5, round(spp0 * 1.6 / n)); sc.cycles.use_denoising = n < 4; tmp = path[:-4] + "_sub.png"; ff = sc.render.image_settings.file_format; sc.render.image_settings.file_format = "PNG"
    for i in range(n):
        show(f + (e - f) * (i + .5) / n); sc.cycles.seed = i; LAST[0] = f; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp, check_existing=False); im.colorspace_settings.name = "Non-Color"; q = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(q); size = im.size[:]; bpy.data.images.remove(im); acc = acc + q ** 2.2
    os.remove(tmp); sc.cycles.samples = spp0; sc.cycles.use_denoising = True; q = (acc / n) ** (1 / 2.2); im = bpy.data.images.new("acc", *size); im.colorspace_settings.name = "Non-Color"; q[3::4] = 1; im.pixels.foreach_set(q.astype(np.float32)); im.filepath_raw = path; im.file_format = "JPEG"; im.save(quality=93); bpy.data.images.remove(im); sc.render.image_settings.file_format = ff; return n
res = int(opt.get("res", 854)); look.final_cycles(sc, res, res * 9 // 16 // 2 * 2, FPS, int(opt.get("spp", 14)), gpu="gpu" in opt); sc.cycles.max_bounces = 4; sc.cycles.adaptive_threshold = .05
print("FT frames", N, "hits at frames", {h: round(real_time(h) * FPS) for h, *_ in HITS}, flush=True)
if "fit" in opt:
    for k, t in (("b1", .252), ("b2", .722), ("body", 2.10), ("catch", 6.952), ("ko", 7.899), ("bump", 12.0)):
        def miss(d):
            D[k] = d; build(); frame(t); return MISS.get(k, 9)
        if opt["fit"] not in ("1", "") and k not in opt["fit"].split(","): continue
        z = time.time(); L = [(x / 100, miss(x / 100)) for x in range(56, 130, 6)]; ok = [d for d, m in L if m <= .006]; print("FT", k, ["%.2f:%.3f" % q for q in L] if not ok else "", flush=True); D[k] = min(round(I.fit(miss, max(ok), max(ok) + .06, .004, 4) - .004, 3) if ok else min(L, key=lambda q: q[1])[0], 1.28); print("FT fit", k, D[k], "miss %.4f" % miss(D[k]), "%.1fs" % (time.time() - z), flush=True)
    json.dump(D, open(fp, "w"))
if "coat" in opt:
    from collections import Counter
    for t in map(float, opt["coat"].split(",")):
        act(t); o1 = next(o for o in S.objs if o.name.startswith("Shadow_mesh")); ct = I.bvh([o for o in S.objs if o.name.startswith("Shadow_coat")]); e = o1.evaluated_get(bpy.context.evaluated_depsgraph_get()); cn = Counter(); nm = {g.index: g.name for g in o1.vertex_groups}; et = I.bvh([o1]); pr = ct.overlap(et)
        for a, b in pr: v = e.data.polygons[b].vertices[0]; g = max(o1.data.vertices[v].groups, key=lambda g: g.weight) if v < len(o1.data.vertices) else None; cn[(nm[g.group] if g else "?", round((e.matrix_world @ e.data.vertices[v].co).z - G, 1))] += 1
        print("FT coat t%.2f" % t, cn.most_common(6), "hands", [tuple(round(x, 3) for x in I.contact(S, s, [o for o in S.objs if o.name.startswith("Shadow_coat")], skip=())) for s in "RL"], flush=True)
if "scan" in opt:
    for d in (.62, .70, .78, .86, .94):
        D["catch"] = d; build(); L = []
        for t in (5.56, 5.72, 5.9, 6.1, 6.28): frame(t + INS); L.append(MISS["c2"])
        print("FT catch %.2f" % d, "her,his", L, flush=True)
if "boot" in opt:
    dg = lambda: bpy.context.evaluated_depsgraph_get()
    for t in map(float, opt["boot"].split(",")):
        frame(t); print("FT boot", t, {s: (stepWren.at(s, t)[1:], [round(math.degrees(a), 1) for a in (WR.A.matrix_world @ WR.pb["foot." + s].matrix @ WR.rest["foot." + s].inverted()).to_euler()], [c.name + ":%.1f" % c.influence for c in WR.pb["foot." + s].constraints]) for s in "RL"}, "yaw %.1f" % yW(t), "miss", MISS.get("feet"), flush=True)
        for o in WR.objs:
            if "bootSole" in o.name: e = o.evaluated_get(dg()); z = [(e.matrix_world @ v.co).z - G for v in e.data.vertices]; print("FT   ", o.name, "z %.3f..%.3f" % (min(z), max(z)), sorted({o.vertex_groups[g.group].name for v in o.data.vertices for g in v.groups}), flush=True)
if "probe" in opt:
    for d in (.7, .8, .9, 1.0, 1.1, 1.2, 1.3): D["b2"] = d; build(); act(.722); print("FT b2 %.2f miss %.3f" % (d, MISS["b2"]), "target", [round(v, 2) for v in I.outside(B, "R", (1, 0, 0))], "palm", [round(v, 2) for v in I.palm(S, "L")], "shoulder", [round(v, 2) for v in S.A.matrix_world @ S.pb["arm.L"].head], "xS %.2f xB %.2f" % (xS(.722), xB(.722)), flush=True)
if "pose" in opt: collect(*map(int, opt["pose"].split(":")))
if "sim" in opt: simulate()
if "mats" in opt:
    for o in sc.objects:
        if o.type in ("MESH", "CURVE") and o.name[:3] in ("SET", "FAR"):
            for m in o.data.materials:
                b = m and m.node_tree and next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None); q = b and b.inputs["Base Color"].default_value
                if b and q[0] > 3 * max(q[1], q[2], .01): print("RED", o.name, m.name, [round(v, 2) for v in q[:3]], len(o.data.materials), flush=True)
if "check" in opt:
    L_ = [int(q) for q in opt.get("at", "").split(",") if q]; prs = [("Boom_", "Shadow_"), ("Crate", "Boom_"), ("Crate", "Shadow_"), ("Boom_bshoe", "Boom_coat"), ("Shadow_bshoe", "Shadow_coat"), ("Wren_twin", "Wren_mesh"), ("Wren_twin", "Wren_coat"), ("Wren_twin", "Shadow_"), ("Wren_twin", "Wren_bhand"), ("Wren_", "Shadow_"), ("Wren_", "Boom_")]; frame(4.3); BD.light(CAST, False); I.upd(); base = TC.measure(prs[3:5]); st, (a, b) = int(opt["check"].split("@")[0]), map(int, (opt["check"].split("@") + ["0:%d" % N])[1].split(":"))
    [frame(act_time(max(0, a - k) / FPS)) for k in (3, 2, 1)]
    for f in (range(a, b, st) if st > 0 else L_):
        t = act_time(f / FPS); frame(t); t >= TW and hair(f); swing(f); BD.light(CAST, False); I.upd(); r = TC.check(prs, None, quiet=True, lim=.012, base=base); r = [q for q in r if not ("twin" in q[1] and q[2] == "Wren_mesh" and q[4] < .0135)]; z, zn = min(((e.matrix_world @ v.co).z, o.name) for c in ((B, S) if t < TW else (B, S, BOOM)) for o in c.objs if o.type == "MESH" and not o.hide_render for e in [o.evaluated_get(bpy.context.evaluated_depsgraph_get())] for v in e.data.vertices); ms = {k: round(v, 3) for k, v in MISS.items() if k != "c2" and v > .008}
        for c in ((B, S) if t < TW else CAST):
            for sd in "RL":
                pts_ = I.points(c, sd); dp = max(b.depth(q) for o in c.objs if o.name.split("_")[-1].startswith(("coat", "tail", "skirt")) and "trim" not in o.name for b in [TC.Body(o, bpy.context.evaluated_depsgraph_get())] for q in pts_[::2])
                if dp > .012: r.append((None, c.name + " hand " + sd, "own coat", 0, round(dp, 3)))
        if r or ms or z < G - .012: print("FT f%d t%.2f" % (f, t), "miss", ms, MISS.get("c2") if 6.9 < t < 7.7 else "", "low %.3f %s" % (z - G, zn if z < G - .012 else ""), [(q[1], q[2], q[3], q[4]) for q in r][:4], flush=True)
    print("FT checked", a, b, flush=True)
if "still" in opt:
    for f in map(int, opt["still"].split(",")): z = time.time(); t = act_time(f / FPS); y = time.time(); fp_ = os.path.join(OUT, "s_%04d.jpg" % f); nb = blurred(f, fp_) if "blur" in opt else (show(f), setattr(sc.render, "filepath", fp_), bpy.ops.render.render(write_still=True), 1)[-1]; print("FT still", f, "t%.2f" % t, "x%d" % nb, "pose %.1f render %.1f" % (y - z, time.time() - y), flush=True)
if "render" in opt:
    a, b = map(int, opt["render"].split(":")); os.makedirs(OUT, exist_ok=True)
    for f in range(a, min(b, N), int(opt.get("step", 1))):
        fpth = os.path.join(OUT, "f_%04d.jpg" % f)
        if os.path.exists(fpth): continue
        blurred(f, fpth)
    print("FT RENDERED", a, b, flush=True)
