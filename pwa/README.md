# LifePet Prototype 2.0 — runnable starter

## Fast preview
Open `pwa/index.html` in a modern browser on a computer. The game screen, actions and local save should work as a basic prototype. Service worker/PWA installation requires serving from HTTPS or localhost.

## Run on iPhone without App Store installation
1. Upload the contents of `pwa/` to a static hosting service that provides HTTPS (for example GitHub Pages or another web host).
2. Open the public HTTPS URL in Safari on iPhone.
3. Tap Share → Add to Home Screen.
4. Launch LifePet from the new home-screen icon. It runs as a web app; no App Store install is needed.
The archive itself is not a public URL and cannot be opened as an installed PWA directly from ChatGPT download.

## Android Studio
`android/` contains a minimal WebView wrapper project that loads the bundled PWA files. Open the `android` folder in Android Studio and let Gradle sync. It may require SDK/Gradle versions available in your environment; this starter has not been built or device-tested.

## Prototype status
This is a simple 2D browser MVP with emoji hero placeholder, game actions, status meters and localStorage persistence. It is not the final polished 3D game. No online account/cloud sync, push notifications, real 3D assets or native iOS build are included.
All character status meters are fictional game mechanics, not medical or veterinary advice.
