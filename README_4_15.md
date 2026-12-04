# LifePet Prototype 4.15 — Interactive Room Positions

## What's new
- Fixed the room interior being replaced when the hero re-rendered after an action: room backdrop is now rebuilt together with the hero.
- Added action-specific hero positioning and scale so the character visually approaches the relevant area of the room.
- Scene props appear only for the selected action; existing action scene captions and action logic remain intact.
- Added reduced-motion handling for the new movement effects.

## Run
Open `index.html` in a browser, or publish the `pwa` folder as an HTTPS static site and add it to the phone's home screen. Progress is stored locally in the browser.

## Scope
This is a stylized 2D SVG/CSS prototype. The positioning is visual staging, not pathfinding or true 3D animation. Game meters are fictional gameplay values, not medical or veterinary advice.
