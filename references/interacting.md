# People touching people and things (and pigtails)

Model to look at: `demo/fight.mp4` (14 s: blocks, duck, body blow, crate lifted, thrown, caught and thrown aside, a spin, a caught fist, a knockout, help-up, fist bump). Its code is `examples/fight/`; the smallest working example is `examples/high_five.py`. Code used: `scripts/interact.py`, `scripts/hair.py`, `scripts/knees.py`.

## The idea
Never type in a hand position and hope. Solve every contact on the real meshes, then measure it. `reach` tells how far a hand missed: over 1 cm means it cannot get there, so **move the body** (step in, lean, turn the shoulder forward). Never stretch the arm or leave the gap.

## Order inside one frame
1. Pose BOTH bodies: place, hips, chest, feet (`Steps.put`). 2. `look_at`. 3. Work out the prop's matrix. 4. The hand that leads. 5. The hand that follows. 6. Hair last.

## Which call
| Moment | Call | Watch out |
|---|---|---|
| Hand on a thing or a person | `reach(c, s, point, normal)` | with `normal` the block's face touches the surface; without it the middle goes there |
| Punch, shove, pat, tap | `strike(c, s, guard, other, aim, u)` | u: -1 wound up, 0 guard, 1 touching. It cannot go in |
| Punch on a blocked hand | `press(c, s, guard, outside(other, "L", ax), ax, u)` | |
| High five, fist bump, handshake | `meet(a, "R", b, "R", point, axis)` | both arrive on the same frame |
| Caught fist, helped up, led by the hand | leader: `reach`; other: `follow(c, s, leader, ls, axis)` | one leads, one follows. Two hands sent to the same point drift 3 cm apart. `follow` measures to the leader's real surface every frame, because a held fist rolls |
| Box in both hands | `two_hands(c, M, width)` | the BOX leads. Fix its matrix to the CHEST bone, about .41 m in front, not to the feet: leaning then cannot pull it out of reach |
| Cup, phone, small thing in one hand | `off = grab(c, s, M)` once, then `in_hand(c, s, off)` | only things that may turn with the hand |
| Gun, sword, torch, camera, anything that must POINT somewhere | `hold(c, thing, "ready" / "aim" / "low", target)` | the thing leads, both hands follow. Never fix it to the hand: see `references/body.md` |
| Pick up, put down, hand over | `blend(A, B, u)` between the two matrices | both hold it for 3-6 frames; the giver lets go last |
| Throw and catch | `toss(p0, p1, t0, t1, t)` | read p0 and p1 from the posed bodies at those times, then it leaves and lands exactly in the hands |
| Drop | `drop(z0, z1, t0, t)` | |
| Circling, being pushed, charging | `Steps(pos, yaw, t0, t1, stance)` | feet plant and step by themselves, no sliding |
| How far apart to stand | `fit(miss, near, far)` | find it, do not guess. Good values here: straight punch 1.2-1.3 m, body blow .9, caught fist .96, knockout .76, fist bump .76 |

## Timing
- Look first (4-8 frames), then the hand goes, then the body.
- Before a hit: wind up 4-6 frames, travel 2-3. The hit freezes 2 frames for a tap, 4-6 for a big one, 8 for the last one. Dust, coats and camera shake keep moving through the freeze.
- The other person always answers on the contact frame: head snaps, chest folds, a step back. Then they recover at their own speed.
- Weight shows in the body: knees bend BEFORE a box comes up, the chest leans back while it is held, and a caught box pushes the catcher down and back.
- Whoever is not fighting is still acting: braced, amazed, cheering.

## Traps (all of these happened)
- **A measured gap of 0 that looked like 3 cm.** Two tilted blocks can share one corner and still look apart. `contact` says 0; `seen_gap(c, s, lead, ls)` gives the gap on the line between the two hands, which is what the viewer sees. Aim for -0.5 to +0.7 cm on every frame of a hold, and zoom into the picture as well.
- **Cold starts.** A render or pose part that starts in the middle of an action can put arms and legs in a wrong solution for its first frame. Pose the 3 frames before it first.
- **Neighbours are not checked by themselves.** Name the furniture too: the crate stack beside the lifted crate and a thrown crate left hanging in the air were both missed until they were looked at.
- **The end of the scene.** Friends facing each other show two backs. After the last touch let both turn their heads to the lens and smile, and frame everybody.
- **A sleeve in front of the hands.** In a help-up, put the camera on the side where the gap between the two bodies is open.
- **Backs to the camera.** Two people facing each other show no faces. Turn both 20-25 degrees to the camera (yaw 66, not 90) and let the head do 60% of the look.
- **Arms in the way.** Before a body blow or knockout, throw the victim's arms wide open. It looks better and nothing overlaps.
- **Hand paths.** Contact frames can be clean while the frame before is not. Check every frame from 3 before to 3 after each contact.
- **Letting go.** At release each hand starts from where it touched, not from the shared point, or they jump into each other for one frame.
- **Guard and rest points belong to a body.** Wren's shoulders are far narrower than Boom's: rescale the points (`q_` in the example).
- **Wren's boots** were fixed to her shins and dug 4 cm into the ground: `knees.ankles(c)`.
- **Neck in the collar** shows up in `touch_check` on Boom and is how he is built. Compare with a clean pose.

## Pigtails and ribbons: stiff
**No hair physics on girls** (the user, 2026-12-25). `hair.Tails` keeps each lock in its shape on the head and only moves it aside where it would go through the head, coat, arms or the other person. `demo/fight.mp4` was made with swinging pigtails: do not copy that part.
```python
import hair
T = hair.Tails(wren, [["Wren_twin-1"], ["Wren_twin1"], ["Wren_tieEnd-1_0"], ["Wren_tieEnd-1_1"], ["Wren_tieEnd1_0"], ["Wren_tieEnd1_1"]])   # standing pose, once
T.apply([enemy])                       # every frame, after the bodies, in any order
```
- Long hair worn down is something else: `hair.Down`, in `references/body.md`.
- Only if the user asks for swinging hair: `Tails(..., physics=True)`, then `T.settle([enemy])`, `T.step(1 / 24, [enemy])`, `T.apply()`. That needs every frame in order. For parallel renders: collect `T.poses(...)` in parts, run the hair once over them, save `T.state()` per frame, then `T.load(state); T.apply()`.
- With physics, pose files must be newer than the choreography. Refuse old ones: stale parts mix two versions and look like hair popping.
- With physics, softer or stiffer: `stiff` .10 loose, .16 normal, .3 tight. `wind=(x, y, 0)` for a breeze.
- Check: `touch_check` with the locks against `Wren_mesh`, `Wren_coat` and the enemy. About 1.2 cm where the lock is tied to the head is the original model.

## Passing marks
Contacts: seen gap under 1 cm, depth under 2 cm (corners of two gripping hands up to 3 cm) (a fist may press 2 cm into a coat). Everything else under 1 cm. Soles 0-3 mm above the ground. Then look at 10 frames in a row around each contact, and at the whole film with sound.
