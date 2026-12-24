"""Takes the render noise out of finished frames, once per frame. For motion blur made of averaged slices: render the slices without denoising and each with its own seed, average, then run this. Several times faster than denoising every slice.
blender -t 4 -b --factory-startup -P clean.py -- <folder in> <folder out> [first:last]        (absolute paths, *.jpg / *.png)"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]; src, dst = a[:2]; lo, hi = map(int, a[2].split(":")) if len(a) > 2 else (0, 10 ** 9); os.makedirs(dst, exist_ok=True); sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.type != "CAMERA": bpy.data.objects.remove(o)
g = bpy.data.node_groups.new("clean", "CompositorNodeTree"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); im, dn, out = (g.nodes.new(k) for k in ("CompositorNodeImage", "CompositorNodeDenoise", "NodeGroupOutput")); g.links.new(im.outputs["Image"], dn.inputs["Image"]); g.links.new(dn.outputs["Image"], out.inputs[0]); sc.compositing_node_group = g; sc.render.use_compositing = True
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.device = "CPU"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 94; sc.render.resolution_percentage = 100; n = 0; z = time.time()
for f in sorted(os.listdir(src)):
    if not f.lower().endswith((".jpg", ".png")) or "_sub" in f: continue
    num = int("".join(q for q in f if q.isdigit()) or 0); to = os.path.join(dst, os.path.splitext(f)[0] + ".jpg")
    if not lo <= num < hi or os.path.exists(to): continue
    i = bpy.data.images.load(os.path.join(src, f)); im.image = i; sc.render.resolution_x, sc.render.resolution_y = i.size; sc.render.filepath = to; bpy.ops.render.render(write_still=True); bpy.data.images.remove(i); n += 1
print("CLEAN", n, "frames, %.2f s each" % ((time.time() - z) / max(1, n)), flush=True)
