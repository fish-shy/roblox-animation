# Light, sets and cameras

Numbers read out of the finished scene files on 2026-12-24.

## Grade
- Long-form: AgX, "Medium High Contrast", exposure 0. Big Scared fight: AgX "Punchy", exposure +0.25.
- Finished frames measured on a 0-255 scale: darkest 5% around 20-25, middle 70-80 at night and 140-180 by day, brightest 5% around 180-190. Nothing at pure white except a flash. A lamp may glow; a wall, a face or the floor may not burn out.
- Bloom small. It belongs to windows, screens, magic and eyes.

## Light by place
| Place | Main | Against it | Small lights |
|---|---|---|---|
| Night street | moon sun (0.7, 0.8, 1) 2.4 | second sun (0.5, 0.65, 1) 1.5 | 13 warm lamps (1, 0.66, 0.34) 330 each, one 700 near the hero |
| Kitchen, morning | sun (1, 0.82, 0.55) 3.4 | cool sun (0.55, 0.7, 1) 0.9 | 3 window areas about 90-110 |
| Room, evening | lamp (1, 0.7, 0.42) 120 | moon area (0.4, 0.55, 1) 30 | 6-8 warm ones, 22-90 |
| Forest, night | teal sun (0.45, 0.75, 1) 2.2 | 3 teal areas (0.4, 0.8, 0.9) 420 | warm pool on the hero 420; 28 glowing mushrooms 2.2 |
| Beach, sunset | sun (1, 0.4, 0.13) 6.5 | violet sun (0.5, 0.42, 0.95) 0.75 | |
| Beach, day | sun (1, 0.86, 0.62) 4.6 | sky sun (0.55, 0.72, 1) 0.7 | |
| Storm | blue sun 2.2 + red sun (1, 0.32, 0.38) 2.2 | purple lights inside the clouds | 47 window lamps |
| Night city, giants | warm key (1, 0.72, 0.5) | blue rim (0.35, 0.55, 1), three times the key | magenta rim, neon uplights, fires, police lights |

- `look.rig` uses energy = strength x distance squared, so it works at any size. Start at `k=.4` for bright clothes and skin, up to 1 for dark or metal giants. Tested: k=1 burned out a yellow coat, .4 was right.
- **Light linking:** stage lights touch the cast and the ground only, rims the cast only. The background stays dark and rich, and a wet road does not mirror the lamps.
- **Close-ups:** a soft shadowless light rides on the camera (`face_fill`), warm, 1-6 W at people scale. Lights on when the face matters; the shadow side stays darker.
- Sky is a gradient with a lighter horizon. Add stars, moon, clouds. Far things fade into haze in the sky's colour (mist pass, colour about (0.075, 0.05, 0.13) for a purple night).
- Wet streets double every light. Give the road patches: puddles 1.5 m wide for people, 11 m for giants. A road that is a mirror everywhere looks like ice.

## Sets
- Four layers in every wide: something close to the lens at an edge, the character, the middle, the skyline. A sixth of the frame may be plain sky, not half.
- The long-form's sets have 0.4-2.3 million faces but few objects (merged). Detail comes from many small, repeated, slightly different things: cobbles, laundry, crates, plants, pancakes, drawings on trees.
- Vary heights, colours and windows of houses. Window light: about 60% on, mostly orange, some pale, a few blue or pink.
- Props tell the story: four plates, two coats on pegs, a photo, a child's drawing.
- Bevel edges. Give cloth folds and knit. Break large plain walls with panels, pipes, posters, shadow.
- Clear the lens path: hide or shrink rain, rubble and lamps that cross close to the camera (raindrop wider than 1% of the picture, debris wider than 10%).

## Cameras
| Shot | Lens (36 mm sensor) | f-stop | Notes |
|---|---|---|---|
| Huge wide, small person | 17-25 | 8, or no blur | low, looking up; person in the lower third |
| Walk or follow | 21-30 | 4 | camera travels with them |
| Two people | 30-40 | 4 | |
| Face, talking | 32-42 | 2.2-2.8 | eyes on the upper third, looking room in front |
| Hands, props, insert | 46-62 | 2.4-3.2 | focus pull from face to hand |
- Vertical video: the same lenses show less to the sides. Keep the framing loose (the user found shots "so zoomed in"), heads away from the top edge, faces above the captions.
- Always an eased move (`motion.cam`): push in 5-15% of the distance on feelings, pull back to reveal, track beside a walk. Hand-held drift about 0.15% of the distance.
- Giants: camera at street height, person or car in the foreground, 17-25 mm. Looking down at a giant makes it a toy.
- Shake falls off fast (half gone in about 5 frames) and only for a reason. Strengths: step 0.5, punch 1, big hit 1.6-1.9, a giant falling 2.6.
- Shot lengths: fights 1.2-3 s. Talking 2-8 s, with a change inside the shot every 2 s. Shorts cut faster than the long-form.
