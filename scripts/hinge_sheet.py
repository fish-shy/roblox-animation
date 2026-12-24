"""Draws the skeleton, hinges and turn arcs over the poses from hinge_render.py. python -I hinge_sheet.py <folder> <picture.jpg>"""
import sys, os, json, glob
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]; K = 2; F = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % ("b" if b else ""), s * K)
CH = [("hips", "chest"), ("chest", "neck"), ("chest", "arm.R"), ("chest", "arm.L"), ("hips", "thigh.R"), ("hips", "thigh.L")]
NAME = {"hips": "hips", "chest": "waist", "head": "neck", "arm.R": "shoulder", "arm.L": "shoulder", "fore.R": "elbow", "fore.L": "elbow", "thigh.R": "leg", "thigh.L": "leg", "shin.R": "knee", "shin.L": "knee", "foot.R": "ankle", "foot.L": "ankle"}
WHITE, HOT, OLD, BG = (240, 243, 250, 255), (255, 122, 40, 255), (120, 215, 255, 255), (30, 33, 46)
def panel(j):
    d = json.load(open(j)); [q.update(moved=q["ang"] > 9, turn=[q["ang"]]) for q in d["joints"].values() if q["leg"]]; w, h = d["w"], d["h"]; im = Image.new("RGBA", (w * K, h * K), BG + (255,)); ImageDraw.Draw(im).polygon([(x * K, y * K) for x, y in d["floor"]], fill=(20, 22, 32, 255)); body = Image.open(j[:-4] + "png").convert("RGBA").resize((w * K, h * K), Image.LANCZOS); body.putalpha(body.getchannel("A").point(lambda v: int(v * .74))); im.alpha_composite(body)
    L = Image.new("RGBA", im.size); g = ImageDraw.Draw(L); J = d["joints"]; P = lambda p: (p[0] * K, p[1] * K); at = {b: P(q["head"]) for b, q in J.items()}
    def bone(a, b, c, t=5): g.line([a, b], fill=(12, 14, 24, 255), width=(t + 4) * K); g.line([a, b], fill=c, width=t * K)
    for q in ("arm.R", "arm.L"): bone(at["head"], at[q], WHITE, 4)
    for q in ("thigh.R", "thigh.L"): bone(at["hips"], at[q], WHITE, 4)
    first = d["name"].startswith("The"); bone(at["hips"], at["chest"], WHITE); bone(at["chest"], at["head"], HOT if J["chest"]["moved"] and not first else WHITE)
    for b, q in J.items():
        if b in ("hips", "chest"): continue
        bone(P(q["head"]), P(q["tail"]), HOT if q["moved"] and not first else WHITE)
    for b, q in J.items():
        s = [P(p) for p in q["sweep"]]
        if q["moved"] and max(abs(s[0][0] - s[-1][0]), abs(s[0][1] - s[-1][1])) > 14 * K:
            a = at[b]
            for i in range(0, 12, 2): g.line([tuple(a[k] + (s[0][k] - a[k]) * (i + e) / 12 for k in (0, 1)) for e in (0, 1)], fill=OLD, width=3 * K)
            g.line(s, fill=OLD, width=3 * K, joint="curve"); (x0, y0), (x1, y1) = s[-3], s[-1]; n = max(1, ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5); ux, uy = (x1 - x0) / n, (y1 - y0) / n; z = 11 * K; g.polygon([(x1 + ux * z * .5, y1 + uy * z * .5), (x1 - ux * z - uy * z * .7, y1 - uy * z + ux * z * .7), (x1 - ux * z + uy * z * .7, y1 - uy * z - ux * z * .7)], fill=OLD)
    for b, (x, y) in at.items(): r = (9 if J[b]["moved"] and not first else 6) * K; g.ellipse([x - r, y - r, x + r, y + r], fill=HOT if J[b]["moved"] and not first else WHITE, outline=(12, 14, 24, 255), width=3 * K)
    if first:
        for b, t, dx, dy in (("head", "neck", 95, -40), ("arm.R", "shoulder", -75, -70), ("fore.R", "elbow", -85, -10), ("hand.R", "wrist", -80, 45), ("chest", "waist", 150, 30), ("hips", "hips", 150, 45), ("thigh.R", "leg", -110, 40), ("shin.R", "knee", -110, 25), ("foot.R", "ankle", -90, -10)):
            x, y = at[b]; X, Y = x + dx * K, y + dy * K; g.line([(x, y), (X, Y)], fill=OLD, width=2 * K); f = F(21); tw = g.textlength(t, font=f); g.text((X - tw - 6 * K if dx < 0 else X + 6 * K, Y - 15 * K), t, font=f, fill=WHITE)
    im.alpha_composite(L); g = ImageDraw.Draw(im); g.text((24 * K, 16 * K), d["name"].replace("Jump ", ""), font=F(31), fill=WHITE)
    if not first:
        T = []; punch = d["name"][0].isdigit() or d["name"].startswith("Jump")
        for b in (("hips", "chest", "arm.R", "fore.R", "shin.R") if d["name"][0].isdigit() else ("shin.R", "thigh.R", "foot.R", "chest", "arm.R") if punch else J):
            q = J[b]
            if q["moved"] and b in NAME:
                v = max(q["turn"], key=abs)
                T.append((abs(v), "%s%s %d°" % ("other " if b.endswith(".L") else "", NAME[b], abs(round(v)))))
        for i, (_, t) in enumerate(T if punch else sorted(T, reverse=True)[:3]): g.text((24 * K, (58 + 25 * i) * K), t, font=F(19, False), fill=HOT)
    return im.convert("RGB").resize((w, h), Image.LANCZOS).crop((0, 0, w, 660))
N = [panel(j) for j in sorted(glob.glob(os.path.join(D, "p*.json")))]; w, h = N[0].size; G = 10; A, B, C = N[:7], N[7:12], N[12:]; W = w * 7 + G * 8; top = 74; S = Image.new("RGB", (W, (top + h + G) * 3), (17, 19, 28)); g = ImageDraw.Draw(S); f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 38)
for r, (row, t) in enumerate(((A, "One hinge at a time     blue = where it was and how far it turned,  orange = what moved"), (B, "A punch, made only by turning hinges:  hips, then waist, then shoulder, then elbow"), (C, "A jump:  the knees bend to load, push straight, tuck in the air and soak up the landing"))):
    y = r * (top + h + G); g.text((24, y + 14), t, font=f, fill=(240, 243, 250)); x0 = (W - len(row) * (w + G) + G) // 2
    for i, p in enumerate(row): S.paste(p, (x0 + i * (w + G), y + top))
S.save(OUT, quality=93); print(S.size)
