# LifePet 5.0.1 QA correction

- Audited the consolidated PWA's day-transition and character-trait review flow.
- Fixed character review to use the completed in-game day when actions advance the clock across midnight.
- Added character review during passive core-loop day rollover.
- Updated the main README to reflect the actual consolidated version and testing limitations.
- `node --check app.js` and ZIP integrity checks passed; browser automation was blocked by environment policy.
