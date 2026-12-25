---
name: roblox-animation
description: The user's quality bar and recipe for Blender-animated shorts and long-form, taken from the two they like best, the red-string long-form ("Who Is Pulling My String?") and Big Scared (kaiju vs giant hero). Use it when the user types /roblox-animation. Covers moving the model by the hinges of its skeleton, light, sets, cameras, acting, walking, talking, people touching people and objects (punch, block, catch, throw, carry, hand over, help up, high five, fist bump), running while holding or aiming something, a bendy back, shoulders, wrists and toes, swinging coats, motion blur, loose hair and long hair worn down, fights, hit-stop, destruction, clipping checks and render settings, with ready code. Read it BEFORE animating, staging, lighting or rendering any Blender shot for the Roblox shorts or long-form videos, when planning a new short or film, when fixing a shot, and whenever the user says animation looks bad, stiff, flat, empty, cheap or floaty, clips, or asks for "quality", "like the long form" or "like Big Scared".
---

# Roblox animation, film quality

Asked for on 2026-12-24: "I want the quality like the long form and Big Scared." Look at the bar first, every time:
- `references/hinges.jpg`: how the model moves, hinge by hinge, then a punch and a jump. Bones on the long-form cast: `hips`, `chest` (waist), `head` (neck), `arm.R/L` (shoulder), `fore.R/L` (elbow), `hand.R/L` (wrist), `thigh.R/L` (leg), `shin.R/L` (knee), `foot.R/L` (ankle). Boom and Dad only get knees and ankles from `knees.add(c)`: always call it, the user asked for knees. Wren needs `knees.ankles(c)` as well, or her boots tilt into the ground.
- `references/bar_longform.jpg` (30 shots), `references/bar_big_scared.jpg` (27 frames), `references/bar_motion_strips.jpg` (frame by frame).

After making a sheet of your own shots, put it beside these. If yours looks emptier, flatter or stiffer, it is not done.

## When the user types /roblox-animation
- With an idea or a shot: make it, following the work order below. First thing they see: stills of the key poses, not a finished render.
- With a video or picture of a problem: find the shot, fix it, show before and after.
- With nothing: ask in one line what to animate.

## Which film is the model for this shot?
| Shot | Model | Engine, render | Read |
|---|---|---|---|
| Talking, feelings, walking, wonder, horror mood | long-form | EEVEE, 24 fps, ~1 s a frame | `references/acting.md` |
| Fight, giants, monsters, destruction, night city | Big Scared | Cycles GPU, 30 fps, 12-35 s a frame | `references/action.md` |
| Touching, holding, throwing, fist fights, long hair | `demo/fight.mp4` | Cycles, 24 fps | `references/interacting.md` |
| Running, carrying or aiming something, long hair down, any full-body action | `demo/run.mp4` | Cycles, 24 fps | `references/body.md` |
| Light, sets, cameras, for both | both | | `references/look.md` |

## What makes these two look good
1. **Nothing is ever still.** Under every pose run breathing, a weight shift and a small head drift; the camera drifts; something in the air moves (rain, snow, dust, embers). Measured: 0% frozen frames in nearly every shot of both.
2. **Warm against cool in every frame.** A warm key, a cool rim from behind, and often a second coloured rim. Windows and lamps glow orange in a blue night. Night is deep blue or purple, not black.
3. **One bright thing to look at.** A yellow coat in a dark street, a red phone box in grey rain, a glowing visor. Everything else is quieter.
4. **A real place all the way round.** Foreground, the character, middle ground, skyline, sky. Ground under everything. A door or window shows a place, never a flat board.
5. **One huge image per scene.** A wave wall with a whale in it, a moon as wide as the street, a kaiju behind a running crowd. Put a small person in front so the size reads.
6. **Acting hangs on the words.** Gestures, looks and cuts are timed from the recorded words, not from typed-in seconds.
7. **Actions have weight.** Pull back, strike in 2-5 frames, freeze on contact, overshoot, settle. The victim, camera, light, dust and debris all answer on the contact frame.
8. **Clipping is measured, not eyeballed.** Contact sheets miss it.
9. **The whole body takes part.** Back curls, shoulders push, wrists lie flat, heels lift, coats swing late. `body.add(c)` for every character, every time (`references/body.md`).
10. **What is held points where the character looks**, also in the middle of a run. The thing leads, the hands follow.

## Work order
1. **Plan shots from the voice.** For each: what changes, who feels what, the one bright thing, the lens, the depth layers. If a shot has no change, cut it.
2. **Start from code that already works**, listed below. Do not rebuild cast, streets or walk cycles from zero.
3. **Build and light the set empty.** One still per camera. Fix flat or bare frames now.
4. **Block key poses**, 3-5 stills per shot. Is the pose readable as a silhouette? Is the face seen while they speak?
5. **Animate** by turning the hinges (`references/acting.md`, first section) with `scripts/motion.py`: pose + idle + reactions + camera.
6. **Check** (next section), fix, check again.
7. **Preview the whole video** at low quality (about 10 min), with sound, for the user. Final render only after their OK.

## Checks before showing anything
```
S=C:/Users/ASUS/.claude/skills/roblox-animation/scripts
blender -b shot.blend -P $S/touch_check.py -- "Boom_ Aria_" "Boom_slv Boom_coat" frames=1,20,40 base=1 floor=0:Boom_,Aria_
python -I $S/frame_check.py <frames folder or video.mp4>
```
- `touch_check` finds bodies in bodies, hands in clothes, floating and sunk feet. `base` = a frame with a relaxed, clean pose. Check each pair who touch or pass, each hand near a body or prop, at every key pose AND between them. "NOTHING called ..." means a wrong name, so nothing was tested. Depth with 0 crossing faces can be an open mesh: look at it.
- `motion.in_frame` finds cut-off heads. Run it at the first, middle and last frame.
- `frame_check` finds frozen, flat, blown-out, one-colour, too-black, missing and odd frames. Limits come from both films. A warning means look at the shot; a pass does not mean it is good.
- Then look with your own eyes: a sheet of every shot, plus 10-12 frames in a row for each action, at a size where faces and hands can be judged. Ask: does it match the line being said? Would the user say "floating", "clipping", "empty" or "why does it look bad"?

## The code
`scripts/motion.py` (run it alone for a self-test): `keys` curves, `act` three-beat action, `hit` wobble, `hitstop`, `pop`, `idle`, `blinking`, `walk` (driven by distance: feet cannot slide), `mouth_open` / `word_at` from recorded words, `cam` (move + drift + shake + focus), `in_frame`.
`scripts/hinge_render.py` + `scripts/hinge_sheet.py`: draw the skeleton, hinges and turn angles over any list of poses. Use it to check a pose or to show the user how a move works.
`scripts/knees.py`: `add` (knees for Boom and Dad and rectangular legs, nothing saved over), `straight` (only the legs), `ankles` (Wren), `plant`, `free`, `rest_on_floor`, `bend`.
`scripts/interact.py`: `reach`, `strike`, `press`, `meet`, `follow`, `two_hands`, `toss`, `blend`, `look_at`, `Steps` (feet that step, never slide), `fit` (how far apart to stand), `contact`, `seen_gap` (the gap a viewer sees between two hands). Read `references/interacting.md` first.
`scripts/hair.py`: girls' hair is **stiff, no hair physics**: `Tails` (pigtails, ribbons) and `Down` (long hair worn down) keep their shape, follow the head and only give way so nothing goes through. `freeze` (done by `body.add`) stops wind and sway. `physics=True` only when the user asks for moving hair.
`scripts/body.py`: `add` (bendy back, shoulders, wrists, toes), `curl`, `shoulder`, `wrist`, `flat`, `roll`, `squash`, `Loose` (coats, boys' short hair, free hands), `light` (fast posing). `motion.go` = a whole running body. `interact.hold` / `points_at` = guns, torches, swords.
`scripts/pop_check.py` finds joints that snap. `scripts/white_box.py` a plain white studio for tests. `scripts/clean.py` takes noise out of finished frames.
`scripts/look.py`: `grade`, `rig` (night_city, night_room, morning, horror, forest), `suns`, `sky`, `face_fill`, `wet`, `final_eevee`, `final_cycles`.
```python
import sys; sys.path.insert(0, r"C:\Users\ASUS\.claude\skills\roblox-animation\scripts")
import motion as M, look, touch_check
# the cast, with knees:
sys.path.insert(0, r"C:\Users\ASUS\RobloxShorts\story_string\anim"); import lib, knees
C = lib.load(("Boom",)); lib.tidy(); boom = knees.add(C["Boom"]); import body as BD; BD.add(boom)
```
The originals under `C:\Users\ASUS\RobloxShorts` (copy from them, never change them for a new video):
| Need | File |
|---|---|
| Whole film engine: shots as functions, clipping, render queue | `story_string/anim/film.py`, `lib.py`, `clip.py`, `queue.sh`, `job.sh` |
| Shots to learn from | `story_string/anim/shots/s03.py` (table talk), `s09.py` (being pulled), `s08.py` (wonder) |
| Rigged cast and outfits | `story_string/anim/cast.blend`, `cast_*.blend` |
| Finished places | `story_string/anim/set_*.blend`; how they are built: `story_string/world/kit.py`, `world/places/` |
| Timing a film from recorded lines | `story_string/anim/timeline.py` |
| Fight: clip mixing, hits, dust, cameras | `blender/pov16/clips16.py`, `build16.py` |
| Breaking buildings, fire, neon, wet streets | `blender/pov16/destroy16.py` |
| Acting kit for the blocky cast, joined hands | `blender/pov16/kit16.py`, clothes `cloth16.py` |

## What the user has rejected (do not repeat)
- Floating towers, boxes, feet or people; anything with no ground under it.
- Clipping of any kind: hands in clothes, hair through sleeves, legs through skirts, a shoulder in a chin.
- Empty rooms and streets, flat boards for sky or doors, one blue-grey tone.
- A slow approach before the hook. The hit lands within half a second and is over about 1 s later.
- Silent, empty stretches. Someone speaks, or something happens.
- Shots zoomed in too far; wavy "uwu" worried mouths (use a real frown); half-shut sad eyes that look bored; curled claw hands.
- A gun or tool that points the wrong way while running (it was stuck to the hand).
- Hair physics on girls: hair that swings, trails, bounces or blows about "like crazy". It is stiff and moves only with the head. (The two demo videos still have the old swing. Do not copy it.)
- Cone legs ("Dont like this cone"): trousers that get wider toward the shoes. Legs are rectangular blocks, the same width from hip to ankle. `knees.add(c)` does it; without knees call `knees.straight(c)`. Always when the long coat is swapped for a short jacket or uniform.
- Stiff monsters. Read `blender-creature-animation` too for any creature.
- 720p finals. Finals are 1080p.

## Weak spots in the two films (match the rest, not these)
- Big Scared, crossed-arms suit shot: one pose for 4 s with only the camera moving. Give a hold a head turn, a look or a shift every 1-2 s.
- Big Scared, school hallway and classroom: pale bare walls. Add posters, bags, people, window light.
- Long-form, daytime beach: washed out. Deepen the sky, use a stronger sun and a coloured shadow side.
- Long-form, close-ups: big block hands near the lens cover the picture. Lower the hand or widen.

## Machine rules
- Never two big GPU renders at once. If another chat is rendering, use the CPU (`final_cycles(gpu=False)`) and say so.
- Scripts go in files; never pipe Python into `python -`. Renders skip finished frames so they can restart.
- Keep the old version of every output. Posting needs the user's OK.

House rules for story, voice, captions and hooks are in `roblox-story-shorts`.
