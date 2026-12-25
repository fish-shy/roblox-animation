"""Girls' hair, STIFF: it keeps its shape and goes where the head goes. No swing, no trailing, no wind (the user, 2026-12-25: "remove hair physics on girl ... the hair to be stiff").
The one thing it still does is give way: it is pushed out of the head, coat, arms or another person, so nothing goes through it. That depends only on the pose of this frame, so frames can be made in any order and nothing has to be simulated first.
  freeze(c)         every girl: no wind in her hair, no sway of the hair bone. body.add does it by itself
  t = Tails(c, [["Wren_twin-1"], ["Wren_twin1"], ["Wren_tieEnd-1"], ["Wren_tieEnd1"]])      # one list of name beginnings per lock, on the standing pose
  every frame, after the body is posed: t.apply([enemy])
physics=True (Tails and Down) brings the old swing back. ONLY when the user asks for moving hair in that shot. Then the frames must go IN ORDER: t.settle() on the first frame and after a cut, t.step(1/24, others=[enemy]), t.apply().
Rendering that in parts: run the film once without rendering, keep t.state() per frame, then t.load(state); t.apply(). The scalp hair itself stays on the head bone."""
import bpy, math, numpy as np
from mathutils import Vector as V, Matrix
DIRS = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float); DIRS /= np.linalg.norm(DIRS, axis=1)[:, None]
BODY = ("head", "neck", "chest", "hips", "arm.R", "arm.L", "fore.R", "fore.L", "hand.R", "hand.L", "thigh.R", "thigh.L")
_B = {}
GIRLS = ("Wren", "Mom", "Aria", "Luna", "Mia", "Nova", "Hana", "Girl")
def is_girl(c): return getattr(c, "girl", c.name.startswith(GIRLS))          # another name: set c.girl = True before body.add
def freeze(c):
    """hair that never moves by itself: takes out the wind ripple of film.wire and holds the hair bone still. Coat and skirt keep moving"""
    if getattr(c, "stiff_hair", False): return c
    c.stiff_hair = True; keep = []
    for m, a in getattr(c, "mods", []):
        o = m.id_data
        if "hair" in o.name.lower() or "twin" in o.name or "tie" in o.name or "mesh" in o.name: o.modifiers.remove(m)
        else: keep.append((m, a))
    if hasattr(c, "mods"): c.mods = keep
    old = c.rot; c.rot = lambda b, x=0, y=0, z=0: old(b, 0, 0, 0) if b == "hair" else old(b, x, y, z); c.rot("hair"); return c
def npm(m): return np.array(m, float)
def solids(c, skip=("hair", "twin", "tie", "face_", "sweat")):
    """each body part as a tight many-sided block (26 planes) in its bone's space, clothes included: cheap, and it has no inside to get lost in"""
    if c.A.name in _B: return _B[c.A.name]
    P = {}; Mi = c.A.matrix_world.inverted()
    for o in c.objs:
        if o.type != "MESH" or o.hide_render or any(k in o.name for k in skip): continue
        nm = {g.index: g.name for g in o.vertex_groups}; M = Mi @ o.matrix_world
        for v in o.data.vertices:
            w = [(g.weight, nm[g.group]) for g in v.groups if nm.get(g.group) in BODY]
            if w: P.setdefault(max(w)[1], []).append((M @ v.co)[:])
    _B[c.A.name] = {}
    for b, p in P.items():
        if len(p) >= 8: q = (npm(c.rest[b].inverted()) @ np.c_[np.array(p), np.ones(len(p))].T).T[:, :3]; _B[c.A.name][b] = (q @ DIRS.T).max(0)
    return _B[c.A.name]
def where(c): A = c.A.matrix_world; return {(c.A.name, b): (npm(A @ c.pb[b].matrix), h) for b, h in solids(c).items()}
def outside(p, M, h):
    """signed distance of points to one block, and the way out"""
    R, t = M[:3, :3], M[:3, 3]; d = (p - t) @ R @ DIRS.T - h; i = d.argmax(1); return d[np.arange(len(p)), i], DIRS[i] @ R.T
def way_out(p, M, h, e, pad):
    """how far each point must go along its own direction e to be pad outside the block (0 when it is outside already)"""
    N = DIRS @ M[:3, :3].T; d = (p - M[:3, 3]) @ N.T - h - pad; ne = e @ N.T; t = np.where(ne > .05, -d / np.maximum(ne, .05), 9.).min(1); return np.where(d.max(1) < 0, t, 0.)
def rot_between(a, b):
    v = np.cross(a, b); c = float(a @ b)
    if c < -.9999: return np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + k + k @ k / (1 + c)
class Tails:
    def __init__(s, c, locks, n=8, stiff=.16, damp=.985, gravity=9.81, pad=.006, physics=False):
        s.physics, s.oth = physics, (); s.c, s.damp, s.g, s.pad, s.L = c, damp, gravity, pad, []; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); s.H0 = npm(c.A.matrix_world @ c.pb["hair"].matrix); Hi = np.linalg.inv(s.H0); body = where(c)
        for names in locks:
            obs = [o for o in c.objs if o.type == "MESH" and any(o.name.startswith(q) for q in names)]; W = []
            for o in obs: e = o.evaluated_get(dg); W.append(np.array([(e.matrix_world @ v.co)[:] for v in e.data.vertices]))
            A = np.concatenate(W); z = A[:, 2]; m = max(3, n if z.max() - z.min() > .3 * c.k else n // 2); cut = np.linspace(z.max(), z.min(), m); C = []
            for q in cut: w = np.exp(-((z - q) / ((z.max() - z.min()) / m * .7)) ** 2); C.append((A * w[:, None]).sum(0) / w.sum())
            C = np.array(C); C[:, 2] = cut; near = np.linalg.norm(A[:, None] - C[None], axis=2); i = near.argmin(1); r = np.array([near[i == k, k].max() if (i == k).any() else .02 for k in range(m)]); sg = (C[1:] - C[:-1]); L = np.linalg.norm(sg, axis=1)
            s.L.append(dict(obs=obs, W=[(Hi @ np.c_[w, np.ones(len(w))].T).T[:, :3] for w in W], C=(Hi @ np.c_[C, np.ones(m)].T).T[:, :3], len=L, r=np.minimum(r, .075 * c.k), free={k: np.minimum(outside(C, *b)[0], 9) for k, b in body.items()}, k=stiff * np.linspace(1, .12, m) ** 1.5, p=C.copy(), q=C.copy()))
            for o in obs: [o.modifiers.remove(x) for x in list(o.modifiers)]; o.animation_data_clear(); o.parent = None; o.constraints.clear(); o.matrix_world = Matrix(); o.shape_key_clear() if o.data.shape_keys else None
        s.prev = None
    def head(s): return npm(s.c.A.matrix_world @ s.c.pb["hair"].matrix)
    def settle(s, others=(), t=1.2, pose=None):
        if not s.physics: return s.still(others, pose)
        pose = pose or s.poses(others); s.prev = None; H = pose[0]
        for l in s.L: l["p"] = (H[:3, :3] @ l["C"].T).T + H[:3, 3]; l["q"] = l["p"].copy()
        for _ in range(int(t * 24)): s.step(pose=pose)
        for l in s.L: l["q"] = l["p"].copy()
    def poses(s, others=()):
        """(head matrix, every body block) of this moment: collect these in parallel for a long film, then run step(pose=...) over them in one quick pass"""
        body = where(s.c); [body.update(where(o)) for o in others]; return s.head(), body
    def still(s, others=(), pose=None):
        """stiff: the lock as it was modelled, carried by the head, and moved aside only where it would go through something"""
        s.oth = others; H, body = pose or s.poses(others); own = {k for k in body if k[0] == s.c.A.name}
        for l in s.L:
            p = (H[:3, :3] @ l["C"].T).T + H[:3, 3]; m = len(p)
            for _ in range(4):
                for k, (M, q) in body.items():
                    dist, n = outside(p, M, q); need = (np.minimum(l["r"] + s.pad, np.maximum(l["free"][k], -.02)) if k in own else l["r"] + s.pad) - dist; w = need > 0; w[:2] = False; p[w] += n[w] * need[w, None]
                for i in range(2, m): d = p[i] - p[i - 1]; p[i] = p[i - 1] + d / (np.linalg.norm(d) + 1e-9) * l["len"][i - 1]
            l["p"] = p; l["q"] = p.copy()
    def step(s, dt=1 / 24, others=(), sub=8, wind=(0, 0, 0), pose=None):
        if not s.physics: return s.still(others, pose)
        H, body = now = pose or s.poses(others); own = {k for k in body if k[0] == s.c.A.name}; H0, b0 = s.prev or now; s.prev = now; h = dt / sub
        for j in range(1, sub + 1):
            f = j / sub; Hj = H0 + (H - H0) * f; R = Hj[:3, :3]; bj = {k: (b0[k][0] + (M - b0[k][0]) * f if k in b0 else M, q) for k, (M, q) in body.items()}
            for l in s.L:
                goal = (R @ l["C"].T).T + Hj[:3, 3]; p, m = l["p"], len(l["p"]); new = p + np.clip((p - l["q"]) * s.damp, -.09, .09) + (np.array((0, 0, -s.g)) + np.array(wind)) * h * h; l["q"] = p.copy()
                for it in range(3):
                    new[:2] = goal[:2]
                    for i in range(2, m):
                        d = new[i] - new[i - 1]; d /= np.linalg.norm(d) + 1e-9; e = goal[i] - goal[i - 1]; e /= np.linalg.norm(e) + 1e-9; d = d + (e - d) * l["k"][i] * (it == 0); new[i] = new[i - 1] + d / (np.linalg.norm(d) + 1e-9) * l["len"][i - 1]
                    for k, (M, q) in bj.items():
                        dist, n = outside(new, M, q); need = (np.minimum(l["r"] + s.pad, np.maximum(l["free"][k], -.02)) if k in own else l["r"] + s.pad) - dist; w = need > 0; w[:2] = False; push = n[w] * need[w, None]; new[w] += push; l["q"][w] += push * .9      # a touch soaks up speed: without this the lock is flicked away
                l["p"] = new
    def state(s): return [l["p"].copy() for l in s.L]
    def load(s, st):
        for l, p in zip(s.L, st): l["p"] = np.array(p)
    def apply(s, others=None):
        """put the real hair pieces on their line"""
        if not s.physics: s.still(s.oth if others is None else others)
        R = s.head()[:3, :3]
        for l in s.L:
            C, p, m = l["C"], l["p"], len(l["p"]); D0 = np.gradient(C, axis=0); D = np.gradient(p, axis=0); Q = []
            for i in range(m): a = R @ D0[i]; Q.append(rot_between(a / np.linalg.norm(a), D[i] / (np.linalg.norm(D[i]) + 1e-9)) @ R)
            Q = np.array(Q)
            for o, W in zip(l["obs"], l["W"]):
                d = np.linalg.norm(W[:, None] - C[None], axis=2); w = np.exp(-(d / (l["len"].mean() * .75)) ** 2 + (d.min(1)[:, None] / (l["len"].mean() * .75)) ** 2); w /= w.sum(1)[:, None]; X = (w[:, :, None] * (p[None] + np.einsum("mij,vmj->vmi", Q, W[:, None] - C[None]))).sum(1); o.data.vertices.foreach_set("co", X.ravel().astype(np.float32)); o.data.update()
# ---------------------------------------------------------------- long hair worn down
def yaw_of(M): f = M[:3, :3] @ np.array((0, -1., 0)); return math.atan2(f[0], -f[1])
def near(a, b): return b + (a - b + math.pi) % (2 * math.pi) - math.pi
class Down:
    """long loose hair in ONE mesh, falling over back and shoulders. The top is fixed to the head; from the ears down it lies on her back as it was modelled, leans and turns with the chest, and goes over elbows. It does not trail, swing or lag. (Hanging it straight down instead pressed it into a leaning back, and it broke into tiles.)
      h = Down(c, ["WrenDown_hair"])     on the standing pose, before the first frame. Then h.apply() every frame, in any order
    physics=True, only when the user asks for it: it trails, swings on and wraps round late; then settle / step / state / load as Tails. That is a few springs round the head, and every part of the hair is BENT along a smooth curve by the nearest ones. Do not simulate long hair as chains of points: they catch on the shoulders, the ends crumple and the thin front locks tear into wires.
    The knobs below only count with physics=True.
    swing = stiffness, swings per second. damp = how soon it is quiet (1 = no swinging back). air = how far it trails when running. most = furthest the ends move, as part of the length. late = most degrees the ends lag in a turn"""
    def __init__(s, c, names, strands=9, swing=2.3, damp=.62, air=4., top=.17, bone="head", most=.22, late=20, physics=False):
        s.physics = physics; s.c, s.hz, s.dm, s.air, s.b, s.most, s.late = c, swing, damp, air, bone, most, math.radians(late); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); s.hp = np.append(np.array(c.rest[bone].translation), 1.); H = npm(c.A.matrix_world @ c.pb[bone].matrix @ c.rest[bone].inverted()); hp = (H @ s.hp)[:3]; Hi = np.linalg.inv(H); body = where(c); s.obs = [o for o in c.objs if o.type == "MESH" and any(o.name.startswith(q) for q in names)]; W = []
        for o in s.obs: e = o.evaluated_get(dg); W.append(np.array([(e.matrix_world @ v.co)[:] for v in e.data.vertices]))
        A = np.concatenate(W); s.hinge = hp + np.array((0, 0, .10 * c.k)); z0 = hp[2] + top * c.k; s.len = z0 - np.percentile(A[:, 2], 1); s.yaw0 = yaw_of(H); s.ang = np.arange(strands) / strands * 2 * math.pi; s.out = np.c_[np.sin(s.ang), -np.cos(s.ang), 0 * s.ang]      # 0 = in front of the face
        s.W, s.loc, s.u, s.s, s.w, s.gap = W, [], [], [], [], []; mid = np.median(A[A[:, 2] > z0], axis=0)
        for w in W:
            s.loc.append((Hi @ np.c_[w, np.ones(len(w))].T).T[:, :3]); d = np.clip((z0 - w[:, 2]) / s.len, 0, 1); s.s.append(d); u = np.clip(d / .38, 0, 1); s.u.append(u * u * (3 - 2 * u)); a = np.arctan2(w[:, 0] - mid[0], -(w[:, 1] - mid[1])); q = np.exp(-(((a[:, None] - s.ang[None] + math.pi) % (2 * math.pi) - math.pi) / (2 * math.pi / strands * .75)) ** 2); s.w.append(q / q.sum(1)[:, None]); s.gap.append({k: np.minimum(outside(w, *z)[0], .008 * c.k) for k, z in body.items()})
        for o in s.obs: [o.modifiers.remove(x) for x in list(o.modifiers)]; o.animation_data_clear(); o.parent = None; o.constraints.clear(); o.matrix_world = Matrix(); o.shape_key_clear() if o.data.shape_keys else None
        from mathutils.kdtree import KDTree; s.nb = []
        for w in W:                                                 # who lies next to whom, so a push spreads softly over the hair
            kd = KDTree(len(w)); [kd.insert(q, i) for i, q in enumerate(w)]; kd.balance(); rd = np.random.default_rng(1); I_ = np.zeros((len(w), 24), int)
            for i, q in enumerate(w): r = [j for _, j, _ in kd.find_range(q, .13 * c.k)]; I_[i] = rd.choice(r, 24, replace=len(r) < 24)
            s.nb.append(I_)
        s.p = s.v = s.last = None; s.tw = [0., 0.]; s.L = [dict(p=np.zeros((strands + 1, 3)))]
    def pose(s):
        A = s.c.A.matrix_world; return npm(A @ s.c.pb[s.b].matrix @ s.c.rest[s.b].inverted()), npm(A @ s.c.pb["chest"].matrix @ s.c.rest["chest"].inverted())
    def poses(s, others=()): return s.pose()
    def _roots(s, H, y): R = np.array(((math.cos(y), -math.sin(y), 0), (math.sin(y), math.cos(y), 0), (0, 0, 1.))); return (H @ s.hp)[:3] + np.array((0, 0, .10 * s.c.k)), R
    def settle(s, *a, t=2., pose=None, **k):
        if not s.physics: return s.still(pose)
        s.last = None
        for _ in range(int(t * 24)): s.step(pose=pose)
    def still(s, pose=None):
        s.L[0]["p"][:] = 0; s.L[0]["p"][-1, 0] = yaw_of((pose or s.pose())[1])
    def step(s, dt=1 / 24, others=(), sub=8, wind=(0, 0, 0), pose=None):
        if not s.physics: return s.still(pose)
        now = pose or s.pose(); last = s.last or now; h = dt / sub; w = 2 * math.pi * s.hz; Y = []
        for H, C in (last, now): yc, yh = yaw_of(C), yaw_of(H); Y.append(yc + (near(yh, yc) - yc) * .55)          # the ends lie on the back: they follow the shoulders more than the face
        if s.last is None: s.tw = [Y[1], 0.]
        s.tw[0] = near(s.tw[0], Y[0]); Y[1] = near(Y[1], Y[0]); G = []
        for (H, C), y in zip((last, now), Y): o, R = s._roots(H, y); G.append(o + (R @ (s.out * .16 * s.c.k).T).T - np.array((0, 0, s.len)))
        if s.last is None: s.p, s.v = G[1].copy(), np.zeros_like(G[1])
        for j in range(1, sub + 1):
            f = j / sub; g = G[0] + (G[1] - G[0]) * f; y = Y[0] + (Y[1] - Y[0]) * f; a = w * w * (g - s.p) - 2 * s.dm * w * (s.v - (G[1] - G[0]) / dt * .25) - s.air * (s.v - np.array(wind, float)); a[:, 2] += 2.2 * w * w * (g - s.p)[:, 2]; s.v = s.v + a * h; s.p = s.p + s.v * h
            s.tw[1] += ((w * 1.5) ** 2 * (y - s.tw[0]) - 2 * .45 * w * 1.5 * s.tw[1]) * h; s.tw[0] += s.tw[1] * h; far = s.tw[0] - y
            if abs(far) > s.late: s.tw[0] = y + math.copysign(s.late, far); s.tw[1] *= .7
        d = s.p - G[1]; o, R = s._roots(now[0], s.tw[0]); ou = (R @ s.out.T).T; most = s.most * s.len; q = np.linalg.norm(d, axis=1)[:, None] + 1e-9; d = d / q * most * np.tanh(q / most)
        inn = (d * ou).sum(1)[:, None]; d = d - ou * np.minimum(inn + .02 * s.c.k, 0) * .85; d = .6 * d + .2 * np.roll(d, 1, 0) + .2 * np.roll(d, -1, 0)      # hardly inwards: there is a neck and a back. And neighbours go together
        s.L[0]["p"] = np.concatenate([d, [[s.tw[0], 0, 0]]]); s.last = now
    def state(s): return [s.L[0]["p"].copy()]
    def load(s, st): s.L[0]["p"] = np.array(st[0])
    def apply(s, others=None):
        if not s.physics: s.still()
        H, C = s.pose(); st = s.L[0]["p"]; d, y = st[:-1], st[-1, 0]; o_, R = s._roots(H, y - s.yaw0); body = where(s.c)
        for o, w, l, u, z, k, gap, nb in zip(s.obs, s.W, s.loc, s.u, s.s, s.w, s.gap, s.nb):
            a = (H[:3, :3] @ l.T).T + H[:3, 3]; b = ((R @ (w - s.hinge).T).T + o_) if s.physics else (C[:3, :3] @ l.T).T + C[:3, 3]; e = k @ d; m = z[:, None] ** 1.45; b = b + e * m; b[:, 2] += np.minimum((e[:, :2] ** 2).sum(1) * z ** 1.9 / (2 * s.len) * 1.25, s.len * .5); X = a + (b - a) * u[:, None]
            e = X - o_; e[:, 2] = 0; e /= np.linalg.norm(e, axis=1)[:, None] + 1e-9; back = np.clip(-(e @ (R @ np.array((0, -1., 0)))) * 3 + .6, 0, 1); go = np.zeros(len(X))
            for q, (M, h) in body.items():                              # an elbow swings back into the hair: the hair goes OVER it, outwards, never round the inside
                if q[1][:4] in ("arm.", "fore", "hand"): go = np.maximum(go, np.minimum(way_out(X, M, h, e, .045 * s.c.k), .30 * s.c.k))
            for _ in range(5): go = np.maximum(go, go[nb].mean(1) * 1.12)          # a soft slope round the elbow, not a rock
            for _ in range(2): go = .4 * go + .6 * go[nb].mean(1)
            X = X + e * (go * back * np.minimum(1, u * 2))[:, None]
            for q, (M, h) in body.items():
                if q in gap: t, n = outside(X, M, h); X = X + n * np.clip(gap[q] - t, 0, .20 * s.c.k)[:, None] * np.minimum(1, u * 2)[:, None]
            o.data.vertices.foreach_set("co", X.ravel().astype(np.float32)); o.data.update()
