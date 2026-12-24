"""Motion maths taken from the two reference films (long-form film.py/lib.py and Big Scared clips16/kit16/build16).
Pure Python except Cam, so it can be tested without Blender. Times t are seconds unless a name says frame.
Import: sys.path.insert(0, r"C:\\Users\\ASUS\\.claude\\skills\\roblox-animation\\scripts"); import motion as M"""
import math, random, zlib

# ---------------------------------------------------------------- curves
def sm(u):
    """smoothstep, the default ease for everything a body or camera does"""
    u = max(0., min(1., u)); return u * u * (3 - 2 * u)
def _mix(a, b, w): return tuple(p + (q - p) * w for p, q in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * w
def keys(t, *kv):
    """smooth curve through (time, value) points; numbers or tuples. The workhorse: one line per joint per shot"""
    if t <= kv[0][0]: return kv[0][1]
    for (a, x), (b, y) in zip(kv, kv[1:]):
        if t < b: return _mix(x, y, sm((t - a) / (b - a)))
    return kv[-1][1]
def hit(t, t0, up=.10, down=.55):
    """a blow or a tug: up in 0.1 s, then a damped wobble. Multiply by an angle or a distance"""
    x = t - t0
    if x < 0: return 0.
    if x < up: return sm(x / up)
    x -= up; return math.exp(-x / down * 2.2) * math.cos(x * 7.5) * .8 + .2 * math.exp(-x / down)
def act(t, t0, antic=.14, strike=.17, settle=.27, over=.14):
    """0 -> 1 with the three beats: pulls back to -0.12, overshoots to 1+over, settles on 1"""
    return keys(t, (t0, 0.), (t0 + antic, -.12), (t0 + antic + strike, 1 + over), (t0 + antic + strike + settle, 1.))
def pop(u, k0=0., k1=1.):
    """springy size change, u 0..1 (growth jump, thing appearing)"""
    return k1 if u >= 1 else k0 if u <= 0 else k0 + (k1 - k0) * (1 - math.exp(-6 * u) * math.cos(10 * u))
def hitstop(f, hit_f, hold, slow=.06):
    """clip frame to show at local frame f: time almost stops for `hold` frames on contact, then goes on. 3-6 jab, 6-9 big hit"""
    return f if f <= hit_f else hit_f + (f - hit_f) * slow if f <= hit_f + hold else f - hold * (1 - slow)

# ---------------------------------------------------------------- never dead
def _h(i, s): return random.Random(i * 7919 + int(s * 1000) * 104729).uniform(-1, 1)
def n1(t, s=0.):
    """smooth noise, -1..1"""
    i = math.floor(t); return _h(i, s) + (_h(i + 1, s) - _h(i, s)) * sm(t - i)
def seed(name): return zlib.crc32(name.encode()) % 40
def idle(t, name="", a=1.):
    """always running, under every pose. Degrees; bob/sway are metres on a 1.6 m body. Add these to the pose, never replace it"""
    s = seed(name); br = math.sin(t * 1.9 + s)
    return dict(sway=.012 * a * n1(t * .35, s), bob=-.012 * a + .003 * a * br, chest_nod=.9 * a * br, chest_turn=1.6 * a * n1(t * .3, s + 4),
                head_nod=2.2 * a * n1(t * .5, s + 1), head_tilt=2.2 * a * n1(t * .42, s + 2), head_turn=4 * a * n1(t * .33, s + 3))
def blinking(t, name=""):
    """True while the eyes are shut: about every 3 s, 0.13 s long, different for each character"""
    g = seed(name) / 13.; k = math.floor((t + g) / 3.1); u = t + g - k * 3.1 - random.Random(k * 31 + seed(name)).uniform(.2, 2.6); return 0 <= u < .13

# ---------------------------------------------------------------- walking: driven by distance, so feet cannot slide
def walk(dist, stride=.62, arms=26., run=0., lean=3.):
    """dist = metres travelled. Returns offsets for one pose: feet {"R": (forward, up)}, hips, chest, arms in degrees.
    Move the root by `dist` along the facing direction and nothing else. run 0..1. Ease `dist` itself to start and stop."""
    ph = dist / (2 * stride); u = ph * math.tau; duty = .5 - .08 * (run > 0); F = {}
    for s, o in (("R", 0.), ("L", .5)):
        q = (ph + o) % 1; half = stride * duty / .5
        if q < duty: F[s] = (half * (.5 - q / duty), 0.)
        else: w = (q - duty) / (1 - duty); F[s] = (half * (sm(w) - .5), (.085 + .07 * run) * math.sin(w * math.pi))
    sw = arms * (1 + .7 * run); bob = .5 + .5 * math.cos(2 * u + .35)
    return dict(feet=F, hips_side=.018 * math.sin(u), hips_up=-.045 * bob + .05 * run * (1 - bob), hips_nod=lean * .4 + 5 * run, hips_tilt=2.2 * math.sin(u), hips_turn=-6 * math.cos(u),
                chest_nod=lean * .6 + 6 * run, chest_tilt=-1.6 * math.sin(u), chest_turn=9 * math.cos(u), head_nod=-lean * .5 - 7 * run + 1.5 * math.cos(2 * u + .9), head_turn=-3 * math.cos(u),
                armR=-sw * math.cos(u) + 6, armL=sw * math.cos(u) + 6, elbowR=10 + 30 * run + 8 * max(0, -math.cos(u)), elbowL=10 + 30 * run + 8 * max(0, math.cos(u)))

def go(c, pos, yaw, dist, stride=.62, run=0., fade=1., arms="RL", wide=.10, lean=3., drop=0., body=None, chest=(0, 0, 0), swing=1.):
    """the whole walking or running body for one frame: places the character, hips, chest, head, feet (with heels and toes) and free arms.
    pos, yaw = where the root is now, dist = metres travelled so far. fade 0..1 = how much it is still moving (ease it to 0 as it stops).
    swing = how far they swing: .65 for a girl with long hair down, or her elbows go through it.
    arms = the sides that swing. Both hands on a rifle, a box or a baby: arms="", then interact.hold / two_hands. Then the chest turns less too, or the thing would swing with it.
    body = the body module when the character has body.add (toes, shoulders). Returns how far the worst foot misses: more than .02 = lower `drop` or shorten the stride"""
    import bpy
    from mathutils import Vector as V
    w = walk(dist, stride, 26. if run < .5 else 30., run, lean); a = math.radians(yaw); f = V((math.sin(a), -math.cos(a), 0)); sd = V((math.cos(a), math.sin(a), 0)); q = fade * (.45 if not arms else 1.); c.place(pos, yaw); bpy.context.view_layer.update(); k = c.k / .76      # without this update the feet go to where the body WAS
    c.move("hips", (-w["hips_side"] * fade * k, -.02 * run * fade, (w["hips_up"] * fade - drop) * k)); c.rot("hips", w["hips_nod"] * fade, -w["hips_tilt"] * fade, -w["hips_turn"] * fade)
    c.rot("chest", w["chest_nod"] * fade + chest[0], -w["chest_tilt"] * q + chest[1], -w["chest_turn"] * q + chest[2]); c.rot("head", w["head_nod"] * fade, 0, -w["head_turn"] * q)
    for s, e, o in (("R", -1, 0.), ("L", 1, .5)):
        fw, up = w["feet"][s]; duty = .5 - .08 * (run > 0); u = (dist / (2 * stride) + o) % 1; tilt = 0.; toe = 0.
        if u < duty: toe = 38 * sm((u / duty - .62) / .38) * fade; tilt = -10 * (1 - sm(u / duty / .16)) * fade      # heel lands first, toes leave last
        else: x = (u - duty) / (1 - duty); tilt = (38 * (1 - sm(x / .75)) + 30 * run * math.sin(math.pi * min(1, x * 1.3)) - 10 * sm((x - .7) / .3)) * fade
        p = V(pos) + f * fw * fade + sd * e * wide * k; b = "ik_foot." + s; c.to(b, p + V((0, 0, c.rest[b].translation.z + up * fade * k + .05 * max(0, tilt) / 38 * k + .012 * max(0, -tilt) / 10 * k))); c.rot(b, tilt, 0, 0)
        if toe and body: body.roll(c, s, toe)
        if s in arms: c.rot("arm." + s, -w["arm" + s] * fade * swing, 0, 0); c.rot("fore." + s, -(w["elbow" + s] + 42 * run) * fade, 0, 0)
    bpy.context.view_layer.update(); return max((c.A.matrix_world @ c.pb["foot." + s].head - c.A.matrix_world @ c.pb["ik_foot." + s].head).length for s in "RL")

# ---------------------------------------------------------------- talking: from the recorded words [(word, start, end)]
def syllables(w):
    w = w.lower().rstrip(".,?!\"'"); n = sum(1 for i, c in enumerate(w) if c in "aeiouy" and (i == 0 or w[i - 1] not in "aeiouy")); return max(1, n - (w.endswith("e") and len(w) > 3))
def mouth_open(words, t):
    """one flap per syllable; swap between an open and a closed mouth picture that both fit the feeling"""
    for w, a, b in words:
        if a <= t < b: return (t - a) / max(.06, b - a) * syllables(w) % 1 < .72
    return False
def word_at(words, w, n=0):
    """when a word is said: hang every gesture, look and cut on this, never on a typed-in second"""
    L = [a for x, a, b in words if x.lower().strip(".,?!\"'") == w.lower()]
    if len(L) <= n: raise KeyError("no word %r (%d) in %s" % (w, n, [x[0] for x in words]))
    return L[n]

# ---------------------------------------------------------------- camera
def shake_at(f, events):
    """events [(frame, strength, length in frames)]: strength 0.5 step, 1 punch, 1.6-1.9 big hit, 2.6 a giant falls"""
    return sum(a * math.exp(-(f - g) / (d * .45)) for g, a, d in events if g <= f < g + d * 2)
def cam(sc, name, f0, f1, a, b, lens, focus=None, fstop=4., shakes=(), fps=24, drift=.0014, ease=sm, roll=0., marker=True):
    """Keyed camera from a=(position, target) to b=(position, target): eased move + hand-held drift + shake, focus pulled every frame.
    lens: number or (start, end). focus: a point, or None = the target. Nothing in either film is on a locked tripod."""
    import bpy
    from mathutils import Vector as V, Euler
    cd = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, cd); sc.collection.objects.link(o); cd.clip_start, cd.clip_end = .03, 6000; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; o.rotation_mode = "QUATERNION"; pr = None; rd = random.Random(f0)
    for f in range(f0, f1 + 1):
        u = ease((f - f0) / max(1, f1 - f0)); p, q = V(a[0]).lerp(V(b[0]), u), V(a[1]).lerp(V(b[1]), u); D = (q - p).length; t = f / fps; s = shake_at(f, shakes)
        q = q + V((math.sin(t * 3.3), math.cos(t * 2.7), math.sin(t * 4.2 + 1))) * D * drift + V([rd.uniform(-1, 1) for _ in range(3)]) * s * D * .012
        r = (q - p).to_track_quat("-Z", "Y") @ Euler((0, 0, math.radians(roll))).to_quaternion()
        if pr and pr.dot(r) < 0: r.negate()
        pr = r; o.location, o.rotation_quaternion = p, r; cd.lens = lens if not isinstance(lens, tuple) else lens[0] + (lens[1] - lens[0]) * u; cd.dof.focus_distance = (V(focus) - p).length if focus is not None else D
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f)
    if marker: m = sc.timeline_markers.new(name, frame=f0); m.camera = o
    return o

def in_frame(sc, o, points, top=.04):
    """points = head top (with hair), hands, feet that must be seen. Returns the ones cut off or too close to the top edge: [(index, x, y)], x and y 0..1. Run it at the first, middle and last frame of a shot"""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view as wv
    from mathutils import Vector as V
    bpy.context.view_layer.update(); Q = [wv(sc, o, V(p)) for p in points]; return [(i, round(q.x, 2), round(q.y, 2)) for i, q in enumerate(Q) if q.z <= 0 or not (.01 < q.x < .99 and .0 < q.y < 1 - top)]

if __name__ == "__main__":                                        # self-test: python -I motion.py
    st = .62; worst = 0                                           # planted foot must not move in the world while the body does
    for s in "RL":
        last = None
        for i in range(2000):
            d = i * .002; x, z = walk(d, st)["feet"][s]; w = d + x
            if z == 0 and last is not None and last[1] == 0: worst = max(worst, abs(w - last[0]))
            last = (w, z)
    v = [act(i / 100, .1) for i in range(100)]; print("foot slide per step %.5f m" % worst, "| act min %.2f max %.2f end %.2f" % (min(v), max(v), v[-1]), "| hit-stop", [round(hitstop(f, 9, 6), 1) for f in (8, 9, 12, 15, 16)], "| syllables", [syllables(w) for w in ("Boom", "string", "sister", "everybody", "scared")])
    print("blinks in 30 s:", sum(blinking(i / 100, "Boom") and not blinking((i - 1) / 100, "Boom") for i in range(3000))); assert worst < 1e-6 and v[-1] == 1 and min(v) < -.1 and max(v) > 1.1; print("OK")
