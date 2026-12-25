"""A body that bends: second spine hinge, shoulders, wrists, toes, squash and stretch, and loose coat hems and short hair. For the long-form cast, at load time only (cast.blend stays as it is).
    c = knees.add(C["Boom"]); body.add(c)            # Wren: knees.ankles(c) first
New hinges: hips > belly > chest > neck > head, chest > clav.R/L (shoulder) > arm, fore > hand (wrist, now really turns the hand), foot > toe, hips > hem (coat tails, skirt), head > hair (short hair).
c.rot("chest", ...) now spreads over belly and chest by itself, so old shots bend instead of tipping. More: curl, shoulder, wrist, roll, squash, Loose."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector as V, Matrix, Quaternion
def sm(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)
HEMS = ("tail", "skirt", "bag", "buckle", "placket")
def add(c, hairmat=("hair", "handle30")):
    """girls get stiff hair here (hair.freeze). A girl whose name is not in hair.GIRLS: c.girl = True first"""
    A, k, ad = c.A, c.k, c.A.data; import hair as HR
    if "belly" in A.pose.bones: return c
    c.reset(); bpy.context.view_layer.update(); r = {b.name: b.head_local.copy() for b in ad.bones}; za, zn = ad.bones["chest"].head_local.z, ad.bones["chest"].tail_local.z; zm = za + (zn - za) * .42; Mi = A.matrix_world.inverted(); mesh = [o for o in c.objs if o.type == "MESH"]; roll = {}
    pts = lambda o: [Mi @ o.matrix_world @ v.co for v in o.data.vertices]
    feet = {}
    for s in "RL": Y = [p.y for o in mesh if any(q in o.name.lower() for q in ("shoe", "sole", "boot")) and o.name.rstrip("0123456789.").endswith(s) for p in pts(o)]; feet[s] = (min(Y), max(Y)); 
    tops = [max(p.z for p in pts(o)) for o in mesh if any(q in o.name for q in ("tail", "skirt")) and "trim" not in o.name]; piv = (max(tops) if tops else r["hips"].z + .05 * k) - .02 * k
    bpy.context.view_layer.objects.active = A; A.hide_set(False); bpy.ops.object.mode_set(mode="EDIT"); eb = ad.edit_bones
    def bone(n, a, b, par, con=False): e = eb.new(n); e.head, e.tail, e.use_deform = a, b, True; e.parent = eb[par]; e.use_connect = con; return e
    ch = eb["chest"]; ch.use_connect = False; mid = ch.head.lerp(ch.tail, .42); b = bone("belly", ch.head.copy(), mid, "hips"); b.roll = ch.roll; ch.head = mid; ch.parent = b; ch.use_connect = True
    for s in "RL":
        a = eb["arm." + s]; h = a.head.copy(); bone("clav." + s, V((h.x * .3, h.y, h.z)), h, "chest"); a.parent = eb["clav." + s]; a.use_connect = False
        p = eb["pole_arm." + s]; d = p.tail - p.head; p.head = h + V((0, .35 * k, -.55 * k)); p.tail = p.head + d      # elbows point down and back. Straight behind (the old place) they flip over when a hand goes forward and a little up
        y0, y1 = feet[s]; x = eb["foot." + s].head.x; yb = y0 + (y1 - y0) * .36; bone("toe." + s, V((x, yb, .02 * k)), V((x, y0, .02 * k)), "foot." + s)
    bone("hem", V((0, 0, piv)), V((0, 0, piv + .1 * k)), "hips")
    bpy.ops.object.mode_set(mode="OBJECT"); c.pb = pb = A.pose.bones
    for n in ("neck", "clav.R", "clav.L"): ad.bones[n].inherit_scale = "NONE"
    for b in pb: b.rotation_mode = "XYZ"
    ax, az = abs(r["arm.R"].x), r["arm.R"].z; wide = max([abs(p.x) for o in mesh if o.name.endswith("_coat") for p in pts(o) if p.z > az - .1 * k] or [ax])
    def rings(o, cuts, axis):
        M = Mi @ o.matrix_world; I = M.inverted(); n = V((0, 0, 0)); n[axis] = 1; bm = bmesh.new(); bm.from_mesh(o.data)
        for z in cuts: q = V((0, 0, 0)); q[axis] = z; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=I @ q, plane_no=(M.to_3x3().transposed() @ n).normalized(), dist=1e-5)
        bm.to_mesh(o.data); bm.free(); o.data.update()
    def share(o, src, fn, small=False):
        """hand the weight of one bone out to others: fn(point) -> {bone: part}"""
        g = o.vertex_groups.get(src)
        if not g: return 0
        P = pts(o); mid = sum(P, V()) / len(P); n = 0
        for v, p in zip(o.data.vertices, P):
            w = next((q.weight for q in v.groups if q.group == g.index), 0)
            if w <= 0: continue
            n += 1; g.add([v.index], 0, "REPLACE")
            for b, u in fn(mid if small else p).items():
                if u > .0005: (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([v.index], w * u, "ADD")
        return n
    def spine(p):
        up = sm((p.z - zm + .10 * k) / (.20 * k)); return {"belly": 1 - up, "chest": up}
    def coat(p):
        d = spine(p); u = d["chest"] * .92 * sm((abs(p.x) - wide * .42) / (wide * .5)) * sm((p.z - az + .17 * k) / (.15 * k)); d["clav.R" if p.x < 0 else "clav.L"] = u; d["chest"] -= u; return d
    for o in mesh:
        gs = {g.name for g in o.vertex_groups}; Z = [p.z for p in pts(o)]; tall = max(Z) - min(Z); n = o.name
        if "chest" in gs:
            if tall > .15 * k: rings(o, [zm + .10 * k * i / 3 for i in range(-3, 4) if min(Z) < zm + .10 * k * i / 3 < max(Z)], 2)
            share(o, "chest", coat if any(q in n for q in ("_coat", "strap")) else spine, tall < .08 * k)
        if not any(q in n for q in ("slv", "coat", "sleeve")):
            for s in "RL": share(o, "fore." + s, lambda p, s=s: {"hand." + s: 1.})
        for s in "RL":
            if "foot." + s in gs:
                y0, y1 = feet[s]; yb = y0 + (y1 - y0) * .36
                if any(q in n.lower() for q in ("shoe", "sole", "boot")): rings(o, [yb + .02 * k * i for i in (-1, -.4, .2, .8)], 1); share(o, "foot." + s, lambda p, s=s: {"toe." + s: sm((yb + .02 * k - p.y) / (.04 * k)), "foot." + s: 1 - sm((yb + .02 * k - p.y) / (.04 * k))})
        if any(q in n for q in HEMS) and "strap" not in n:
            # only the part that hangs from the hips swings: what lies on the thighs stays on them, or the legs come through
            lo = r["hips"].z - .22 * k; d = lambda p: sm((piv - p.z) / (piv - lo) * 1.1); small = tall < .06 * k and "trim" not in n
            for q, m in (("hips", 1.),): share(o, q, lambda p, q=q, m=m: {"hem": d(p) * m, q: 1 - d(p) * m}, small)
        if n.endswith("_mesh") and "hair" not in gs:                                 # hair that was glued to the head: tips swing, the crown stays
            hm = [i for i, m in enumerate(o.data.materials) if m and any(q in m.name for q in hairmat)]; hv = {i for f in o.data.polygons if f.material_index in hm for i in f.vertices}
            if hv:
                P = pts(o); hz = [P[i].z for i in hv]; top, bot = max(hz), min(hz); G = o.vertex_groups.new(name="hair"); H = o.vertex_groups["head"]
                for i in hv: w = .12 + .88 * sm((top - P[i].z) / (top - bot) * 1.25); G.add([i], w, "REPLACE"); H.add([i], 1 - w, "REPLACE")
    c.rest = {b.name: b.matrix_local.copy() for b in ad.bones}; old = type(c).rot; c._ch = [0, 0, 0]; c._curl = 0.; c.touch = {}; c.wr = {}; c.bendy = True; c._flat, c._push = flat, push
    def rot(b, x=0, y=0, z=0):
        if b == "chest": c._ch = [x, y, z]; old(c, "belly", x * .45 + c._curl * .55, y * .45, z * .40); old(c, "chest", x * .55 + c._curl * .45, y * .55, z * .60)
        else: old(c, b, x, y, z)
    c.rot = rot; rs = type(c).reset
    def reset(): rs(c); c._ch = [0, 0, 0]; c._curl = 0.; c.touch = {}; c.wr = {}
    c.reset = reset
    if HR.is_girl(c): HR.freeze(c)
    bpy.context.view_layer.update(); return c
# ---------------------------------------------------------------- posing
def curl(c, deg): c._curl = deg; c.rot("chest", *c._ch)
def shoulder(c, s, up=0., fwd=0.):
    """degrees: up = shrug, fwd = pushed forward (a punch, a push, a hug)"""
    e = -1 if s == "R" else 1; c.rot("clav." + s, 0, -e * up, -e * fwd)
def wrist(c, s, bend=0., side=0., twist=0.): c.pb["hand." + s].rotation_euler = [math.radians(q) for q in (bend, twist, side)]
def roll(c, s, heel):
    """heel off the ground in degrees while the toes stay down: pushing off, the back foot of a punch, tiptoe. After the foot is placed"""
    M = c.A.matrix_world; b = "ik_foot." + s; h = math.radians(heel); p = c.rest["foot." + s].translation; t = c.rest["toe." + s].translation - p; q = c.pb[b]; r = c.rest[b].to_3x3(); z = q.rotation_euler.copy(); back = t - Matrix.Rotation(h, 3, "X") @ t
    yaw = (r @ z.to_matrix() @ r.inverted()); q.location = q.location + r.inverted() @ (yaw @ back); q.rotation_euler = (r.inverted() @ yaw @ Matrix.Rotation(h, 3, "X") @ r).to_euler("XYZ"); c.rot("toe." + s, -heel)
def squash(c, k):
    """k > 1 = stretched along the spine, < 1 = squeezed. The volume stays the same; head, arms and legs keep their size. .90-1.08 is plenty"""
    w = 1 / math.sqrt(k); c.pb["belly"].scale = (w, k, w)
def flat(c, s, n, w=1., limit=58., part=None):
    """turn the wrist until the nearest side of the hand block faces along n (world): palms and fists lie flat on what they touch. n points from the touched thing to the hand.
    part None = whichever side is nearest: fine for a box or a short touch. In a hold where the arms move, name it, or the hand flips to another side half way: "knuckles" = the end of the fist, "inside" = the side that looks at the other hand (boxes, hugs)"""
    if not getattr(c, "bendy", 0): return
    b = c.pb["hand." + s]; M = (c.A.matrix_world @ b.matrix).to_3x3().normalized(); B = b.rotation_euler.to_matrix(); P = M @ B.inverted(); n = V(n).normalized(); a = P.col[1] * -1 if part == "knuckles" else P @ (c.rest["hand." + s].to_3x3().inverted() @ V((-1 if s == "R" else 1, 0, 0))) if part == "inside" else max((P.col[i] * e for i in range(3) for e in (1, -1)), key=lambda q: q.dot(n)); q = a.rotation_difference(n)
    if math.degrees(q.angle) > limit: q = Quaternion(q.axis, math.radians(limit))
    b.rotation_euler = (P.inverted() @ Quaternion().slerp(q, w).to_matrix() @ P).to_euler("XYZ")
def push(c, s, goal):
    """the shoulder goes with the hand: forward and up when the target is far or high. reach() calls this"""
    if not getattr(c, "bendy", 0): return
    B = c.A.matrix_world @ c.pb["chest"].matrix @ c.rest["chest"].inverted(); q = B.inverted() @ V(goal) - c.rest["arm." + s].translation; L = (c.rest["hand." + s].translation - c.rest["arm." + s].translation).length; far = sm((q.length / L - .55) / .5); d = q.normalized(); e = -1 if s == "R" else 1
    shoulder(c, s, up=22 * max(0, d.z + .25) * far, fwd=(26 * max(0, -d.y) + 12 * max(0, -e * d.x)) * far - 14 * max(0, d.y) * far)
def light(chars, on=True, keep=("_coat", "shoe", "sole", "boot"), all_of=()):
    """posing is 3 times faster when hair, sleeves and faces are not recomputed at every try of every hand. on=False before a clipping check. Rendering is never affected. all_of: characters whose whole body is needed (lying on the floor)"""
    for c in chars:
        c.lite = keep if on and c not in all_of else None                       # interact.surface then only looks at these, and allows for the strap on top
        for o in c.objs + [q for q in bpy.context.scene.objects if q.name.startswith("solid_") and q.parent == c.A]:
            if o.type != "MESH" or on and (any(k in o.name for k in keep) and not o.name.startswith("solid_") or c in all_of and not any(k in o.name for k in ("strap", "placket"))): v = True
            else: v = not on
            for m in o.modifiers:
                if m.show_viewport != v: m.show_viewport = v
# ---------------------------------------------------------------- things that trail behind
class Loose:
    """swing for coat hems, skirts, boys' short hair and free hands. One spring per part, driven by how the body really moves.
    now = Loose.sample(c) every frame (can be collected in parallel), then L.step(now) in order gives the numbers for Loose.apply(c, numbers)"""
    PART = {"hem": (.24, 2.3, .22, 24), "hair": (.20, 3.6, .24, 13), "hand.R": (.12, 5.0, .4, 16), "hand.L": (.12, 5.0, .4, 16)}      # length, swings a second, damping, most degrees
    def __init__(s): s.p = {}; s.v = {}; s.tw = {}; s.last = None
    @staticmethod
    def sample(c):
        out = {}
        for n in Loose.PART:
            par = {"hem": "hips", "hair": "head", "hand.R": "fore.R", "hand.L": "fore.L"}[n]; R0 = c.rest[n]; M = c.A.matrix_world @ c.pb[par].matrix @ c.rest[par].inverted(); out[n] = np.array(M @ Matrix.Translation(R0.translation), float)      # the hinge, with the axes of the standing body
        out["k"] = c.k; out["touch"] = dict(c.touch); return out
    def step(s, now, dt=1 / 24, sub=8):
        res = {}; k = now["k"]; last = s.last or now
        for n, (ln, hz, dm, most) in Loose.PART.items():
            down = np.array((0, 0, -ln * k)); a0, a1 = (q[n][:3, :3] @ down + q[n][:3, 3] for q in (last, now)); h = dt / sub; w = 2 * math.pi * hz; f0, f1 = (q[n][:3, :3] @ np.array((0, -1., 0)) for q in (last, now)); y0, y1 = math.atan2(f0[1], f0[0]), math.atan2(f1[1], f1[0]); y1 = y0 + (y1 - y0 + math.pi) % (2 * math.pi) - math.pi; flatf = min(1., math.hypot(*f1[:2]) * 1.4)
            if n not in s.p or np.linalg.norm(a1 - a0) > .6 * k: a0, y0 = a1, y1; s.p[n] = a1.copy(); s.v[n] = np.zeros(3); s.tw[n] = [y1, 0.]
            p, v, t = s.p[n], s.v[n], s.tw[n]; t[0] += round((y0 - t[0]) / (2 * math.pi)) * 2 * math.pi
            for j in range(1, sub + 1):
                g = a0 + (a1 - a0) * j / sub; v = v + (w * w * (g - p) - 2 * dm * w * v) * h; p = p + v * h; far = p - g; q = np.linalg.norm(far)
                if q > ln * k * .5: p = g + far / q * ln * k * .5; v *= .8
                yy = y0 + (y1 - y0) * j / sub; t[1] += (w * w * (yy - t[0]) - 2 * dm * w * t[1]) * h; t[0] += t[1] * h
                if abs(t[0] - yy) > .5: t[0] = yy + math.copysign(.5, t[0] - yy); t[1] *= .8
            s.p[n], s.v[n] = p, v; d = now[n][:3, :3].T @ (p - a1); lim = lambda q: most * math.tanh(q / most); tw = math.degrees(t[0] - y1) * flatf; free = 1 - now["touch"].get(n[-1], 0) if n.startswith("hand") else 1
            res[n] = [lim(math.degrees(math.atan2(-d[1], ln * k))) * -free, lim(math.degrees(math.atan2(d[0], ln * k))) * -free, lim(tw) * free * (0 if n.startswith("hand") else 1), min(.22, (abs(y1 - y0) / dt / 14) ** 2 * .22) if n == "hem" else 0.]
        s.last = now; return res
    @staticmethod
    def apply(c, res, hair=1., hem=1., hands=1.):
        """the short-hair bounce is for boys: on a girl with stiff hair (hair.freeze) it does nothing. hair=None: leave the hair bone alone"""
        for n, m in (("hem", hem), ("hair", hair)):
            if n in res and m is not None: x, y, z, fl = res[n]; c.rot(n, x * m, y * m, z * m); 
        if "hem" in res: q = 1 + res["hem"][3] * hem; c.pb["hem"].scale = (q, 1, q)
        for s in "RL":
            if not c.touch.get(s) and hands: x, y, z, _ = res["hand." + s]; r = c.rest["hand." + s].to_3x3(); e = c.pb["hand." + s]; q = (r.inverted() @ Matrix.Rotation(math.radians(y * hands), 3, "Y") @ Matrix.Rotation(math.radians(x * hands), 3, "X") @ r).to_quaternion() @ e.rotation_euler.to_quaternion(); e.rotation_euler = q.to_euler("XYZ")
