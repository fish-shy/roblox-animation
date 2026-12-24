# Action: fights, giants, destruction (from Big Scared)

## The clip mixer
Fight moves are real motion clips (Mesh2Motion, CC0, in `blender/pov16/m2m`), not hand-guessed poses. `clips16.Track` plays them with:
`seg(frame, clip, start, speed, loop, blend, hold)`; `blend` crossfades 2-8 frames, `hold=(frame, n)` is hit-stop.
On top go breathing, shiver, recoil and head looks as extra turns (`add_rot`). For a new move, take the nearest clip, retime it, then add layers.

## One hit, frame by frame (30 fps)
| Frame | What happens |
|---|---|
| -12 to -5 | wind-up: weight on the back foot, chest twisted away, the other arm guards |
| -4 to -1 | the strike: 2-5 frames, hips first, then chest, then fist |
| 0 | contact. The fist TOUCHES the surface: place the bodies from the clip's measured reach, not by eye |
| 0 to +6 | hit-stop: time runs at 6%. 3-5 frames a jab, 6-9 a heavy blow, 8-9 the victim too |
| 0 to +10 | star, white-hot core, ring, one bright light (fades with the square), sparks |
| +1 | victim's reaction starts, head snaps first, body after |
| 0 to +12 | camera shake |
| +6 on | attacker carries through 14% too far and settles over 8 frames |
| +9 to +14 | dust from the feet or the ground as weight arrives; debris falls |

Then a beat to breathe: a look, a roar, a stumble. Three hits in a row need three different sizes and angles.

## Size and weight
- Big = slow. Giants play at 0.5-0.8 speed with long wind-ups; every step has dust, shake and a low boom.
- Show scale in every giant shot: cars, lamps, people, windows of one size. The hero is 60-66 units tall and people under 2.
- Walk speed must match the clip (measured units per frame x scale), else giants skate.
- Growth: `pop` over 16 frames, with a ring and light under the feet at each jump.

## City and destruction
- Buildings are boxes of chunks 3-4 units wide, hollow. Within the hit radius chunks fly out, the ones above fall 5+ frames later, further ones later still (delay grows with distance).
- Swap a chunk for a jagged one (concrete, slab, bent bars) when it breaks. Clean cubes look like toys. Facade texture sticks to the chunk.
- Real gravity, spin, a rest on the pile. Gravel, sheet metal and beams stay round the foot. The building is NOT whole again in the next shot.
- Every break gets: 7 puffs at the hit, 11 at the ground 16 frames later, 16 bits of debris, shake 0.9.
- Fires burn on in later shots, with smoke and an orange flickering light. Searchlights sweep, police lights blink, screens glow, embers drift.
- Clear cars, rubble and lamps from the camera path and from the line between camera and hero.

## Chaining the shots
- Keep left and right the same through a fight. Cut ON the move: wind-up in one shot, contact in the next, or contact then a wide.
- Order that works: wide with both, close on the threat, close on the fear, the hit, a wide of what it did.
- The first frame is mid-action: a claw already swinging. Never an approach.
- Beams and explosions are short (contact to clear picture about 1 s) and light everything round them.

## Render
Cycles, OptiX, 48 samples, adaptive 0.03, denoiser on, 5 bounces: 12-35 s a frame at 1080x1920. One light bounce more is not worth it. Dust, stars and glow cast no shadow. Baked motion uses straight steps between per-frame keys, so in-between frames and retiming stay smooth; hand-made curves use soft ease.

## Checks for action
- 12 frames in a row round each contact, on one sheet: gap, overlap, or the fist through the body?
- `touch_check` with `lim` scaled to the giants (about 0.02 x scale).
- `frame_check` on the finished shots. "ONE ODD FRAME" on a hit is normal; anywhere else, look.
