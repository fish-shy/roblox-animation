"""Poses the long-form Boom by turning the hinges of his skeleton, renders each pose and writes where every hinge is on the picture.
blender -t 5 -b --factory-startup -P hinge_render.py -- <out folder> 0,1,2   then: python -I hinge_sheet.py <out folder> <picture.jpg>
A pose is {bone: (x, y, z)} in degrees about the character's axes: x + = lean forward (arms: - swings them forward), y = tilt, z = turn.
"move" = metres the hips move, "free" = {side: (hip, knee, ankle)} for a leg off the ground, else the feet stay planted and the knees follow."""
import sys, os, json, bpy, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, r"C:\Users\ASUS\RobloxShorts\story_string\anim"]
import look, lib, knees, touch_check as TC
from mathutils import Vector as V, Quaternion as Q, Matrix
from bpy_extras.object_utils import world_to_camera_view as wv
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; W, H = 560, 720
REST = {"arm.R": (0, 8, 0), "arm.L": (0, -8, 0)}
POSES = [
 ("The hinges", {}),
 ("Shoulder", {"arm.R": (-80, 8, 0)}),
 ("Elbow", {"arm.R": (-25, 8, 0), "fore.R": (-75, 0, 0)}),
 ("Waist", {"chest": (24, 0, 0)}),
 ("Neck", {"head": (20, 0, -22)}),
 ("Leg", {"free": {"R": (42, 0, 0)}}),
 ("Knee", {"free": {"R": (42, 78, 0)}}),
 ("1  Stand", {"chest": (3, 0, 0), "arm.R": (-8, 8, 0), "fore.R": (-14, 0, 0), "arm.L": (-8, -8, 0), "fore.L": (-14, 0, 0)}),
 ("2  Pull back", {"move": (0, .05, -.07), "hips": (2, 0, -12), "chest": (-4, 0, -26), "head": (4, 0, 32), "arm.R": (34, 14, 0), "fore.R": (-88, 0, 0), "arm.L": (-58, -8, 0), "fore.L": (-48, 0, 0)}),
 ("3  Halfway", {"move": (0, -.01, -.06), "hips": (4, 0, 4), "chest": (6, 0, 4), "head": (-4, 0, -6), "arm.R": (-30, 12, 0), "fore.R": (-70, 0, 0), "arm.L": (-36, -10, 0), "fore.L": (-62, 0, 0)}),
 ("4  Hit", {"move": (0, -.07, -.05), "hips": (7, 0, 14), "chest": (12, 0, 26), "head": (-12, 0, -34), "arm.R": (-96, 6, 0), "fore.R": (-4, 0, 0), "arm.L": (10, -14, 0), "fore.L": (-78, 0, 0)}),
 ("5  Settle", {"move": (0, -.02, -.02), "hips": (3, 0, 5), "chest": (6, 0, 10), "head": (-5, 0, -12), "arm.R": (-48, 8, 0), "fore.R": (-40, 0, 0), "arm.L": (-10, -10, 0), "fore.L": (-46, 0, 0)}),
 ("Jump 1  Crouch", {"move": (0, .08, -.17), "hips": (14, 0, 0), "chest": (14, 0, 0), "head": (-20, 0, 0), "arm.R": (42, 12, 0), "arm.L": (42, -12, 0), "fore.R": (-12, 0, 0), "fore.L": (-12, 0, 0)}),
 ("Jump 2  Push off", {"move": (0, -.02, .09), "hips": (3, 0, 0), "chest": (-4, 0, 0), "head": (-10, 0, 0), "arm.R": (-140, -16, 0), "arm.L": (-140, 16, 0), "floor": 1, "free": {"R": (-6, 4, -34), "L": (-6, 4, -34)}}),
 ("Jump 3  In the air", {"move": (0, -.03, .20), "hips": (6, 0, 0), "chest": (6, 0, 0), "head": (-6, 0, 0), "arm.R": (-105, 24, 0), "arm.L": (-105, -24, 0), "fore.R": (-20, 0, 0), "fore.L": (-20, 0, 0), "free": {"R": (56, 84, -10), "L": (30, 78, -14)}}),
 ("Jump 4  Land", {"move": (0, .09, -.20), "hips": (16, 0, 0), "chest": (15, 0, 0), "head": (-18, 0, 0), "arm.R": (-34, 22, 0), "arm.L": (-34, -22, 0), "fore.R": (-22, 0, 0), "fore.L": (-22, 0, 0)}),
 ("Jump 5  Stand up", {"move": (0, .02, -.03), "hips": (4, 0, 0), "chest": (4, 0, 0), "head": (-4, 0, 0), "arm.R": (6, 10, 0), "arm.L": (6, -10, 0), "fore.R": (-10, 0, 0), "fore.L": (-10, 0, 0)}),
]
SHOW = ["hips", "chest", "head", "arm.R", "fore.R", "hand.R", "arm.L", "fore.L", "hand.L", "thigh.R", "shin.R", "foot.R", "thigh.L", "shin.L", "foot.L"]
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
c = lib.load(("Boom",))["Boom"]; lib.tidy(); knees.add(c); c.place((0, 0, 0), 0)
def pose(P):
    c.reset()
    for s in "RL": c.ik(s, 0); knees.plant(c, s)
    if "move" in P: c.move("hips", P["move"])
    for s, v in P.get("free", {}).items(): knees.free(c, s, *v)
    for b, r in {**REST, **P}.items():
        if b in c.pb: c.rot(b, *r)
    if "floor" in P: knees.rest_on_floor(c)
    bpy.context.view_layer.update()
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = "ORTHO"; cd.ortho_scale = 2.5; an = math.radians(52); cam.location = V((-math.sin(an) * 6, -math.cos(an) * 6, 1.5)); look.aim(cam, (-.05, -.12, .95))
look.rig(sc, (0, 0, .95), 1.7, "morning", yaw=-52, k=.42); look.sky(sc, (.35, .36, .42), (.25, .26, .32), .7); look.grade(sc); look.final_cycles(sc, W, H, 24, 24, gpu=False); sc.render.film_transparent = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
def px(p): q = wv(sc, cam, V(p)); return [round(q.x * W, 1), round((1 - q.y) * H, 1)]
pairs = [("Boom_slv", "Boom_coat"), ("Boom_slv", "Boom_mesh"), ("Boom_bleg", "Boom_coat"), ("Boom_bleg", "Boom_tail"), ("Boom_slv", "Boom_tail"), ("Boom_blegR", "Boom_blegL"), ("Boom_bshoe", "Boom_bleg")]; pose({}); base = TC.measure(pairs)
for i in [int(v) for v in a[1].split(",")]:
    name, P = POSES[i]; pose(P); A = c.A.matrix_world; J = {}
    for b in SHOW:
        p = c.pb[b]; r = {**REST, **P}.get(b, (0, 0, 0)); par = p.parent; M0 = par.matrix @ c.rest[par.name].inverted() @ c.rest[b]; q = (M0.inverted() @ p.matrix).to_quaternion(); L = p.bone.length * (.62 if b == "head" else 1)
        J[b] = dict(head=px(A @ p.head), leg=b[:2] in ("th", "sh", "fo") and b[:4] != "fore", ang=round(math.degrees(q.angle)), tail=px(A @ p.matrix @ V((0, L, 0))), sweep=[px(A @ M0 @ (Q().slerp(q, k / 16) @ V((0, L, 0)))) for k in range(17)], turn=r, moved=b in P)
    json.dump(dict(floor=[px((x * .42, y * .42, 0)) for x, y in ((math.cos(k / 24 * math.tau), math.sin(k / 24 * math.tau)) for k in range(24))], name=name, joints=J, w=W, h=H), open(os.path.join(OUT, "p%02d.json" % i), "w")); sc.render.filepath = os.path.join(OUT, "p%02d.png" % i); bpy.ops.render.render(write_still=True)
    print("HR", i, name, "clipping:", [q[1:] for q in TC.check(pairs, None, quiet=True, base=base)][:4], flush=True)
