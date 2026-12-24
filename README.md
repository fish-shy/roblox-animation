# roblox-animation

A Claude Code skill for film-quality Roblox-style animation in Blender: moving the model by its hinges, people touching people and things, loose hair, light, sets, cameras, acting, fights, and checks for clipping and bad frames.

## The fight demo (14 seconds, with sound)

![Fist fight preview](demo/fight_preview.gif)

**[Watch it with sound: demo/fight.mp4](demo/fight.mp4)**

Blocks, a duck, a body blow, a crate lifted, thrown, caught and tossed aside, a spin with swinging pigtails, a caught fist, a knockout, a hand up and a fist bump. The code is in `examples/fight/`, and how it works is in `references/interacting.md`.

## Moving the model

![Moving the model by its hinges](references/hinges.jpg)

## Install

Put this folder at `~/.claude/skills/roblox-animation`, start a new chat, then type `/roblox-animation`.

`SKILL.md` is the recipe. `references/` holds the details and the pictures to match. `scripts/` holds the code. `hinge_render.py`, `examples/fight/` and the "originals" named in `SKILL.md` need the RobloxShorts project (cast and sets), which is not in this repo.
