"""A plain white studio instead of a set: for looking at movement, testing a pose or a contact, showing old next to new. Much faster to render than a set.
white_box.make(sc, keep=[objects that stay], floor=.05): hides everything else in the scene (nothing is deleted), white floor, white air, soft light and shadow. Call it after the set, the characters and the effects exist."""
import bpy, math
def make(sc, keep, floor=0., centre=(0, 3), key=3.2, white=3., fade=(4.5, 13.)):
    K = set(keep)
    for o in list(sc.objects):
        if o in K or o.type in ("CAMERA", "ARMATURE", "EMPTY"): continue
        o.hide_render = True
        if o.type != "LIGHT": o.hide_viewport = True
    m = bpy.data.materials.new("white_box"); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.82, .83, .85, 1); b.inputs["Roughness"].default_value = .95
    nt = m.node_tree; N = nt.nodes.new; out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"); em, mx, cd, mr = N("ShaderNodeEmission"), N("ShaderNodeMixShader"), N("ShaderNodeCameraData"), N("ShaderNodeMapRange"); em.inputs[0].default_value = (1, 1, 1, 1); em.inputs[1].default_value = white     # far away the floor melts into the air: no horizon
    mr.inputs[1].default_value, mr.inputs[2].default_value = fade; nt.links.new(cd.outputs["View Distance"], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    S = 80; me = bpy.data.meshes.new("white_floor"); me.from_pydata([(-S, -S, 0), (S, -S, 0), (S, S, 0), (-S, S, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); f = bpy.data.objects.new("white_floor", me); f.location = (*centre, floor); sc.collection.objects.link(f)
    w = bpy.data.worlds.new("white_world"); w.use_nodes = True; n = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); n.inputs[0].default_value = (.93, .95, 1., 1); n.inputs[1].default_value = .9; sc.world = w; nt = w.node_tree; lp, m2, b2 = (nt.nodes.new(q) for q in ("ShaderNodeLightPath", "ShaderNodeMixShader", "ShaderNodeBackground")); b2.inputs[0].default_value = (1, 1, 1, 1); b2.inputs[1].default_value = white; o_ = next(x for x in nt.nodes if x.type == "OUTPUT_WORLD"); nt.links.new(lp.outputs[0], m2.inputs[0]); nt.links.new(n.outputs[0], m2.inputs[1]); nt.links.new(b2.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], o_.inputs[0])
    for nm, e, size, rot, col in (("wb_key", key, 9, (46, 0, -38), (1, .96, .9)), ("wb_rim", key * .35, 20, (58, 0, 150), (.85, .92, 1))):
        l = bpy.data.lights.new(nm, "SUN"); l.energy = e; l.angle = math.radians(size); l.color = col; o = bpy.data.objects.new(nm, l); o.rotation_euler = [math.radians(q) for q in rot]; sc.collection.objects.link(o)
    sc.view_settings.exposure = 0; return f
