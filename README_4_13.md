# LifePet 4.13 — Pose Transitions & Room Movement

## What's new
- Added a short entrance/pose transition when an action scene renders.
- Character shifts and scales slightly by action: meal/drink, sleep, work, training, play/party, relax.
- Walking gets a gentle horizontal in-room movement loop.
- Scene props animate into view when the action is selected.
- Reduced-motion preference disables key animations.

## Scope / limitations
This is 2D SVG/CSS stage animation, not true pathfinding, a multi-object room simulation, or skeletal 3D animation. Movement is visual and limited to the hero card/stage. Existing actions, meters, saving and character setup remain in place. Not tested on a physical phone.

## Run
Open `index.html` from an HTTPS host or use the existing GitHub Pages setup. iPhone: Safari → Share → Add to Home Screen.
