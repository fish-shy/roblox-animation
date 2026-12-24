"""Does a render move and look like the reference films? python -I frame_check.py <folder of frames | video.mp4> [step=1]
Frames are grouped into shots by the name before the last number (4a_0001.jpg); a video is split at its cuts.
Limits sit just outside the range measured on 34 finished shots of the long-form and Big Scared (see REF).
A warning is a reason to LOOK at that shot, not a verdict: a black-out or a white flash can be on purpose. Passing does not prove a shot is good."""
import sys, os, re, glob, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
REF = dict(move=(.35, 17.), spread=(76, 191), blown=(0, .8), black=(0, 7.1), warmcool=(82, 218))   # lowest and highest finished shot
def small(w, h): return (160, 90) if w > h else (90, 160)
def one(f):
    from PIL import Image
    try: im = Image.open(f); im.draft("RGB", (320, 320)); return np.asarray(im.convert("RGB").resize(small(*im.size), Image.BILINEAR), np.uint8)
    except Exception: return None
def video(p):
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True, check=True).stdout.strip().strip(",").split(",")[:2]); a, b = small(w, h)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-an", "-vf", "scale=%d:%d:flags=area" % (a, b), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; return np.frombuffer(r, np.uint8).reshape(-1, b, a, 3)
def diffs(X): return np.array([np.abs(X[i + 1].astype(np.int16) - X[i]).mean() for i in range(len(X) - 1)])
def judge(name, X, I):
    d = diffs(X); F = X.astype(np.float32); Y = (F @ np.array([.2126, .7152, .0722], np.float32)).reshape(len(F), -1); wc = (F[..., 0] - F[..., 2]).ravel(); lo, hi = np.percentile(Y, (5, 95)); w0, w1 = np.percentile(wc, (5, 95)); s = dict(move=float(np.median(d)), spread=hi - lo, blown=(Y > 245).mean() * 100, black=(Y < 8).mean() * 100, warmcool=w1 - w0); msg = []
    if s["move"] < .25: msg.append("SLIDESHOW: hardly anything moves (add breathing, drift, particles, a push-in)")
    z = d < .05; run = best = at = 0
    for i, v in enumerate(z):
        run = run + 1 if v else 0
        if run > best: best, at = run, I[i + 1]
    if best >= 8: msg.append("FROZEN %d frames in a row, ending at %s" % (best, at))
    if s["spread"] < 65: msg.append("FLAT light: no real darks or brights")
    if s["blown"] > 3: msg.append("BLOWN OUT %.0f%% of the picture" % s["blown"])
    if s["black"] > 12: msg.append("TOO BLACK %.0f%% (fine only in space or a black-out)" % s["black"])
    if s["warmcool"] < 60: msg.append("ONE COLOUR: no warm against cool")
    if len(X) > 4:
        o = np.array([min(d[j], d[j + 1]) - np.abs(X[j + 2].astype(np.int16) - X[j]).mean() for j in range(len(X) - 2)]); md = np.array([np.median(d[max(0, j - 6):j + 8]) for j in range(len(o))]); k = [I[j + 1] for j in np.where((o > 3) & (o > 1.5 * md))[0]]
        if k: msg.append("ONE ODD FRAME at %s (something across the lens, a glitch or a late cut)" % k[:6])
    print("%-14s %4d frames  move %5.2f  spread %3.0f  blown %4.1f%%  black %4.1f%%  warm/cool %3.0f  %s" % (name[:14], len(X), *s.values(), "ok" if not msg else "<< " + " | ".join(msg)), flush=True); return not msg
def split(name, X, I):
    """one entry per shot: cuts inside a video or a long run of frames"""
    d = diffs(X); med = np.array([np.median(d[max(0, i - 8):i + 9]) for i in range(len(d))]); cut = [0] + [int(i) + 1 for i in np.where((d > 18) & (d > 4 * med + 6))[0]] + [len(X)]
    return [(name if len(cut) == 2 else "%s@%s" % (name, I[a]), X[a:b], I[a:b]) for a, b in zip(cut, cut[1:]) if b - a >= 6]
if __name__ == "__main__":
    p = sys.argv[1]; step = int(next((a[5:] for a in sys.argv[2:] if a.startswith("step=")), 1)); good = n = 0
    if os.path.isfile(p):
        X = video(p); S = split("cut", X, list(range(len(X))))
    else:
        G = {}
        for f in glob.glob(os.path.join(p, "*")):
            m = re.match(r"(.*?)(\d+)\.(jpg|jpeg|png)$", os.path.basename(f), re.I)
            if m: G.setdefault(m[1].rstrip("_-") or "shot", {})[int(m[2])] = f
        S = []
        with ProcessPoolExecutor(4) as ex:
            for g, Q in sorted(G.items()):
                I = sorted(Q); miss = sorted(set(range(I[0], I[-1] + 1)) - set(I)) if step == 1 else []; I = I[::step]; X = list(ex.map(one, [Q[i] for i in I], chunksize=16)); bad = [i for i, x in zip(I, X) if x is None]
                if miss: print("%-14s MISSING %d frames: %s" % (g, len(miss), miss[:8]))
                if bad: print("%-14s BROKEN files: %s" % (g, bad[:8]))
                ok = [(i, x) for i, x in zip(I, X) if x is not None]
                if len(ok) >= 6: S += split(g, np.stack([x for _, x in ok]), [i for i, _ in ok])
    for q in S: good += judge(*q); n += 1
    print("%d of %d shots inside the reference range" % (good, n))
