# 10,000 Arrows

1,436 word levels in 75 packs. Each level is a word in block letters packed with arrows; a cleared letter lights up. Plus giant towers of 100, 1,000 and 10,000 arrows.

- `web/index.html` is the game and `web/levels.js` holds the levels. Open `web/index.html` in a browser to play.
- To add levels, add packs at the END of `scripts/words.txt` and run `scripts/make_levels.py`. Released levels keep their layout, and every new one is checked to be beatable.
- Every push to `main` that changes the game builds the iPhone app and uploads it to TestFlight (`.github/workflows/ios.yml`).
- Raise `APP_VERSION` in that file for a new App Store version. Build numbers go up on their own.

## One-time setup

1. Settings → Secrets and variables → Actions: add `APPLE_TEAM_ID`, `ASC_KEY_ID`, `ASC_ISSUER_ID` and `ASC_KEY_P8`, the same values as the 10mm repo.
2. Actions → iPhone app → Run workflow. The first run registers the app ID `com.honestech.tenthousandarrows`, then stops at the upload because the app doesn't exist in App Store Connect yet. That is expected.
3. App Store Connect → Apps → + → New App: iOS, name "10,000 Arrows", that bundle ID, SKU `arrows-001`.
4. Run the workflow again. The build shows up under TestFlight about 5 to 20 minutes after it uploads.

iPhone only, portrait, works offline. No ads, accounts or tracking.

Headline font: Archivo Black, SIL Open Font License.

## Arrows that wrap around the sides

New towers, and about two thirds of the word levels from 21 on, have arrows that bend around an edge onto the next side (`weave`). Saves carry `v: 1` for these layouts. Saves without it rebuild with the original layout (`carve`), and so do transfer codes that start with `ARROWS1`. Both layout paths, and both seeds of a wrapped level, must never change.

## Hearts and hints

Only in the iPhone app, because the website has no video ads. Try them in a browser by adding `#hearts` to the address. All the numbers are in `RULES` in `web/index.html`, and a live update can change them. Until the ad network is connected (`window.ArrowAds`), refills are free.

## Fuses and candy canes

30 arrows in a row with no mistake on a word level, or 50 on a tower, earns a fuse (`RULES.fuse`, up to 5 held). Light it on a stuck arrow and it blows up everything in its path. The candy cane look turns on by itself from December 1 to January 6, with a switch on the Levels screen; `#candy` previews it any time of year.

## Live updates

Every push to `main` that changes `web/` or `app/` also publishes a live update. The iPhone app downloads it in the background and switches the next time the game restarts, with no App Store review. A broken update rolls back by itself.

Changes to plugins (`package.json`), `capacitor.config.json`, anything in `ci/`, or `APP_VERSION` need a new App Store build; older builds ignore live updates made after that. Big new features should still go through App Review.

Never change the layout code (`build`, `buildWord`, `carve`, `rng`, `SIZES`) or the seeds in `web/levels.js` for released levels: saved games rebuild from them.
