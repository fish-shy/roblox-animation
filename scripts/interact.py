"""People touching people and things, for the long-form cast (lib.Char with knees.add). Every contact is solved on the real meshes and can be measured.
Order inside one frame: pose BOTH bodies (hips, chest, head, feet) > look_at > the one who leads the contact > the one who follows > things that are carried.
Points and directions are world space, metres. side "R"/"L" is the character's own right/left."""
import bpy, math, random
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
def upd(): bpy.context.view_layer.update()
def sm(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)
_H = {}
def _hand(c, s):
    """(bone, corner points of the hand block in that bone's space), from the mesh: the bone runs beside the block, never aim with the bone"""
    k = (c.A.name, s)
    if k in _H: return _H[k]
    Mi = c.A.matrix_world.inverted(); w = c.rest["hand." + s].translation; P = []
    for o in c.objs:
        if o.type != "MESH" or o.hide_render or any(x in o.name for x in ("slv", "coat", "knit", "sleeve", "hood")): continue
        g = {v.index: v.name for v in o.vertex_groups if v.name in ("fore." + s, "hand." + s)}; M = Mi @ o.matrix_world; only = "bhand" + s in o.name
        for v in o.data.vertices:
            ws = [q for q in v.groups if q.group in g and q.weight > .6]
            if ws and (only or (M @ v.co).z < w.z + .02 * c.k): P.append((g[ws[0].group], M @ v.co))
    n = [b for b, _ in P]; b = max(set(n), key=n.count); R = c.rest[b].inverted(); Q = [R @ p for a, p in P if a == b]; _H[k] = (b, Q, sum(Q, V()) / len(Q)); return _H[k]
def points(c, s): b, Q, _ = _hand(c, s); M = c.A.matrix_world @ c.pb[b].matrix; return [M @ q for q in Q]
def palm(c, s): b, _, m = _hand(c, s); return c.A.matrix_world @ c.pb[b].matrix @ m
def local(c, p, bone="chest"):
    """a point given on the standing body (x to the character's left, -y forward, z up), carried along by that bone: for guards, hands on hips, things on the back"""
    return c.A.matrix_world @ c.pb[bone].matrix @ c.rest[bone].inverted() @ V(p)
def reach(c, s, target, normal=None, w=1., roll=0., gap=0., tries=6, face=None, fw=1., part=None):
    """put the hand block on `target`. With `normal` (pointing out of the surface) the block's outside touches the surface there, else its middle goes there.
    With body.add the shoulder goes along by itself, and the wrist lays the hand flat along `normal` (or `face`, fw 0..1 fades that in); c.wr[s] = (bend, side, twist) for a wrist pose of your own.
    w 0..1 fades from the arm's own pose. Returns how far it missed: more than .01 means out of reach, so step closer, lean or turn the chest"""
    z = c.pb["fore." + s].constraints["IK"]; a = c.__dict__.setdefault("_pole" + s, z.pole_angle); z.pole_angle = a + math.radians(roll); c.ik(s, 1.); goal = V(target); n = V(normal).normalized() if normal is not None else None; p = goal.copy(); upd()
    if getattr(c, "bendy", 0):
        c._push(c, s, goal); face = n if face is None else face; c.touch[s] = fw if face is not None else 0; c.pb["hand." + s].rotation_euler = [math.radians(q) for q in c.wr.get(s, (0, 0, 0))]; upd()
    else: face = None
    for k_ in range(tries):
        c.to("ik_hand." + s, p); upd()
        if face is not None and k_ < max(1, tries - 2): c._flat(c, s, face, fw, part=part); upd()
        now = palm(c, s) if n is None else palm(c, s) + n * (min((q - palm(c, s)).dot(n) for q in points(c, s)) - gap); d = goal - now; p = p + d
        if d.length < .0005: break
    if w < 1: c.ik(s, w); upd()
    return d.length
# ---------------------------------------------------------------- surfaces
def shapes(c_or_objs, skip=()): lt = getattr(c_or_objs, "lite", None); L = c_or_objs.objs if hasattr(c_or_objs, "objs") else c_or_objs; return [o for o in L if o.type == "MESH" and not o.hide_render and not any(k in o.name for k in ("face_",) + tuple(skip)) and (not lt or any(k in o.name for k in lt))]
def surface(c_or_objs, origin, direction, skip=("slv",)):
    """first point of the body or thing hit by a line: (point, outward normal) or None. Aim fists, shoves, pats and hugs at this"""
    dg = bpy.context.evaluated_depsgraph_get(); best = None; o0, d = V(origin), V(direction).normalized()
    for o in shapes(c_or_objs, skip):
        e = o.evaluated_get(dg); Mi = e.matrix_world.inverted(); dl = (Mi.to_3x3() @ d); h = e.ray_cast(Mi @ o0, dl.normalized())
        if h[0]:
            p = e.matrix_world @ h[1]; L = (p - o0).dot(d)
            if best is None or L < best[0]: n = (Mi.to_3x3().transposed() @ h[2]).normalized(); best = (L, p - d * (.018 if getattr(c_or_objs, "lite", None) else 0), n if n.dot(d) < 0 else -n)
    return best and best[1:]
def bvh(c_or_objs, skip=()):
    dg = bpy.context.evaluated_depsgraph_get(); vs, fs = [], []
    for o in shapes(c_or_objs, skip): e = o.evaluated_get(dg); M = e.matrix_world; k = len(vs); vs += [M @ v.co for v in e.data.vertices]; fs += [[k + i for i in p.vertices] for p in e.data.polygons]
    return BVHTree.FromPolygons(vs, fs) if fs else None
def contact(c, s, other, skip=("slv",)):
    """(gap, depth) in metres between a hand and a body, thing or (character, side): a good touch has gap < .01 and depth < .02"""
    P = points(c, s); b, Q, m = _hand(c, s); mid = palm(c, s)
    if isinstance(other, tuple):                                                    # hand to hand: two convex blocks
        T = points(*other); n = (palm(*other) - mid).normalized(); best = max((min((t - mid).dot(a) for t in T) - max((q - mid).dot(a) for q in P)) for a in [n] + [(V(x) + n * 0).normalized() for x in _axes(c, s) + _axes(*other)] + [-V(x).normalized() for x in _axes(c, s) + _axes(*other)]); return max(0., best), max(0., -best)
    t = bvh(other, skip); g = 9.; d = 0.; dense = P + [a.lerp(b_, f) for a in P[::3] for b_ in P[::5] for f in (.33, .66)]
    for q in dense:
        h = t.find_nearest(q)
        if h[0] is None: continue
        g = min(g, h[3])
        n = 0; o = q
        for _ in range(30):
            r = t.ray_cast(o, V((.31, .87, .38)).normalized())
            if r[0] is None: break
            n += 1; o = r[0] + V((.31, .87, .38)).normalized() * 1e-4
        if n % 2: d = max(d, h[3])
    return (0. if d else g), d
def _axes(c, s): b = _hand(c, s)[0]; M = (c.A.matrix_world @ c.pb[b].matrix).to_3x3(); return [M.col[i].copy() for i in range(3)]
# ---------------------------------------------------------------- two people
def strike(c, s, guard, other, aim, u, lift=0.):
    """fist from `guard` (world point) to the real surface of `other` near `aim`. u 0 = guard, 1 = touching; it can never go in. Below 0 = wound up behind the guard. Returns (miss, contact point)"""
    g, a = V(guard), V(aim); d = (a - g).normalized(); h = surface(other, g, d); q, n = h if h else (a, -d); n = (n * .35 - d * .65).normalized()
    return press(c, s, g, q, n, u, (0, 0, lift)), q
def press(c, s, guard, point, normal, u, arc=(0, 0, 0)):
    """hand from `guard` to a known contact: u 0 = guard, 1 = touching, below 0 = wound up. arc = how far the path bows out (hooks, slaps, waves)"""
    g, q, n = V(guard), V(point), V(normal).normalized()
    if u >= 1: return reach(c, s, q, n, part="knuckles")
    if u <= 0: return reach(c, s, g - (q - g).normalized() * (.16 * -u))
    half = max((p - _hand(c, s)[2]).length for p in _hand(c, s)[1]) * .78                    # the block's own half thickness: the last frame before contact must not already be inside
    return reach(c, s, g.lerp(q + n * (half + .015), sm(u)) + V(arc) * math.sin(math.pi * u), face=n, fw=sm(u), part="knuckles")
def outside(c, s, axis):
    """the point on the outside of a posed hand, on the side axis points to: where another hand, a fist or a thing touches it"""
    n = V(axis).normalized(); m = palm(c, s); return m + n * max((p - m).dot(n) for p in points(c, s))
def skin(c, s, d):
    """how far the middle of a hand block is from its own surface in direction d"""
    b, Q, m = _hand(c, s); d = V(d).normalized(); return min(max(abs((q - m)[i]) for q in Q) / max(1e-6, abs(e.normalized().dot(d))) for i, e in enumerate(_axes(c, s)))
def seen_gap(c, s, lead, ls):
    """the gap (+) or overlap (-) you SEE between two hands, on the line between their middles. contact() says 0 as soon as two tilted blocks share a corner, and that still looks like a gap"""
    d = palm(lead, ls) - palm(c, s); return d.length - skin(c, s, d) - skin(lead, ls, -d)
def fit(miss, near, far, ok=.004, n=9):
    """largest distance at which miss(distance) is still a real touch. Use it to place two people before animating, instead of guessing"""
    for _ in range(n):
        m = (near + far) / 2
        if miss(m) <= ok: near = m
        else: far = m
    return near
def meet(a, sa, b, sb, point, axis, wa=1., wb=1.):
    """two hands flat against each other at `point`: high five, handshake, fist bump, holding hands. axis points from a to b. Returns both misses. Check the result with seen_gap"""
    n = V(axis).normalized(); q = V(point); ma = 0.
    for _ in range(4): ma = reach(a, sa, q, None, 1., tries=3, face=n); q = V(point) - n * (skin(a, sa, n) - .001)
    ma = reach(a, sa, q, None, wa, face=n, fw=wa); return ma, follow(b, sb, a, sa, n, wb)
def follow(c, s, lead, ls, axis, w=1., part=None):
    """c's hand stays on the outside of lead's hand (already posed), on the side axis points to: being pulled up, led, held back"""
    n = V(axis).normalized(); m = palm(lead, ls); q = m + n * .15; far = 0.
    for _ in range(4): far = reach(c, s, q, None, 1., tries=4, face=n, fw=w, part=part); q = m + n * (skin(lead, ls, n) + skin(c, s, -n) + .006)      # the fist rolls while it is held: measure to its surface on this line every time, so the hand neither gaps nor jumps from side to side
    return reach(c, s, q, None, w, face=n, fw=w, part=part)
def look_at(c, point, w=1., yaw=55, pitch=32, add=(0, 0, 0)):
    """turn the head to a point, whatever the body does. Moves only the head: turn the chest too for anything past 50 degrees"""
    upd(); B = c.A.matrix_world @ c.pb["neck"].matrix @ c.rest["neck"].inverted(); e = c.rest["head"].translation + V((0, 0, .2 * c.k)); d = (B.inverted() @ V(point)) - e; z = math.degrees(math.atan2(d.x, -d.y)); x = math.degrees(math.atan2(-d.z, math.hypot(d.x, d.y))); c.rot("head", max(-pitch, min(pitch, x)) * w + add[0], add[1], max(-yaw, min(yaw, z)) * w + add[2])
# ---------------------------------------------------------------- things
def two_hands(c, M, width, y=0., z=0., w=1., sides="RL"):
    """both hands flat on the left and right faces of a box. M = the box's matrix, its x axis pointing to the character's left. THE BOX LEADS, the hands follow: it can never slip or shake. Returns the worst miss"""
    x = M.to_3x3().col[0].normalized(); return max(reach(c, s, M @ V((e * width / 2, y, z)), x * e, w, part="inside") for s, e in (("R", -1), ("L", 1)) if s in sides)
def in_hand(c, s, off):
    """matrix for a thing held in one hand (cup, stick, phone): off = its matrix relative to the hand, taken once with grab()"""
    upd(); return c.A.matrix_world @ c.pb[_hand(c, s)[0]].matrix @ off
def grab(c, s, M): upd(); return (c.A.matrix_world @ c.pb[_hand(c, s)[0]].matrix).inverted() @ M
def blend(A, B, u):
    """a thing passing from one carrier's matrix to the other's: handovers, putting down, picking up"""
    u = sm(u); r = A.to_quaternion().slerp(B.to_quaternion(), u).to_matrix().to_4x4(); r.translation = A.translation.lerp(B.translation, u); return r
def toss(p0, p1, t0, t1, t, g=9.81):
    """where a thrown thing is: a true arc that leaves p0 at t0 and is in the hands at p1 at t1"""
    T = t1 - t0; u = max(0., min(T, t - t0)); p0, p1 = V(p0), V(p1); v = (p1 - p0) / T + V((0, 0, g * T / 2)); return p0 + v * u - V((0, 0, g * u * u / 2))
def drop(z0, z1, t0, t, g=9.81, bounce=.28):
    """height of a dropped thing with two small bounces"""
    x = t - t0
    if x <= 0: return z0
    T = math.sqrt(2 * (z0 - z1) / g); v = g * T
    if x < T: return z0 - g * x * x / 2
    x -= T
    for _ in range(2):
        v *= bounce; D = 2 * v / g
        if x < D: return z1 + v * x - g * x * x / 2
        x -= D
    return z1
# ---------------------------------------------------------------- feet that step, for any moving body
class Steps:
    """plants the feet and steps only when the body has left them behind: no sliding while circling, being pushed or charging.
    pos(t) = where the body is (x, y, z), yaw(t) = degrees, stance = {side: (sideways, forward)} in metres. Then every frame: steps.put(c, t)"""
    def __init__(s, pos, yaw, t0, t1, stance, thr=.10, dur=.17, lift=.06, dt=1 / 48, off=()):
        s.L = {q: [] for q in "RL"}; s.off = off
        def want(q, t): p, a = V(pos(t)), math.radians(yaw(t)); x, f = stance(t)[q] if callable(stance) else stance[q]; return p + V((x * math.cos(a) + f * math.sin(a), x * math.sin(a) - f * math.cos(a), 0)), yaw(t)
        P = {q: want(q, t0) for q in "RL"}; busy = {q: t0 - 1 for q in "RL"}; s.P0 = dict(P); t = t0
        while t < t1:
            e = {q: (want(q, t + .06)[0] - P[q][0]).length + abs(want(q, t)[1] - P[q][1]) * .004 for q in "RL"}; v = (V(pos(t + .02)) - V(pos(t - .02))).length / .04; d = dur / (1 + v * .28); q = max(e, key=e.get); o = "L" if q == "R" else "R"
            if t >= busy[q] and e[q] > thr and t >= busy[o] - (d * .35 if v > 1.4 else 0): n = want(q, t + d + min(.12, d * .5)); s.L[q].append((t, t + d, P[q], n, lift * (1 + min(1.5, v * .5)))); P[q] = n; busy[q] = t + d
            t += dt
    def at(s, q, t):
        now = s.P0[q]; h = 0.
        for a, b, p, n, l in s.L[q]:
            if t < a: break
            if t < b: u = sm((t - a) / (b - a)); return p[0].lerp(n[0], u) + V((0, 0, l * math.sin(math.pi * u))), p[1] + (n[1] - p[1]) * u, l * math.sin(math.pi * u)
            now = n
        return now[0], now[1], 0.
    def put(s, c, t, sides="RL"):
        """after the hips are posed. Returns how far a foot misses (legs too short: lower the hips or shorten the stance)"""
        upd(); base = math.degrees(c.A.rotation_euler.z); m = 0.                # upd first: right after place() the feet would go to where the body WAS
        for q in sides: p, y, h = s.at(q, t); c.to("ik_foot." + q, p + V((0, 0, c.rest["ik_foot." + q].translation.z))); c.rot("ik_foot." + q, 28 * h / .1 if h else 0, 0, y - base)
        upd(); return max((c.A.matrix_world @ c.pb["foot." + q].head - (c.A.matrix_world @ c.pb["ik_foot." + q].head)).length for q in sides)
# ---------------------------------------------------------------- long things: rifle, blaster, bow, spear, broom, guitar, umbrella
# Build the thing with its GRIP at the origin, the front end (muzzle, blade, tip) along -Y and its top along +Z: the same way the characters face.
# hold: where the grip sits on the standing chest (x to the character's left, -y forward, z up, for a character with shoulders at z 1.2) and where the front points there.
HOLDS = {
 "aim":   ((-.07, -.35, 1.10), (0, -1, 0)),            # at the shoulder, eyes along the barrel
 "ready": ((-.05, -.43, 1.02), (.62, -.55, .56)),       # running: across the chest, front end up and to the left. It never points at a friend or swings about
 "low":   ((-.04, -.38, 1.03), (.30, -.86, -.40)),     # walking, careful: front end down
}
def hold_matrix(c, how="ready", target=None, sway=1., kick=0.):
    """world matrix for the thing. The chest gives the place, but `target` (a world point) gives the direction: running, breathing and arm swing cannot turn it away"""
    if not isinstance(how, str):                                                # (hold A, hold B, 0..1): on the way from one hold to the other
        a, b, u = how; return blend(hold_matrix(c, a, target if a == "aim" else None, sway, kick), hold_matrix(c, b, target if b == "aim" else None, sway, kick), u)
    p, d = HOLDS[how]; upd(); C = c.A.matrix_world @ c.pb["chest"].matrix @ c.rest["chest"].inverted(); A = c.A.matrix_world; k = c.k / .76; g = C @ V(p); R = A.to_3x3().normalized(); soft = C.to_3x3().normalized()
    d = (V(target) - g).normalized() if target is not None else (R @ V(d)).normalized().lerp((soft @ V(d)).normalized(), .35 * sway).normalized()      # only a third of the body's wobble reaches it: arms soak up the rest
    g = g + V((0, 0, .010 * kick)) - d * .05 * kick; d = (d + V((0, 0, .16 * kick))).normalized(); y = -d; x = y.cross(V((0, 0, 1))).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = g; return M
BLADE = {"aim": -42, "ready": -12, "low": -20}      # degrees the chest turns so the short left arm reaches the front: add it to the chest BEFORE look_at and hold (that is also how people really aim)
def turn_to(c, target, most=50):
    """degrees the chest must turn so a two-handed aim is possible at all. More than `most`: turn the feet too"""
    d = c.A.matrix_world.inverted() @ V(target); a = math.degrees(math.atan2(d.x, -d.y)); return max(-most, min(most, a)), abs(a) > most
def hold(c, thing, how="ready", target=None, fore=(0, -.25, .05), grip=(0, 0, 0), sway=1., kick=0., w=1., sides="RL", tip=.035):
    """a long thing in both hands. THE THING LEADS and both hands go to it. Never parent it to a hand: the hand swings while running and so does the barrel, backwards half of the time.
    Call it after the whole body is posed. fore = where the front hand takes it. kick 0..1 = recoil. tip = held near the end of the fist, so a wide sleeve stays off it. sides="R" = one-handed. Returns the worst miss: if it is large, bring `fore` closer"""
    M = hold_matrix(c, how, target, sway, kick)
    for _ in range(3):                                                          # short arms: the thing comes to the hands before the hands stretch
        thing.matrix_world = M; upd(); d = M.to_3x3().col[1].normalized(); m = []
        for s, p in (("R", grip), ("L", fore)):
            if s in sides: e = -1 if s == "R" else 1; q = (palm(c, s) - c.A.matrix_world @ c.pb["fore." + s].head).normalized(); m.append(reach(c, s, M @ (V(p) + V((e * .03, 0, 0))) - q * tip, None, w, face=M.to_3x3().col[0].normalized() * e, fw=.85, tries=5, part="inside"))      # a named side of the hand, or it flips over from frame to frame
        if max(m) < .008: break
        M.translation += (V(c.A.matrix_world @ c.pb["chest"].matrix.translation) - M.translation).normalized() * min(.04, max(m))
    return max(m)
def points_at(thing, target):
    """degrees between where it points and where it should: put this in the check, a wrong barrel is easy to miss in stills"""
    d = -thing.matrix_world.to_3x3().col[1].normalized(); return math.degrees(d.angle((V(target) - thing.matrix_world.translation).normalized()))
