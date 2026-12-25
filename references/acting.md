# Acting: talking, feeling, walking (from the long-form)

Each shot is one function: `frame(t)` sets the whole pose for that moment from curves. No hand-placed keys scattered over the timeline, so a change is one number.

```python
def frame(t):
    u = M.keys(t, (w_look - .2, 0), (w_look + .4, 1))          # w_look = M.word_at(words, "gone")
    i = M.idle(t, "Boom")
    chest = 3 + i["chest_nod"] + 4 * u;  head_turn = 18 * u + i["head_turn"]
    mouth = "shock" if M.mouth_open(words, t) else "sad"
```

## Move the model by its hinges
See `hinges.jpg`. Never slide or key a mesh: turn bones, and the body, clothes and hair follow. The long-form cast has these hinges, each carrying everything after it:

`root > hips > chest (waist) > neck > head`, `chest > arm (shoulder) > fore (elbow) > hand (wrist)`, `hips > thigh (leg) > shin (knee) > foot (ankle)`. Mom and Wren have knees in the file; Boom and Dad get the same ones from `knees.add(c)` right after `lib.tidy()`.

`c.rot(bone, x, y, z)` turns a bone about the character's own axes, in degrees:
| Turn | Body and head | Arms and legs |
|---|---|---|
| x | + leans forward | - swings forward, + swings back; elbow bends with - |
| y | tilts to a side | moves the arm away from the body (right arm +, left arm -). Past 90 degrees forward it flips: with arms overhead use right -, left +, or the hands go into the head |
| z | turns left or right | twists |

- Force travels outward: hips, waist, shoulder, elbow, wrist, each starting 1-2 frames after the one before. All at once looks like a robot.
- The punch in the picture: hips -12 to +14, waist -26 to +26, shoulder +34 to -96, elbow -88 to -4. The waist and hips do half the work; the other arm pulls back as the fist goes out.
- The neck turns against the chest, so the eyes stay on the target.
- **Knees, foot on the ground** (the default): only move the hips or `ik_foot`, and the knee bends by itself. Hips down 9 cm bends it about 60 degrees, 18 cm about 90.
- **Knees, leg in the air:** `knees.free(c, "R", hip, knee, ankle)` in degrees. Running, front leg 58 / 75, back leg -28 / 62. Sitting 84 / 84. Go back with `knees.plant(c, "R")`.
- **Kneeling, landing, tiptoe:** call `knees.rest_on_floor(c)` last, so nothing floats or sinks.
- Knees are never locked: stand with 5-15 degrees. A punch, a push, a catch, a scare all start with the knees bending 20-45. A jump: crouch 80, push straight, tuck 80, land 90, rise.
- Long coats: the hem follows the legs and lies on the thighs. Look at high knee lifts from the front; the inner corner of the thigh can just show at the hem.
- Hands that hold or touch something: `ik_hand` with influence 1, so the hand stays while the body moves.
- Other rigs have other bone names: print them before posing.

## Under every pose
- Idle runs from the first to the last frame, with its own seed for each character, so two people never breathe together.
- Blinks about every 3 s, 0.13 s long, and on fast head turns.
- **Girls' hair is stiff: no wind, no swing** (`hair.freeze`, done by `body.add`). Hem, scarf and boys' hair move with a noise wind: about 0.05 indoors, 0.12 outside, 1 in a storm. Faster just after a hit.
- Lean the chest first; the head gives back about a third of the lean so the eyes stay level.

## Thinking before doing
Eyes move first, the head 2-4 frames later, then the chest, then the arm. A listener reacts while the other still speaks: a small nod, a look down, a held breath. The order of head, chest and arm is most of the difference between a person and a puppet.

- **Turns:** 10-14 frames with a small dip of the head in the middle.
- **Emphasis:** on the stressed word a nod of 4-8 degrees, a hand raised, or a lean. One per sentence, not on every word.
- **Holds:** after a hard line, 1-2 s with only breathing, eyes and camera. That is when it hurts.
- Amounts: a normal look 12-25 degrees, a slump 10-14 forward with the head down, a shock back 5 with the head up 20-26.

## Faces
- Eyes and mouth change apart. Mouth: one flap per syllable, between an open and a closed picture that both fit the feeling (sad: "shock" / "sad"; loud: "scream" / "worried"; calm: "happy" / "neutral").
- Eyes look at something: the person, the string, the floor. Shift the look before the head turns.
- The face changes ON the word that hurts, not at the start of the line.
- Use worried or scared eyes for sadness; the half-shut sad ones look bored. Frown, never the wavy mouth. Tears are small and lie on the cheek.
- While a character speaks we see their face.

## Hands and touching
- Block hands sit beside the bone. Aim the palm, not the bone (`hand`, `grab`, `palm`, `rest_on` in film.py and s11.py).
- Solve contact at the moment it happens: pose both, measure the gap between the two grips, move one body by that gap (`join` in kit16.py). Keep it solved for every frame of the hold.
- Fingers or blocks touch the surface: no gap wider than 1 cm, no more than 2 cm inside.
- Raised arms swing outward past the head. Hanging hands stay outside skirts and coats.
- Legs are rectangular blocks, never cones. `knees.add(c)` straightens them, and with a short jacket the knee gets a square corner when it bends. For someone who mostly sits: `knees.add(c, soft=.03)`. Take coat tails and bags out of `c.objs` first. Call it before posing, because it resets the pose.
- Sitting people sit ON the chair, one each, feet on the floor. Add knees before anyone sits or kneels.

## Walking
- `M.walk(distance)`: feet come from the distance travelled, so they cannot slide. Ease the distance to start and stop; fade the swing with speed.
- Body: hips turn 6 degrees and the chest 9 the other way, sway 2, arms 26, elbows 10. Run: lean 5-6 more, elbows 40, a hop between steps.
- Sad: shorter steps, arms 10, head down 15. Scared: quick short steps, looking back.
- Uneven ground: feet and body follow the ground height under them (`path_z`).
- Face the way they travel. People walked backwards once; check it.

## Pulled, falling, flying
Body trails behind the point that is pulled: arm first, then chest, legs last, swinging 8-10 degrees. The line snaps tight one frame before the body moves. Then a camera kick.

## Voice and sound
Voices are recorded first; `timeline.py` turns lines and pauses into shot lengths. Leave 0.2-0.5 s before a line, 0.5-2 s after a heavy one. A sound under every visible contact: cloth, step, cup, string. Music to the last frame.
