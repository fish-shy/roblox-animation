"""Knees and ankles for the stiff-legged long-form cast (Boom, Dad). Mom and Wren already have them: add() leaves those alone.
    import lib, knees; C = lib.load(("Boom",)); lib.tidy(); c = knees.add(C["Boom"])
Nothing is saved: cast.blend stays as it is. Same names as Mom's rig: thigh > shin (knee) > foot (ankle), ik_foot, pole_leg.
Planted (default): lower the hips or move ik_foot, and the knee bends by itself. Free leg: knees.free(c, "R", hip, knee, ankle) in degrees."""
import bpy, bmesh, math
from mathutils import Vector as V
def sm(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)
def straight(c, width=.93):
    """Rectangular trousers, the same width from hip to ankle. lib.tidy squeezes the top of Boom's legs to 66%, and a short jacket shows that as a cone (the user: "Dont like this cone"). Load time; add() calls it. Safe to call twice"""
    n = 0
    for o in c.objs:
        if o.type != "MESH" or "_bleg" not in o.name or not o.data.get("slim") or o.data.get("straight"): continue
        me = o.data; me["straight"] = 1; vs = me.vertices; zs = [v.co.z for v in vs]; lo, hi = min(zs), max(zs); cx = sum(v.co.x for v in vs) / len(vs); cy = sum(v.co.y for v in vs) / len(vs); n += 1
        for v in vs: f = width / (.66 if v.co.z > lo + (hi - lo) * .6 else 1); v.co.x = cx + (v.co.x - cx) * f; v.co.y = cy + (v.co.y - cy) * f
        me.update()
    return n
def _square(c, o, sd, kz, half):
    """the front of the knee grows into a square corner as it bends (a round bend turns thick block legs into stumps). A driven shape key, so it works with planted and free legs"""
    M = c.A.matrix_world.inverted() @ o.matrix_world; Mi = M.inverted(); P = [M @ v.co for v in o.data.vertices]; cy = (min(q.y for q in P) + max(q.y for q in P)) / 2; cx = (min(q.x for q in P) + max(q.x for q in P)) / 2
    for q, v in zip(P, o.data.vertices):                                       # thigh 3 mm inside the shin: where they fold over each other the sides are not in one plane (that renders black)
        q.x -= math.copysign(.003, q.x - cx) * sm((q.z - kz + half) / (2 * half)); v.co = Mi @ q
    if not o.data.shape_keys: o.shape_key_add(name="Basis", from_mix=False)
    key = o.shape_key_add(name="knee." + sd, from_mix=False); n = 0; dq = any(m.type == "ARMATURE" and m.use_deform_preserve_volume for m in o.modifiers)
    for i, q in enumerate(P):
        u = sm((q.z - kz + half) / (2 * half)); m = min(u, 1 - u)                 # u = share of the thigh; how far the skinned point falls short of a square corner (1 = the most, in the middle)
        if m > 0 and q.y < cy: key.data[i].co = Mi @ V((q.x, q.y + (q.y - cy) * ((1 / math.cos(m * math.pi / 2) - 1) / (2 ** .5 - 1) if dq else m / (1 - m)), q.z)); n += 1
    for f in o.data.polygons:
        if abs(f.normal.x) > .7 and any(abs(P[i].z - kz) < half for i in f.vertices): f.use_smooth = False      # the folded sides stay flat, not black
    for e in o.data.edges:
        if all(abs(P[i].z - kz) < 1e-4 for i in e.vertices): e.use_edge_sharp = True
    key.slider_max = 3.; d = key.driver_add("value").driver; d.type = "SCRIPTED"; x = d.variables.new(); x.name = "a"; x.type = "ROTATION_DIFF"
    for g, b in zip(x.targets, ("thigh.", "shin.")): g.id = c.A; g.bone_target = b + sd
    d.expression = "1 / cos(min(a, 1.9) / 2) - 1" if dq else "min(tan(a / 2) ** 2, 1.4)"; return n
def add(c, hang=.78, slim=.1, width=.93, soft=.085, square=None):
    """hang = how much coat tails follow the thigh: 1 = stand up like a hoop when he sits, .78 = lie on his legs. slim = narrower thighs, only inside a long coat, so they do not come through it. width = trousers against the shoes. soft = how round the knee is: .085 for walking and running, .03 = a crisp block knee for sitting square = square knees; None = yes, unless a long coat hangs over them"""
    A, k = c.A, c.k; pb = A.pose.bones
    if width: straight(c, width)
    if "shin.R" in pb: return c
    c.reset(); ad = A.data; hip = {s: ad.bones["thigh." + s].head_local.copy() for s in "RL"}; fl = min(ad.bones["thigh." + s].tail_local.z for s in "RL") - .02 * k; az = fl + .09 * k; kz = {s: az + (hip[s].z - az) * .47 for s in "RL"}
    for s in "RL":
        for z in list(pb["thigh." + s].constraints): pb["thigh." + s].constraints.remove(z)
    bpy.context.view_layer.objects.active = A; A.hide_set(False); bpy.ops.object.mode_set(mode="EDIT"); eb = ad.edit_bones
    def bone(n, a, b, par, con=False, deform=True): e = eb.new(n); e.head, e.tail, e.use_deform, e.roll = a, b, deform, 0; e.parent = eb[par]; e.use_connect = con
    for s in "RL":
        t = "." + s; h = hip[s]; kk = V((h.x, h.y - .012 * k, kz[s])); an = V((h.x, h.y, az)); eb["thigh" + t].tail = kk; eb["thigh" + t].roll = 0
        bone("shin" + t, kk, an, "thigh" + t, True); bone("foot" + t, an, an + V((0, -.12 * k, 0)), "shin" + t); bone("pole_leg" + t, kk + V((0, -.6 * k, 0)), kk + V((0, -.7 * k, 0)), "root", False, False); eb["ik_foot" + t].head = an; eb["ik_foot" + t].tail = an + V((0, -.15 * k, 0))
    bpy.ops.object.mode_set(mode="OBJECT"); pb = A.pose.bones; c.pb = pb
    for s in "RL":
        t = "." + s
        for b in ("shin", "foot", "pole_leg"): pb[b + t].rotation_mode = "XYZ"
        z = pb["shin" + t].constraints.new("IK"); z.name = "IK"; z.target = A; z.subtarget = "ik_foot" + t; z.chain_count = 2; z.use_stretch = True; z.pole_target = A; z.pole_subtarget = "pole_leg" + t; pb["thigh" + t].ik_stretch = pb["shin" + t].ik_stretch = .02
        q = pb["foot" + t].constraints.new("COPY_ROTATION"); q.name = "FLAT"; q.target = A; q.subtarget = "ik_foot" + t
        def err(a): z.pole_angle = math.radians(a); bpy.context.view_layer.update(); return sum((pb[b + t].matrix.translation - ad.bones[b + t].matrix_local.translation).length + (pb[b + t].matrix.to_3x3().col[0] - ad.bones[b + t].matrix_local.to_3x3().col[0]).length for b in ("thigh", "shin"))
        a = min(range(-180, 180, 5), key=err); a = min((a + d / 4 for d in range(-24, 25)), key=err); err(a)
    legs, tails = [], []
    # cloth and skin: rings of points where it bends, then thigh > shin over the knee and shin > foot at the ankle
    for o in c.objs:
        if o.type != "MESH": continue
        M = A.matrix_world.inverted() @ o.matrix_world; Mi = M.inverted()
        for s in "RL":
            g = o.vertex_groups.get("thigh." + s)
            if not g: continue
            on = lambda v: next((q.weight for q in v.groups if q.group == g.index), 0.)
            zs = [(M @ v.co).z for v in o.data.vertices if on(v) > .5]
            if not zs and not any(on(v) > 0 for v in o.data.vertices): continue
            if not zs or min(zs) > kz[s] - .05 * k:                                # coat tails and hems: lie on the leg
                H = o.vertex_groups.get("hips") or o.vertex_groups.new(name="hips")
                for v in o.data.vertices:
                    w = on(v)
                    if w > 0: g.add([v.index], w * hang, "REPLACE"); H.add([v.index], w * (1 - hang), "ADD")
                if o not in tails and min((M @ v.co).z for v in o.data.vertices) < hip[s].z - .12 * k: tails.append(o)
                continue
            shoe = max(zs) < fl + .17 * k; half = soft * k
            if not shoe:
                legs.append((o, s))
                bm = bmesh.new(); bm.from_mesh(o.data)
                for z in [kz[s] + half * i / 5 for i in range(-5, 6)] + [az + k * q for q in (.075, .09, .105, .12)]: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Mi @ V((0, 0, z)), plane_no=(M.to_3x3().transposed() @ V((0, 0, 1))).normalized(), dist=1e-5)
                bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(30))
            G = {b: o.vertex_groups.get(b + "." + s) or o.vertex_groups.new(name=b + "." + s) for b in ("shin", "foot")}
            for v in o.data.vertices:
                w = on(v)
                if w <= 0: continue
                z = (M @ v.co).z; up = sm((z - kz[s] + half) / (2 * half)); f = 1. if shoe else 1 - sm((z - az - .06 * k) / (.06 * k)); g.add([v.index], w * up, "REPLACE"); G["shin"].add([v.index], w * (1 - up) * (1 - f), "REPLACE"); G["foot"].add([v.index], w * (1 - up) * f, "REPLACE")
    def wide(o): x = [(A.matrix_world.inverted() @ o.matrix_world @ v.co).x for v in o.data.vertices]; return max(x) - min(x) > .5 * k
    tails = [o for o in tails if not o.hide_render and wide(o)]                     # a bag at the hip is not a coat
    if tails:                                                                      # under a long coat: slim the thigh above the knee, so the cloth has room
        for o, sd in legs:
            M = A.matrix_world.inverted() @ o.matrix_world; Mi = M.inverted(); P = [M @ v.co for v in o.data.vertices]; cx, cy = (min(q.x for q in P) + max(q.x for q in P)) / 2, (min(q.y for q in P) + max(q.y for q in P)) / 2
            for v, q in zip(o.data.vertices, P): u = sm((q.z - kz[sd] - .01 * k) / (.11 * k)); f = 1 - slim * u; v.co = Mi @ V((cx * (1 + .14 * u) + (q.x - cx) * (1 - 1.55 * slim * u), cy + (q.y - cy) * f, q.z))
            o.data.update()
    if square or (square is None and not tails):
        for o, sd in legs:
            if "_bleg" in o.name: _square(c, o, sd, kz[sd], half)
    A["knees"] = True; c.rest = {b.name: b.matrix_local.copy() for b in ad.bones}; bpy.context.view_layer.update(); return c
def plant(c, s, w=1.):
    """1 = the foot stays where ik_foot is and the knee finds its own angle, 0 = the leg is free"""
    c.pb["shin." + s].constraints["IK"].influence = w; c.pb["foot." + s].constraints["FLAT"].influence = w
def free(c, s, hip, knee=0., ankle=0., out=0.):
    """hip + = thigh swings forward, knee + = bends (0-110), ankle + = toes up"""
    plant(c, s, 0.); c.rot("thigh." + s, -hip, 0, out); c.rot("shin." + s, max(0., min(115., knee))); c.rot("foot." + s, -ankle)
def rest_on_floor(c, floor=0., tries=4, only_up=False):
    """raise or lower the hips until the lowest point of the body touches the floor (kneeling, sitting on the ground, landing). only_up: just never go through the floor (falling). Call last"""
    M = c.A.matrix_world; b = c.pb["hips"]; r = c.rest["hips"].to_3x3()
    for _ in range(tries):
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); z = 9.
        for o in c.objs:
            if o.type == "MESH" and not o.hide_render: e = o.evaluated_get(dg); m = e.matrix_world; z = min([z] + [(m @ v.co).z for v in e.data.vertices])
        if abs(z - floor) < .001 or only_up and z >= floor: break
        c.move("hips", r @ b.location + V((0, 0, floor - z)))
    bpy.context.view_layer.update(); return z - floor
def bend(c, s):
    """the knee's angle now, in degrees"""
    a, b = c.pb["thigh." + s], c.pb["shin." + s]; return math.degrees((a.tail - a.head).angle(b.tail - b.head))
def ankles(c, soft=.05):
    """boots that were fixed to the shin (Wren): everything below the ankle joint follows the foot, so the sole stays flat when the knee bends. Load time only"""
    n = 0
    for o in c.objs:
        if o.type != "MESH": continue
        M = c.A.matrix_world.inverted() @ o.matrix_world
        for s in "RL":
            g = o.vertex_groups.get("shin." + s)
            if not g: continue
            z0 = c.rest["foot." + s].translation.z; f = o.vertex_groups.get("foot." + s) or o.vertex_groups.new(name="foot." + s)
            for v in o.data.vertices:
                w = next((q.weight for q in v.groups if q.group == g.index), 0)
                u = max(0., min(1., (z0 + soft * c.k - (M @ v.co).z) / (soft * c.k)))
                if w and u: u = u * u * (3 - 2 * u); g.add([v.index], w * (1 - u), "REPLACE"); f.add([v.index], w * u, "ADD"); n += 1
    return n
