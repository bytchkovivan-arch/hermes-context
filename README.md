# LifePet 5.0.1 — Unified prototype + QA correction

## Run locally
1. Unzip the package.
2. Open `lifepet418/pwa/index.html` in a modern browser. If local-file restrictions interfere, serve the `pwa` folder over HTTP (e.g. `python -m http.server 8000`) and open `http://localhost:8000`.
3. Choose a hero, start the game, then try the available actions. Progress is stored locally in browser `localStorage`.

For iPhone PWA use, publish the `pwa` folder on HTTPS, open the URL in Safari, then Share → Add to Home Screen.

## What this package is
A consolidated browser/PWA prototype containing the latest available 4.19 gameplay and the milestone archive collection. It includes a human/dog/cat selection, fictional game needs, action scenes, daily progression, habit/personality indicators, biography/events, and local save behavior.

## QA correction in 5.0.1
- Corrected day-review bookkeeping for personality traits: the completed day is reviewed, not the newly started day.
- Added the same review hook to passive world-time day rollover, so character progression is not skipped when time advances without a button action.
- JavaScript syntax and ZIP integrity checked.
- Browser interaction test could not be completed in this environment because Chromium navigation was blocked by runtime policy. This is not device/browser certification.

## Limitations
This is a 2D SVG/CSS PWA prototype, not a native iOS/Android release and not a rigged 3D character build. Game meters and character traits are fictional entertainment mechanics, not health, veterinary, or psychological measurements. The app has no cloud sync or account system.
