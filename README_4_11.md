# LifePet 4.11 — Hero Limb & Head Animation

## What's new
- Human SVG character is split into independently animated head and arm groups.
- Eating and drinking: head dips and right arm lifts toward food/drink.
- Sleep and rest: gentle head/arm idle motion.
- Training and play/party: alternating arm movement and effort/cheer head motion.
- Work: small typing-like arm movement and focused head motion.
- Walk: alternating arm swing.
- Default idle: subtle head movement.
- Reduced-motion accessibility preference disables these animations.

## Scope / limitations
This is a lightweight 2D SVG/CSS animation rig scaffold. It animates the head and arms as grouped shapes; it does not yet include independently articulated fingers, legs, skeletal rigging, 3D models, or motion-capture clips. Dog and cat retain their existing whole-character action animation. The PWA has not been tested on a physical phone in this build.

## Run
Open `index.html` from an HTTPS host or use the existing GitHub Pages setup. On iPhone, open the hosted site in Safari and use Share → Add to Home Screen.
