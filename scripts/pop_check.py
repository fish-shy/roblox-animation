"""Finds joints that snap: an elbow or knee that jumps to its other side, a wrist or head that turns too far in one frame. Stills cannot show this.
    P = pop_check.Pops();  every frame in order: P.add(f, (boom, dad))  ->  P.report(cuts=(0, 40, 97))
A pop = a joint that turns a lot in one frame and is not part of a fast move: the frames before and after are much calmer, or it comes straight back."""
import math
JOINTS = ("belly", "chest", "head", "arm.R", "arm.L", "fore.R", "fore.L", "hand.R", "hand.L", "thigh.R", "thigh.L", "shin.R", "shin.L")
class Pops:
    def __init__(s): s.q = {}; s.f = []
    def add(s, f, chars):
        s.f.append(f)
        for c in chars:
            for b in JOINTS:
                if b in c.pb: s.q[(c.name, b, f)] = (c.A.matrix_world @ c.pb[b].matrix).to_quaternion()
    def report(s, cuts=(), big=38., times=2.6, quiet=False):
        """[(frame, who, joint, degrees)] worst first"""
        out = []; names = {k[:2] for k in s.q}
        for w, b in names:
            d = {}
            for f in s.f:
                a, z = s.q.get((w, b, f - 1)), s.q.get((w, b, f))
                if a and z and f not in cuts: g = math.degrees(a.rotation_difference(z).angle); d[f] = min(g, 360 - g)
            for f, g in d.items():
                near = [d[k] for k in (f - 1, f + 1) if k in d]; back = s.q.get((w, b, f + 1)); r = 999
                if back and s.q.get((w, b, f - 1)): r = math.degrees(s.q[(w, b, f - 1)].rotation_difference(back).angle); r = min(r, 360 - r)
                if g > big and (near and g > times * max(near) or r < g * .4 and f + 1 not in cuts): out.append((f, w, b, round(g)))
        out.sort(key=lambda q: -q[3])
        if not quiet: print("POPS", len(out), " ".join("f%d %s %s %d;" % q for q in out[:40]), flush=True)
        return out
