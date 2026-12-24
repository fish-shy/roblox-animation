"""Sound for the fist fight: every hit, step and landing is placed from the same times as the animation."""
import numpy as np, subprocess, os, sys
SR = 48000; R = r"C:\Users\ASUS\RobloxShorts"; A = os.path.join(R, "audio"); rg = np.random.default_rng(4); N = 333; L = N / 24
HITS = [(.25, .07), (.72, .07), (2.10, .20), (3.95, .05), (6.95, .27), (7.90, .34), (8.55, .04)]
def rt(t): return t + sum(d * .95 for h, d in HITS if h < t - 1e-6)
def load(p):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(A, p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout; return np.frombuffer(b, np.float32).astype(float)
def onset(x): e = np.abs(x); return int(np.argmax(e > e.max() * .35))
def norm(x, g=1.): return x / (np.abs(x).max() + 1e-9) * g
def lp(x, fc): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f / (1 + (q / fc) ** 4) ** .5, len(x))
def hp(x, fc): return x - lp(x, fc)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / d)
out = np.zeros((int(SR * (L + 1)), 2))
def put(t, x, g=1., pan=0.):
    i = int(t * SR); x = x[max(0, -i):]; i = max(0, i); n = min(len(x), len(out) - i)
    if n > 0: out[i:i + n, 0] += x[:n] * g * (1 - max(0, pan)) ; out[i:i + n, 1] += x[:n] * g * (1 + min(0, pan))
def thump(f=70, d=.16, click=.5):
    n = int(SR * .5); t = np.arange(n) / SR; b = np.sin(2 * np.pi * (f * t + f * .9 * .03 * (1 - np.exp(-t / .03)))) * env(n, .002, d); return norm(b + click * lp(rg.normal(size=n), 2600) * env(n, .001, .018))
def swish(d=.22, a=700, b=2400):
    n = int(SR * d); x = rg.normal(size=n); u = np.linspace(0, 1, n); y = hp(lp(x, b), a); return norm(y * np.sin(np.pi * u) ** 2)
def step(): n = int(SR * .12); return norm(lp(rg.normal(size=n), 1500) * env(n, .002, .02) + .6 * np.sin(2 * np.pi * 95 * np.arange(n) / SR) * env(n, .002, .03))
def wood(f=330):
    n = int(SR * .35); t = np.arange(n) / SR; return norm(sum(np.sin(2 * np.pi * f * k * t + k) * np.exp(-t / d) for k, d in ((1, .05), (1.63, .04), (2.4, .025), (3.7, .015))) + .6 * lp(rg.normal(size=n), 4000) * env(n, .001, .012))
def slap(): n = int(SR * .2); return norm(hp(rg.normal(size=n), 700) * env(n, .001, .022) + .7 * thump(110, .05, 0)[:n])
P = load("incursion/sfx/punch.mp3"); P = norm(P[max(0, onset(P) - 240):][:int(SR * .9)]); P *= np.minimum(1, (len(P) - np.arange(len(P))) / 9000)
def hit(t, g, low=60): put(t, P, .75 * g); put(t, thump(low, .18), .8 * g)
# the fight
for t, p in ((.05, .25), (.50, .25), (1.36, .1), (1.96, -.1), (5.42 + 1.4, .3), (7.78, -.1)): put(rt(t), swish(.20 if t < 7 else .26), .34, p)
hit(rt(.25), .55, 85); hit(rt(.72), .6, 80); hit(rt(2.10), .95, 62)
put(rt(3.02), wood(300), .35, .3); put(rt(3.60), swish(.3, 500, 1700), .30, .2); put(rt(3.95), wood(260), .7, -.1); put(rt(3.95), thump(85, .12), .5); put(rt(4.46), swish(.28, 500, 1700), .3); put(rt(4.92), wood(230), .7, .1); put(rt(4.92), thump(75, .12), .45); put(rt(5.04), wood(300), .3, .15)
for k in range(3): put(rt(5.36 + .27 * k), swish(.30, 500 + 150 * k, 1900 + 400 * k), .26 + .03 * k, -.3 + .2 * k)                       # her spin
put(rt(6.28), thump(80, .1), .4)
put(rt(6.95), slap(), 1.0); put(rt(6.95), thump(75, .14), .7)
hit(rt(7.90), 1.15, 48); put(rt(7.90), thump(38, .5, .1), .8)
put(rt(8.55), thump(52, .22), .95); put(rt(8.55), lp(rg.normal(size=int(SR * .5)), 900) * env(int(SR * .5), .004, .09), .5); put(rt(8.78), thump(70, .1), .35)
put(rt(10.32), slap(), .32); put(rt(11.35), step(), .35); put(rt(11.82), slap(), .6); put(rt(11.82), thump(120, .06), .3)
# feet, taken from the same step planner as the picture
for t, g in ((.33, .3), (.85, .3), (1.30, .3), (1.55, .25), (2.03, .35), (2.24, .5), (2.38, .45), (2.52, .4), (2.66, .35), (2.80, .3), (3.40, .25), (3.55, .25), (4.62, .3), (4.76, .35), (4.90, .35), (5.04, .4), (5.18, .4), (5.5, .3), (5.68, .3), (5.86, .3), (6.04, .3), (6.2, .35), (6.5, .4), (6.64, .4), (6.78, .45), (9.15, .3), (9.38, .3), (9.60, .3), (9.82, .3), (10.02, .25), (11.0, .3), (11.2, .3)): put(rt(t), step(), g * .8)
# beat: straight 2-and-4 drums with a low bass line, cut dead on the two freezes and gone soft for the help-up
M = np.zeros(len(out)); BPM = 148; q = 60 / BPM; n = int(L / q) + 2; notes = [45, 45, 48, 45, 43, 43, 48, 50]
def add(t, x, g): i = int(t * SR); m = min(len(x), len(M) - i); M[i:i + m] += x[:m] * g if m > 0 else 0
hat = norm(hp(rg.normal(size=int(SR * .06)), 6000) * env(int(SR * .06), .001, .012)); sn = norm(hp(lp(rg.normal(size=int(SR * .2)), 7000), 900) * env(int(SR * .2), .001, .05) + .5 * thump(180, .05, 0)[:int(SR * .2)])
def bass(m, d): f = 440 * 2 ** ((m - 69) / 12); t = np.arange(int(SR * d)) / SR; return norm(lp(np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * t), 420)) * np.minimum(1, (d - t) / .03) * np.minimum(1, t / .004)
def pad(ms, d): t = np.arange(int(SR * d)) / SR; return norm(sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * t * (1 + e)) for m in ms for e in (-.002, .002))) * np.minimum(1, t / .4) * np.minimum(1, (d - t) / .8)
T1, T2, SOFT = rt(6.95 - 1e-3), rt(7.90 - 1e-3), rt(8.60)
for i in range(n):
    t = i * q
    if t > SOFT: break
    if T1 - .05 < t < T1 + .30 or T2 - .05 < t < T2 + .45: continue
    add(t, thump(52, .13), .55); add(t + q / 2, hat, .16); add(t, bass(notes[(i // 2) % 8], q * .45), .28); add(t + q / 2, bass(notes[(i // 2) % 8] + 12 * (i % 4 == 3), q * .45), .22)
    if i % 2: add(t, sn, .34)
for k, ms in enumerate(((57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67))): add(SOFT + k * 1.62, pad(ms, 2.3), .20)
add(rt(11.82), pad((60, 64, 67, 72), 2.6), .26)
mix = out + (M * .55)[:, None]; k = int(L * SR); mix = mix[:k]; f = int(.12 * SR); mix[-f:] *= np.linspace(1, .35, f)[:, None]; mix = np.tanh(mix * 1.05); mix = mix / np.abs(mix).max() * .92
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", os.path.join(R, "blender", "fight_demo", "fight_mix.wav")], input=mix.astype(np.float32).tobytes())
print("mix %.2f s" % (len(mix) / SR), "hits at", [round(rt(h), 2) for h, _ in HITS], "last half second rms %.3f" % np.sqrt((mix[-SR // 2:] ** 2).mean()))
