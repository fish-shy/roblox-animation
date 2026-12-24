"""Measured clipping check on posed, evaluated meshes: pictures miss clipping, this does not.
blender -b scene.blend -P touch_check.py -- "Boom_ Aria_" "Boom_hand Boom_coat" "Boom_ Table" frames=10,40,80 [base=1] [floor=0:Boom_,Aria_] [lim=0.02]
Each quoted pair = two name beginnings (use ALL as the second for everything else that is a mesh and visible). In code: touch_check.check(pairs, frames).
Says how deep points of one are inside the other and how many faces cross. Clothes are hollow shells, so there depth stays small and the crossing faces tell the story.
Sleeves and bodies always cross their own coat a little: give base = a frame with a relaxed, clean pose (in code: base=measure(pairs) at that pose) and only what is NEW or worse is reported.
Without a base every layer of clothing is listed. lim is in scene units: scale it with giants. Not seen: a thing that floats fully inside a hollow one without crossing it."""
import bpy, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
RAYS = [V((.31, .87, .38)).normalized(), V((-.62, .21, .75)).normalized(), V((.55, -.71, -.44)).normalized()]
class Body:
    def __init__(s, o, dg):
        e = o.evaluated_get(dg); me = e.to_mesh(); M = e.matrix_world; s.name = o.name; s.co = [M @ v.co for v in me.vertices] if me else []; fs = [tuple(p.vertices) for p in me.polygons] if me else []; e.to_mesh_clear() if me else None; s.ok = bool(fs)
        if s.ok: s.t = BVHTree.FromPolygons(s.co, fs, epsilon=0); s.lo = [min(p[i] for p in s.co) for i in range(3)]; s.hi = [max(p[i] for p in s.co) for i in range(3)]
    def near(s, b): return all(s.lo[i] <= b.hi[i] and b.lo[i] <= s.hi[i] for i in range(3))
    def depth(s, p):
        if not all(s.lo[i] < p[i] < s.hi[i] for i in range(3)): return 0.
        n = 0
        for d in RAYS:
            q = p; k = 0
            while k < 40:
                h = s.t.ray_cast(q, d)
                if h[0] is None: break
                k += 1; q = h[0] + d * 1e-4
            n += k % 2
        return s.t.find_nearest(p)[3] if n >= 2 else 0.
def fam(sc, n, skip=()): return [o for o in sc.objects if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render and (not any(o.name.startswith(k) for k in skip) if n == "ALL" else o.name.startswith(n)) and not any(c.hide_render for c in o.users_collection)]
def measure(pairs, sc=None):
    """{(a, b): (faces, depth)} for the pose as it is now: the clean pose to compare with"""
    return {(a, b): (n, d) for _, a, b, n, d in check(pairs, None, None, -1, sc, True)}
def check(pairs, frames, floor=None, lim=.02, sc=None, quiet=False, base=None):
    """returns [(frame, a, b, faces crossing, depth)] worst first per frame. frames None = only the pose as it is now"""
    sc = sc or bpy.context.scene; out = []
    for f in frames or [None]:
        if f is not None: sc.frame_set(f)
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); B = {}; seen = []
        def body(o):
            if o.name not in B: B[o.name] = Body(o, dg)
            return B[o.name]
        for a, b in pairs:
            A_, B_ = fam(sc, a), fam(sc, b, (a,)); (A_ and B_) or print("NOTHING called", repr(b if A_ else a), "is visible: check the name", flush=True)
            for o in A_:
                x = body(o)
                for p in B_:
                    if p == o: continue
                    y = body(p)
                    if not (x.ok and y.ok and x.near(y)): continue
                    n = len(x.t.overlap(y.t)); d = max([y.depth(q) for q in x.co[::3]] + [x.depth(q) for q in y.co[::3]] + [0.])
                    n0, d0 = (base or {}).get((o.name, p.name), (0, 0.))
                    if (n or d) and lim < 0 or d > d0 + lim or n > 12 + 1.35 * n0: seen.append((f, o.name, p.name, n, round(d, 3)))
        if floor:
            z, names = floor
            for k in names:
                P = [q.z for o in fam(sc, k) for q in body(o).co if body(o).ok]
                if P and min(P) < z - lim: seen.append((f, k, "FLOOR: feet in it", 0, round(z - min(P), 3)))
                if P and min(P) > z + .03: seen.append((f, k, "FLOOR: floating", 0, round(min(P) - z, 3)))
        seen.sort(key=lambda q: (-q[4], -q[3])); out += seen
        if not quiet: print("TOUCH frame", f, "clean" if not seen else "; ".join("%s x %s: %d faces, %.3f deep" % q[1:] for q in seen[:5]), flush=True)
    return out
if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; o = dict(q.split("=", 1) for q in a if "=" in q); P = [tuple(q.split()) for q in a if "=" not in q]; fl = None
    if "floor" in o: z, n = o["floor"].split(":"); fl = (float(z), n.split(","))
    b0 = None
    if "base" in o: bpy.context.scene.frame_set(int(o["base"])); b0 = measure(P)
    r = check(P, [int(v) for v in o["frames"].split(",")] if "frames" in o else None, fl, float(o.get("lim", .02)), base=b0); print("TOUCH DONE,", len(r), "problems")
