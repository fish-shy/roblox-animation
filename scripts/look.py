"""Light, grade and render set-ups measured from the two reference films. Run inside Blender.
import look; look.grade(sc); look.rig(sc, target, size, "night_city"); look.final_eevee(sc)"""
import bpy, math
from mathutils import Vector as V
# (name, direction from the subject as x right, y away from camera, z up; colour; strength). energy = strength * distance^2, so it works at any scale
RIGS = {
 "night_city": [("key_warm", (-.42, -.88, .21), (1, .72, .5), 24), ("rim_blue", (.44, .71, .55), (.35, .55, 1), 72), ("rim_magenta", (-.68, .68, .26), (1, .3, .6), 36), ("front", (-.92, -.38, .08), (1, .8, .65), 15)],
 "night_room": [("key_lamp", (.75, -.55, .35), (1, .7, .42), 22), ("rim_moon", (-.55, .7, .45), (.4, .55, 1), 34), ("fill_sky", (-.6, -.75, .3), (.5, .65, 1), 7)],
 "morning": [("key_window", (.6, -.45, .66), (1, .85, .65), 30), ("rim_window", (.5, .75, .45), (1, .9, .7), 26), ("fill_room", (-.75, -.6, .3), (.72, .82, 1), 10)],
 "horror": [("key_red", (0, .75, .66), (1, .12, .15), 60), ("rim_cold", (.75, .6, .3), (.4, .8, .9), 26), ("face", (-.45, -.85, .28), (1, .8, .55), 9)],
 "forest": [("key_teal", (.35, .72, .6), (.4, .8, .9), 48), ("pool_warm", (-.4, -.85, .35), (1, .8, .55), 20), ("fill", (.8, -.55, .2), (.3, .6, .8), 6)],
}
# (key sun colour, strength), (fill sun colour, strength): outdoors the fill sun comes from the other side
SUNS = {"day": (((1, .86, .62), 4.6), ((.55, .72, 1), .7)), "sunset": (((1, .4, .13), 6.5), ((.5, .42, .95), .75)), "morning": (((1, .82, .55), 3.4), ((.55, .7, 1), .9)), "moon": (((.7, .8, 1), 2.4), ((.5, .65, 1), 1.5)), "storm": (((.55, .65, 1), 2.2), ((1, .32, .38), 2.2))}
def _link(sc, o): sc.collection.objects.link(o); return o
def aim(o, target): o.rotation_euler = (V(target) - o.location).to_track_quat("-Z", "Y").to_euler()
def area(sc, name, loc, target, col, energy, size, shadow=True):
    ld = bpy.data.lights.new(name, "AREA"); ld.color, ld.energy, ld.size, ld.use_shadow = col, energy, size, shadow; o = _link(sc, bpy.data.objects.new(name, ld)); o.location = loc; aim(o, target); o.visible_camera = False; return o
def rig(sc, target, size, kind="night_city", yaw=0., only=None, cast=None, k=.4):
    """warm key, cool rim, second coloured rim. target = middle of the subject, size = its height, yaw = degrees the camera looks away from +Y.
    only = collection with cast + ground: the lights touch nothing else, so the background stays dark behind them (light linking)
    cast = collection with the cast alone: the rims touch only them (else a wet road mirrors the rim lamps as white blobs)
    k: .4 for bright clothes and skin, 1 for dark or metal giants (Big Scared). Always look at one still and set it"""
    out = []; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); dist = size * 3.2
    for n, d, col, e in RIGS[kind]:
        d = V((d[0] * c - d[1] * s, d[0] * s + d[1] * c, d[2])).normalized(); o = area(sc, n, V(target) + d * dist, target, col, e * dist * dist * k, size * .85); out.append(o)
        c_ = cast if cast and n.startswith("rim") else only
        if c_: o.light_linking.receiver_collection = c_
    return out
def suns(sc, kind="day", yaw=0.):
    out = []
    for i, ((col, e), (az, el)) in enumerate(zip(SUNS[kind], ((-50, 38), (130, 30)))):
        ld = bpy.data.lights.new("sun%d" % i, "SUN"); ld.color, ld.energy, ld.angle = col, e, math.radians(2 if i == 0 else 20); o = _link(sc, bpy.data.objects.new("sun%d" % i, ld)); a, h = math.radians(az + yaw), math.radians(el); d = V((math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h))); o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); out.append(o)
    return out
def sky(sc, low=(.10, .07, .16), high=(.015, .02, .06), strength=1.):
    """a gradient, never one flat colour. low = at the horizon"""
    w = bpy.data.worlds.new("sky"); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; tc, sp, cr, bg, out = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeBackground"), N("ShaderNodeOutputWorld")
    e = cr.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .0, (*low, 1), .55, (*high, 1); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength; nt.links.new(bg.outputs[0], out.inputs[0]); sc.world = w; return w
def face_fill(sc, cam, energy=6., col=(1, .78, .62), size=1.6, off=(.6, .5, 0)):
    """soft shadowless light that rides on the camera in close-ups, so a face is never black"""
    ld = bpy.data.lights.new("face_fill", "AREA"); ld.energy, ld.color, ld.size, ld.use_shadow = energy, col, size, False; o = _link(sc, bpy.data.objects.new("face_fill", ld)); o.parent = cam; o.location = off; return o
def wet(m, dark=.55, puddle=1.5):
    """rainy street: darker, patches of near-mirror. This is what makes the night city glow. puddle = size of a patch in metres (1.5 for people, 11 for giants)"""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); g, n, r = (nt.nodes.new(x) for x in ("ShaderNodeNewGeometry", "ShaderNodeTexNoise", "ShaderNodeValToRGB")); n.inputs["Scale"].default_value = 1 / puddle; n.inputs["Detail"].default_value = 5; e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .42, (.035, .035, .035, 1), .62, (.45, .45, .45, 1)
    nt.links.new(g.outputs["Position"], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Roughness"]); b.inputs["Coat Weight"].default_value = .5; b.inputs["Coat Roughness"].default_value = .08; c = b.inputs["Base Color"]
    if not c.is_linked: c.default_value = (*[q * dark for q in c.default_value[:3]], 1)
def grade(sc, punchy=False, exposure=None):
    v = sc.view_settings; v.view_transform = "AgX"; v.look = "AgX - Punchy" if punchy else "AgX - Medium High Contrast"; v.exposure = exposure if exposure is not None else (.25 if punchy else 0.)
def _out(sc, w, h, fps): r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = w, h, 100, fps; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 94; r.use_persistent_data = True
def final_eevee(sc, w=1920, h=1080, fps=24, spp=16):
    """long-form: ~1 s a frame. 32 samples in fog. Shadows off on clouds, flying things and tiny lamps (15 s -> 1 s)"""
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: sc.render.engine = e; break
        except TypeError: pass
    sc.eevee.taa_render_samples = spp; sc.eevee.shadow_pool_size = "1024"; _out(sc, w, h, fps)
def final_cycles(sc, w=1080, h=1920, fps=30, spp=48, gpu=True):
    """Big Scared: ray-traced, 12-35 s a frame. For wet streets, chrome, glow, destruction. gpu=False while another chat renders"""
    sc.render.engine = "CYCLES"; c = sc.cycles; c.samples, c.use_adaptive_sampling, c.adaptive_threshold, c.use_denoising, c.max_bounces, c.transparent_max_bounces = spp, True, .03, True, 5, 12; c.device = "GPU" if gpu else "CPU"
    if gpu:
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
        for d in p.devices: d.use = d.type == "OPTIX"
    c.denoiser = "OPTIX" if gpu else "OPENIMAGEDENOISE"; _out(sc, w, h, fps)
