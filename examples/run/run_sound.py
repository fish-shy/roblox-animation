"""Sound for the running shot: steps from the distance the feet really travel, swishes, three toy blaster shots."""
import re, numpy as np, wave, os
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, "..", "fight_demo", "sound.py"), encoding="utf8").read(); g = {}; exec(s[:s.index("def slap")].replace("N = 333", "N = 192"), g)
SR, put, step, swish, thump, norm, env, lp, hp, rg, out = (g[k] for k in ("SR", "put", "step", "swish", "thump", "norm", "env", "lp", "hp", "rg", "out"))
V, T0, T1 = 2.75, 4.15, 4.85; t = np.arange(0, 8, .001); v = np.where(t < T0, V, np.clip(V * (1 - (t - T0) / (T1 - T0)), 0, V)); d = np.cumsum(v) * .001
def steps(stride, lag, gain, pan, f):
    q = np.floor(np.interp(t - lag, t, d) / stride); n = 0
    for i in np.nonzero(np.diff(q) > 0)[0]:
        put(t[i], step(), gain * (.8 + .2 * rg.random()), pan); put(t[i], thump(f, .05, .1), gain * .7, pan); n += 1
    return n
print("steps", steps(.74, 0, .42, .15, 80), steps(.58, .10, .24, -.35, 115))
def zap():
    n = int(SR * .34); x = np.arange(n) / SR; f = 260 + 1500 * np.exp(-x / .055); p = 2 * np.pi * np.cumsum(f) / SR; return norm((np.sin(p) + .35 * np.sign(np.sin(p * .5))) * env(n, .002, .085) + .35 * hp(rg.normal(size=n), 1800) * env(n, .001, .02))
for x, a in ((1.95, .16), (4.86, .22), (7.0, .14)): put(x, swish(.26, 500, 1800), a)
for x in (5.75, 6.15, 6.55): put(x, zap(), .42, .2); put(x, thump(90, .09, .3), .45, .1)
n = int(SR * 8); air = lp(rg.normal(size=n), 260); air = air / np.abs(air).max() * .03; m = out[:n] + air[:, None]; m = np.tanh(m * 1.1); m[-2400:] *= np.linspace(1, 0, 2400)[:, None]; m *= .9 / np.abs(m).max()
w = wave.open(os.path.join(H, "run_mix.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype("<i2").tobytes()); w.close(); print("ok", len(m) / SR)
