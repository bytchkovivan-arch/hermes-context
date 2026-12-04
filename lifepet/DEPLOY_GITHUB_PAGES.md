# LifePet Visual 5.1 — GitHub Pages deployment

## ZIP contents
This archive is already arranged for GitHub Pages: `index.html` is at the repository root, along with `app.js`, `style.css`, `manifest.json`, `sw.js`, and `icons/`. Do not upload the ZIP itself as the site; extract it and upload the extracted files.

## Publish from GitHub website
1. Sign in at https://github.com/
2. Click **New repository**. Name it `lifepet-game` (or another name you prefer).
3. Set visibility to **Public**. For this static PWA, no backend or secrets are needed.
4. Create repository.
5. On the repository page, choose **Add file → Upload files**.
6. Drag the extracted contents of this ZIP into the upload area. Make sure `index.html` is at the root, not inside a nested folder.
7. Enter commit message `Publish LifePet Visual 5.1` and click **Commit changes**.
8. Open **Settings → Pages**.
9. Under **Build and deployment**, choose **Deploy from a branch**.
10. Set branch to **main**, folder to **/(root)**, then click **Save**.
11. Wait for the Pages deployment to finish. GitHub will show the live URL, usually `https://YOUR-USERNAME.github.io/lifepet-game/`.

## Open on iPhone
1. Open the published HTTPS URL in Safari.
2. Tap Share.
3. Choose **Add to Home Screen**.
4. Tap Add. Launch LifePet from the new home-screen icon.

## If it doesn't open
- Check that `index.html` is in the repository root.
- Check Settings → Pages is set to `main` / `/(root)`.
- Wait a few minutes after commit and refresh the published URL.
- Try opening the site in Safari rather than an in-app browser.

## Prototype scope
This is a mobile-friendly 2D SVG/CSS PWA prototype with local browser saving. It is not a native app, full 3D rigged game, or device-certified release. Save data remains on that browser/device; clearing browser data can remove it.
