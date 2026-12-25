# roblox-animation

A Claude Code skill for film-quality, Roblox-style animation in Blender. It teaches Claude how to move blocky characters like people, make them touch each other and hold things without clipping, light and film a scene, and check the result before anyone sees it.

![Fist fight preview](demo/fight_preview.gif)

**[Watch the fight with sound (14 seconds)](demo/fight.mp4)** · **[Old and new side by side](demo/old_vs_new.mp4)** · **[Running with a blaster (8 seconds)](demo/run.mp4)**

The demos are in a plain white box on purpose, so you only look at the movement.

## Contents
- [What it can do](#what-it-can-do)
- [How to use it](#how-to-use-it)
- [The skills, one by one](#the-skills-one-by-one)
- [How a shot gets made](#how-a-shot-gets-made)
- [The checks](#the-checks)
- [Code example](#code-example)
- [All the tools](#all-the-tools)
- [What is in this repo](#what-is-in-this-repo)
- [Setup](#setup)
- [Limits](#limits)

## What it can do

![Key moments from the fight](demo/moments.jpg)

| Skill | Examples |
|---|---|
| **Body movement** | punches, jumps, running, sitting, kneeling, with real knees and ankles, a back that bends, shoulders, wrists and toes |
| **Running while holding something** | a blaster, torch, sword or camera that keeps pointing the right way |
| **Person to person** | punch, block, catch a fist, high five, handshake, fist bump, help someone up, lead by the hand |
| **Person to object** | pick up, carry, throw, catch, hand over, put down, hold a cup or a phone |
| **Hair** | stiff pigtails, ribbons and long hair that keep their shape and give way to arms and shoulders |
| **Coats and blur** | coat hems that follow late, and real motion blur on fast moves |
| **Acting** | talking, listening, thinking, crying, shock, breathing, blinking |
| **Walking** | feet that step and never slide, including while circling or being pushed |
| **Fights and giants** | wind-up, hit-stop, knockback, camera shake, dust, breaking buildings |
| **Light and sets** | night city, rooms, forest, beach, storm, wet streets, fog and depth |
| **Cameras** | moving shots, focus, framing, shake, cuts on the action |
| **Quality checks** | finds clipping, floating feet, cut-off heads, and frozen or flat frames |

## How to use it

Start a new chat in Claude Code and type `/roblox-animation`, with or without an idea:

```
/roblox-animation two friends argue over an umbrella, then share it
/roblox-animation fix the clipping in this shot
/roblox-animation make this walk look sad
```

- **With an idea or a shot:** you first see still pictures of the main poses, then a low-quality preview of the whole video. The final render waits for your OK.
- **With a video or picture of a problem:** it finds the shot, fixes it, and shows before and after.
- **With nothing:** it asks what you want to animate.

Claude also loads the skill by itself when you ask for Blender animation, or say that something looks stiff, floaty, empty or clips.

## The skills, one by one

### 1. Moving the body by its hinges

![Moving the model by its hinges](references/hinges.jpg)

A character is never slid or bent as a lump. Claude turns the joints of a skeleton, and the body, clothes and hair follow:

`hips > waist > neck > head`, `waist > shoulder > elbow > wrist`, `hips > leg > knee > ankle`

- Force travels outward: hips first, then waist, shoulder, elbow and wrist, each a frame or two later. All at once looks like a robot.
- Knees bend by themselves when the hips drop, while the feet stay planted.
- Legs are rectangular blocks, the same width from hip to ankle, with a square knee when the jacket is short.
- Characters built without knees get them when they are loaded. The original model file is not changed.

Guide: [references/acting.md](references/acting.md) · Code: `scripts/knees.py`

### 2. Person to person

- Hands are placed on the **real surface** of the other person, on every frame of the contact.
- One person leads and the other follows. When someone is pulled up, the hand being held stays on the hand that pulls.
- Claude works out how far apart two people must stand to really reach each other, instead of guessing.
- The person who gets hit reacts on the exact frame of the hit.

Guide: [references/interacting.md](references/interacting.md) · Code: `scripts/interact.py`

### 3. Person to object

- **The object leads and the hands follow**, so a box cannot slip or shake in someone's arms.
- Thrown things fly in a true arc: they leave one pair of hands and land in the other on the right frame.
- Weight shows in the body: knees bend before a box comes up, and a catch pushes the catcher back.

Guide: [references/interacting.md](references/interacting.md) · Code: `scripts/interact.py`

### 4. Hair that stays in place

![Stiff pigtails: standing, spinning, tilting her head, arms up](demo/pigtails.jpg)

Girls' hair is stiff on purpose. Hair that keeps flying about pulls your eye off the acting.

- **Pigtails and ribbons** keep their shape and turn with the head.
- **Long hair** follows the head at the top and lies on her back below. It leans and turns with her, and stops the moment she stops.
- **Nothing goes through it:** hair moves aside for arms, shoulders, the coat and other people.
- There is no wind or sway, and nothing to simulate first.

![Stiff long hair: running from the front, side and back, then standing](demo/long_hair.jpg)

If one shot really needs moving hair, `physics=True` switches the swing on.

Code: `scripts/hair.py`

### 5. A body that bends

[Old and new side by side](demo/old_vs_new.mp4): the same fight, first with a stiff body, then with this.

- The back curls and arches, the shoulders push into a punch, the wrists lie flat on what they touch, and the heels lift.
- Bodies squeeze a little on a hit and stretch in a leap.
- Coat hems, boys' short hair and free hands follow a moment late.
- Fast moves get real motion blur.
- The characters themselves are not changed. The extra joints are added when a scene loads.

Code: `scripts/body.py`

### 6. Running while holding something

![A blaster while running: wrong and right](demo/hold.gif)

If a blaster is stuck to the hand, it swings with the arm and points at the floor, then at the sky. Here it is the other way round: **the blaster points where the character looks, and both hands follow it.**

- Three ready-made holds: across the chest, aiming, and lowered. It moves smoothly between them.
- The chest turns sideways to aim, as people really do.
- It bobs a little with the steps and kicks back on a shot.
- Works for torches, swords, cameras, umbrellas and boxes too.

Code: `hold` and `points_at` in `scripts/interact.py`, `go` in `scripts/motion.py`

### 7. Acting and faces

- Eyes move first, then the head, then the chest, then the arm. That order makes it look like a thought.
- Gestures, looks and cuts are timed to the recorded words.
- Breathing, blinking and small weight shifts never stop, and each character has their own rhythm.

Guide: [references/acting.md](references/acting.md) · Code: `scripts/motion.py`

### 8. Fights, giants and destruction

| Moment | What happens |
|---|---|
| Wind-up | weight goes back and the chest twists away |
| Strike | 2 to 5 frames, hips first and fist last |
| Contact | the fist touches the surface, and time almost stops for a few frames |
| Reaction | head snaps, body follows, camera shakes, light flashes |
| After | the attacker carries through and settles, dust rises, debris falls |

Giants move slower, with cars, windows and people nearby to show their size.

Guide: [references/action.md](references/action.md)

### 9. Light, sets and cameras

- A warm light against a cool light in every frame, and one bright thing to look at.
- Depth in layers: something close, the character, the middle, the skyline and the sky.
- The camera always moves a little, and the focus follows the story.
- Light settings for eight kinds of place and lens settings for five kinds of shot, taken from finished films.

Guide: [references/look.md](references/look.md) · Code: `scripts/look.py`

### The quality to match

New shots are compared with these two films. If they look emptier, flatter or stiffer, they are not done.

| "Who Is Pulling My String?" (story) | "Big Scared" (giant fight) |
|---|---|
| ![Long-form shots](references/bar_longform.jpg) | ![Big Scared shots](references/bar_big_scared.jpg) |

## How a shot gets made

1. **Plan** each shot from the voice: what changes, who feels what, and the one bright thing.
2. **Start from code that works**, not from zero.
3. **Build and light the set empty**, and fix flat frames now.
4. **Pose the key moments** as stills.
5. **Animate** the body, the contacts, then the camera.
6. **Check, fix, and check again.**
7. **Preview** the whole video with sound. The final render comes after your OK.

## The checks

| Check | What it finds | Target |
|---|---|---|
| `touch_check.py` | bodies, clothes and objects inside each other, floating or sunk feet | under 1 cm, or 2 cm where a fist presses into a coat |
| `seen_gap` in `interact.py` | the gap a viewer really sees between two hands | under 1 cm |
| `points_at` in `interact.py` | how far a held thing points away from its target | under 1 degree while aiming |
| `pop_check.py` | wrists, elbows and knees that snap from one frame to the next | none in a hold |
| `in_frame` in `motion.py` | cut-off heads and hands | none |
| `frame_check.py` | frozen, flat, too dark, burned-out or odd frames | inside the range of the two films |

Numbers are not enough, so Claude also looks at the frames around every contact. In the fight demo, one measurement said two hands were touching while the picture showed a gap. That is why `seen_gap` exists.

## Code example

Two characters high five, then one spins with stiff pigtails. This is [examples/high_five.py](examples/high_five.py):

```python
import sys
sys.path.insert(0, r"C:\Users\ASUS\.claude\skills\roblox-animation\scripts"); import motion as M, interact as I, hair
sys.path.insert(0, r"C:\Users\ASUS\RobloxShorts\story_string\anim"); import lib, knees
C = lib.load(("Boom", "Wren")); lib.tidy()
boom, wren = knees.add(C["Boom"]), C["Wren"]; knees.ankles(wren)

def high_five(distance):
    boom.reset(); boom.place((-distance / 2, 0, 0), 66); boom.rot("chest", 0, 0, 20)      # turned to the camera, right shoulder forward
    wren.reset(); wren.place((distance / 2, 0, 0), -66); wren.rot("chest", 0, 0, 20); I.upd()
    return max(I.meet(boom, "R", wren, "R", (0, -.20, 1.10), (1, 0, 0)))      # how far the worst hand missed, in metres

distance = I.fit(high_five, .5, 1.6)                          # the furthest they can stand and still really touch
print("stand", round(distance, 2), "m apart, missed by", round(high_five(distance), 4), "m, visible gap", round(I.seen_gap(boom, "R", wren, "R"), 4), "m")
wren.reset(); wren.place((0, 0, 0), 0); I.upd()
tails = hair.Tails(wren, [["Wren_twin-1"], ["Wren_twin1"]])
for f in range(24):
    wren.place((0, 0, 0), 15 * f); I.upd()                    # she spins once
    tails.apply()                                             # stiff: it turns with her and goes through nothing
print("hair followed for 24 frames")
```

It prints:

```
stand 0.64 m apart, missed by 0.0036 m, visible gap 0.0054 m
hair followed for 24 frames
```

Check a finished scene or video:

```
blender -b shot.blend -P scripts/touch_check.py -- "Boom_ Wren_" frames=1,20,40 base=1 floor=0:Boom_,Wren_
python -I scripts/frame_check.py video.mp4
```

`base=1` is a frame with a clean, relaxed pose to compare with. The names in quotes are how the objects' names begin.

## All the tools

<details>
<summary><b>interact.py</b>: touching, holding, throwing</summary>

| Function | What it does |
|---|---|
| `reach` | puts a hand on a point or surface, and says how far it missed |
| `strike` | punch, shove, pat or tap that stops at the surface |
| `press` | moves a hand to a known contact, such as a blocked fist |
| `meet` | high five, handshake, fist bump |
| `follow` | keeps one hand on another: pulled up, led, held back |
| `two_hands` | both hands flat on the sides of a box |
| `grab`, `in_hand` | holds a cup or a phone in one hand |
| `hold`, `turn_to`, `points_at` | a blaster, torch or sword that points where it should, with both hands on it |
| `blend` | passes a thing from one person to another |
| `toss`, `drop` | a true throw, and a fall with small bounces |
| `look_at` | turns the head to a point |
| `Steps` | plants the feet and steps when the body moves on |
| `fit` | finds how far apart two people should stand |
| `contact`, `seen_gap` | measures a touch |

</details>

<details>
<summary><b>hair.py</b>: stiff hair</summary>

| Function | What it does |
|---|---|
| `Tails` | sets up the pigtails, ponytails or ribbons of one character |
| `Down` | sets up long hair worn down |
| `apply` | puts the hair on the head for this frame, clear of bodies and arms |
| `freeze` | stops wind and sway in a girl's hair (`body.add` does it by itself) |
| `settle`, `step`, `poses`, `state`, `load` | only for swinging hair, with `physics=True` |

</details>

<details>
<summary><b>body.py</b>: back, shoulders, wrists, toes, coats</summary>

| Function | What it does |
|---|---|
| `add` | gives a character the extra joints when the scene loads |
| `curl` | bends the back forward or arches it |
| `shoulder` | shrugs, or pushes the shoulder into a punch |
| `wrist`, `flat` | turns the hand, or lays it flat on a surface |
| `roll` | lifts the heel while the toes stay down |
| `squash` | squeezes or stretches the body, same volume |
| `Loose` | coat hems, boys' short hair and free hands that follow late |
| `light` | makes posing about three times faster |

</details>

<details>
<summary><b>knees.py</b>: legs</summary>

| Function | What it does |
|---|---|
| `add` | gives a stiff-legged character knees, ankles and rectangular legs |
| `straight` | only makes the trousers rectangular |
| `ankles` | makes boots follow the foot, so soles stay flat |
| `plant`, `free` | foot fixed to the ground, or leg in the air |
| `rest_on_floor` | stops a body floating or sinking when kneeling, landing or falling |
| `bend` | tells how far a knee is bent |

</details>

<details>
<summary><b>motion.py</b>: timing, acting and camera</summary>

| Function | What it does |
|---|---|
| `keys` | a smooth curve through times and values |
| `act` | an action in three beats: pull back, go, settle |
| `hit`, `hitstop`, `pop` | wobble after a blow, freeze on contact, springy growth |
| `idle`, `blinking` | breathing, small shifts and blinks |
| `walk` | a walk or run driven by distance, so feet cannot slide |
| `go` | the whole walking or running body for one frame, heels and toes included |
| `word_at`, `mouth_open` | gestures and mouths timed to the voice |
| `cam`, `in_frame` | a moving camera, and a check that nobody is cut off |

</details>

<details>
<summary><b>look.py</b>: light and render</summary>

| Function | What it does |
|---|---|
| `rig` | stage lights for night city, night room, morning, horror or forest |
| `suns`, `sky`, `face_fill` | sunlight, a graded sky, a soft light for close-ups |
| `wet` | a rainy, shiny street |
| `grade` | the colour finish of the two films |
| `final_eevee`, `final_cycles` | render settings: fast, or ray-traced |

</details>

<details>
<summary><b>Checks and pictures</b></summary>

| Script | What it does |
|---|---|
| `touch_check.py` | measures clipping and floor contact |
| `frame_check.py` | compares a render with the two films |
| `pop_check.py` | finds joints that snap |
| `white_box.py` | a plain white studio, for looking at movement only |
| `clean.py` | takes the noise out of finished frames, once per frame |
| `hinge_render.py`, `hinge_sheet.py` | draw the skeleton and its turns over any poses |

</details>

## What is in this repo

```
SKILL.md         the recipe Claude reads first
references/      the guides, and the pictures to match
scripts/         the tools
examples/        high_five.py (small), run/ (running, aiming, long hair) and fight/ (moves, cameras, sound)
demo/            the videos, previews and key moments
```

## Setup

1. Put this folder at `~/.claude/skills/roblox-animation`.
2. Start a new chat in Claude Code and type `/roblox-animation`.

You need:
- **Blender.** Everything here was made and tested with version 5.3.
- **Python with numpy and Pillow**, for the frame check and picture sheets.
- **ffmpeg**, for video and sound.

## Limits

- **The characters and sets are not in this repo.** All examples, `hinge_render.py` and the "originals" named in `SKILL.md` need the RobloxShorts project. Some paths in the files point to that project on the computer it was made on, so change them if you move it.
- `interact.py`, `hair.py` and `knees.py` are written for that cast's skeleton. Other characters need the same bone names, or small changes. The guides, `motion.py`, `look.py`, `touch_check.py` and `frame_check.py` do not depend on the cast.
- Hands are blocks without fingers, so "holding" means pressing flat against something.
- Coats follow simple springs, not a full cloth simulation. Deep folds and cloth pressed between two people are not covered.
- While holding the blaster, his wide cuffs still overlap it by up to 3.5 cm, mostly inside the sleeve where it does not show.
- The demo videos were made before the hair became stiff, so the girl's hair still swings in them. The pictures in [section 4](#4-hair-that-stays-in-place) show how it looks now.
- The demos are preview quality: 854×480 at 24 frames a second. Final videos are 1080p.
