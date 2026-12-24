# A body that bends, running with something in the hands, long hair down, the white box

Model to look at: `demo/run.mp4` (8 s) and `demo/old_vs_new.mp4` (the same fight with and without all this). Code: `examples/run/run.py`, `examples/fight/`. Tools: `scripts/body.py`, `motion.go`, `interact.hold`, `hair.Down`, `scripts/pop_check.py`, `scripts/white_box.py`, `scripts/clean.py`.

## The bendy body
The cast files stay as they are. The extra joints are added when a scene loads:
```python
import body as BD
knees.add(boom); knees.ankles(wren); BD.add(c)          # for every character, once, right after loading
```
| Joint | Call | Use it for |
|---|---|---|
| Back | `BD.curl(c, deg)` | + curls forward (blow in the belly, sadness, sneaking), - arches (wind-up, pride, a jump) |
| Shoulders | `BD.shoulder(c, "R", up, fwd)` | shrug, a punch that comes from the shoulder, a hug. `reach` moves it by itself when a target is far |
| Wrists | `BD.wrist(c, s, bend, side, twist)`, `BD.flat(c, s, n, part=...)` | a palm lying flat on what it touches |
| Toes | `BD.roll(c, s, heel)` | pushing off, the back foot of a punch, tiptoe. After the foot is placed |
| Whole body | `BD.squash(c, k)` | .90-1.08. Squeezed on a landing or a hit, stretched in a leap. One or two frames |
| Coat, short hair, free hands | `BD.Loose` | they trail and settle by themselves: `sample` each frame, `step` in order, `apply` |

- `BD.light(CAST)` before posing (3 times faster), `BD.light(CAST, False)` before a clipping check.
- Name ONE side of the hand for each hold: `part="knuckles"` for a fist, `part="inside"` for a palm. With "the nearest side" the hand flips over in the middle of a move.
- `pop_check.Pops().add(f, chars)` each frame, then `.report(cuts)`: finds a wrist or elbow that snaps. Above about 40 degrees in one frame, look at it. Real punches and fast running knees also show up; a hold must not.

## Walking and running
`motion.go(c, pos, yaw, dist, stride, run, ...)` poses the whole body for a frame from the distance travelled: hips, chest, head, feet with heels and toes, free arms. Stride .58 for Wren, .74 for Boom. Fade it in and out over .3 s, lean back while braking.

## Holding something while running (the user's complaint: "it just goes the wrong direction")
**Never fix a gun, sword, torch, camera or umbrella to the hand.** The hand turns with every arm swing, so the thing points at the floor, then at the sky. Turn it round: **the thing leads, both hands follow.**
```python
M.go(c, pos, yaw, dist, run=1, arms="", chest=(0, 0, I.BLADE["aim"]))     # arms="" : no swinging arms, and a quieter chest
I.look_at(c, target)
I.hold(c, GUN, "aim", target, fore=(0, -.25, .05), grip=(0, .005, -.02))  # places GUN, then puts both hands on it
I.points_at(GUN, target)                                                  # how many degrees it is off. Aim: under 1
```
- `HOLDS`: `"ready"` = across the chest, muzzle up (running), `"aim"` = at the target, `"low"` = resting. Between two of them: `how=("ready", "aim", u)`, u from 0 to 1 over .3 s.
- The thing is built with the grip at its origin, the front towards -Y, the top towards +Z.
- Aiming turns the chest about 40 degrees sideways (`BLADE`). That is how people really aim, and otherwise the short left arm cannot reach the front.
- `sway` adds a small bob from the steps, `kick` 0..1 the recoil: 1 on the shot, gone after 4 frames.
- Wide sleeves: hold it near the end of the fist (`tip`), keep the stock short and the body slim.
- Turn the head first, then the thing, then the feet.

## Long hair worn down
```python
H = hair.Down(wren, ["WrenDown_hair"])        # standing pose, once
H.settle(); H.step(1 / 24); H.apply()         # in order, after the body. state() / load() for rendering in parts
```
- **Stiff by default. Leave it so.** The user saw a soft version and said "just make it stiffer, it just goes on like crazy". Hair that keeps flying about pulls the eye off the acting. It should trail a little in a run, come round a moment late in a turn, and be quiet about half a second after a stop.
- Knobs: `swing` stiffness (2.3), `damp` how soon it is quiet (.62), `most` how far the ends go (.22 of the length), `late` how far they lag in a turn (20 degrees). A big wind shot: `most=.4`, `swing=1.6`, for that shot only.
- Do not simulate long loose hair as chains of points (`Tails` is for pigtails and ribbons). Tried: the ends crumple on the shoulders and the thin front locks tear into wires. `Down` bends the whole mesh along one smooth curve.
- Elbows swing back into it. The hair goes over them, always outwards, with a soft slope. Also give her `go(..., swing=.6)`.
- The thin front locks cannot be pushed far: they tear into wires. Keep the arms out of them instead: once she stands, let the arms hang (arm +4, elbow -7), hands not in front of the belly.
- `touch_check` says 12-19 cm for this hair against her coat. That is how the model is built (13 cm standing still). Judge it by close-ups from the front, the back and both sides.

## The white box
For looking at movement, testing a contact, or old against new: `white_box.make(sc, keep, floor)` after everything exists. Hides the set (deletes nothing), white floor that melts into white air, soft light. Not for a finished short: those need a real place.

## Motion blur
Render 2-6 slices between a frame and the next half frame, average them (`blurred()` in both examples; more slices when hands or feet move further on the picture). Give each slice its own `cycles.seed`, no denoising from 4 slices up, then run `clean.py` once over the finished frames. Denoising every slice took longer than the render itself.
