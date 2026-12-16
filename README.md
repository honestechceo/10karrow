# 10,000 Arrows

60 word levels holding exactly 10,000 arrows. Each level is a word in block letters packed with arrows; a cleared letter lights up. Plus giant towers of 100, 1,000 and 10,000 arrows.

- `web/index.html` is the game and `web/levels.js` holds the levels. Open `web/index.html` in a browser to play.
- To change the words, edit the list in `scripts/make_masks.py`, then run it and `scripts/make_levels.py`. Every layout is checked to be beatable.
- Every push to `main` that changes the game builds the iPhone app and uploads it to TestFlight (`.github/workflows/ios.yml`).
- Raise `APP_VERSION` in that file for a new App Store version. Build numbers go up on their own.

## One-time setup

1. Settings → Secrets and variables → Actions: add `APPLE_TEAM_ID`, `ASC_KEY_ID`, `ASC_ISSUER_ID` and `ASC_KEY_P8`, the same values as the 10mm repo.
2. Actions → iPhone app → Run workflow. The first run registers the app ID `com.honestech.tenthousandarrows`, then stops at the upload because the app doesn't exist in App Store Connect yet. That is expected.
3. App Store Connect → Apps → + → New App: iOS, name "10,000 Arrows", that bundle ID, SKU `arrows-001`.
4. Run the workflow again. The build shows up under TestFlight about 5 to 20 minutes after it uploads.

iPhone only, portrait, works offline. No ads, accounts or tracking.

Headline font: Archivo Black, SIL Open Font License.
