"""Hair physics for loose hair (pigtails, ponytails, long locks, ribbons): real swing and weight, and it cannot go through the head, coat, arms or another person.
  t = Tails(c, [["Wren_twin-1"], ["Wren_twin1"], ["Wren_tieEnd-1"], ["Wren_tieEnd1"]])      # one list of name beginnings per lock, on the standing pose
  every frame IN ORDER, after the body is posed: t.step(1/24, others=[enemy])   then t.apply()
Rendering in parts or stills: run the whole film once without rendering, keep t.state() per frame, then t.load(state); t.apply().
A cut, a teleport or the first frame: t.settle(). The scalp hair itself stays on the head bone."""
import bpy, math, numpy as np
from mathutils import Vector as V, Matrix
DIRS = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float); DIRS /= np.linalg.norm(DIRS, axis=1)[:, None]
BODY = ("head", "neck", "chest", "hips", "arm.R", "arm.L", "fore.R", "fore.L", "hand.R", "hand.L", "thigh.R", "thigh.L")
_B = {}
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
def rot_between(a, b):
    v = np.cross(a, b); c = float(a @ b)
    if c < -.9999: return np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + k + k @ k / (1 + c)
class Tails:
    def __init__(s, c, locks, n=8, stiff=.16, damp=.985, gravity=9.81, pad=.006):
        s.c, s.damp, s.g, s.pad, s.L = c, damp, gravity, pad, []; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); s.H0 = npm(c.A.matrix_world @ c.pb["hair"].matrix); Hi = np.linalg.inv(s.H0); body = where(c)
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
        pose = pose or s.poses(others); s.prev = None; H = pose[0]
        for l in s.L: l["p"] = (H[:3, :3] @ l["C"].T).T + H[:3, 3]; l["q"] = l["p"].copy()
        for _ in range(int(t * 24)): s.step(pose=pose)
        for l in s.L: l["q"] = l["p"].copy()
    def poses(s, others=()):
        """(head matrix, every body block) of this moment: collect these in parallel for a long film, then run step(pose=...) over them in one quick pass"""
        body = where(s.c); [body.update(where(o)) for o in others]; return s.head(), body
    def step(s, dt=1 / 24, others=(), sub=8, wind=(0, 0, 0), pose=None):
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
    def apply(s):
        """bend the real hair pieces along the simulated line"""
        R = s.head()[:3, :3]
        for l in s.L:
            C, p, m = l["C"], l["p"], len(l["p"]); D0 = np.gradient(C, axis=0); D = np.gradient(p, axis=0); Q = []
            for i in range(m): a = R @ D0[i]; Q.append(rot_between(a / np.linalg.norm(a), D[i] / (np.linalg.norm(D[i]) + 1e-9)) @ R)
            Q = np.array(Q)
            for o, W in zip(l["obs"], l["W"]):
                d = np.linalg.norm(W[:, None] - C[None], axis=2); w = np.exp(-(d / (l["len"].mean() * .75)) ** 2 + (d.min(1)[:, None] / (l["len"].mean() * .75)) ** 2); w /= w.sum(1)[:, None]; X = (w[:, :, None] * (p[None] + np.einsum("mij,vmj->vmi", Q, W[:, None] - C[None]))).sum(1); o.data.vertices.foreach_set("co", X.ravel().astype(np.float32)); o.data.update()
