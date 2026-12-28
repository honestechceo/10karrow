# 10,000 Arrows

1,436 word levels in 75 packs. Each level is a word in block letters packed with arrows; a cleared letter lights up. Plus 40 shapes, giant towers of 100 to 20,000 arrows, 12 landmarks, 20 skyscrapers, Time attack, a daily puzzle and Zen mode. Players pick any route from the main menu.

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

## Layouts

Saves carry `v`, the layout they were started with, and always rebuild from it:

- `0` (or missing): flat. Word levels 1 to 10, and every game saved before wrapping.
- `1`: some arrows bend around an edge onto the next side. All new towers, and word levels saved on the evening of December 16, 2026.
- `3`: skyscrapers. Their shapes, sizes and arrow counts (`STYLES`, `SKY`, `SKYN`) are frozen too.
- `2`: **Hard**. Arrows cover the front, back and edges of the word.
- `4`: **Medium**. Arrows on the front and the back.
- `5`: **Easy**. Arrows on the front. The first ten words use `0` for this.

Players pick Easy, Medium or Hard on the main menu, the Levels screen or the pause card (`arrows:diff`). New players start on Easy, and anyone who played before there was a choice stays on Hard. A word in progress keeps its layout. Clearing a word on any difficulty opens the next one, and `arrows:best` remembers the hardest clear, which pays more sockets (`RULES.coins.level`).

Each level in `web/levels.js` lists a seed for every layout it has had. Never change a released seed or the code that uses it (`carve`, `weave`, `walls`, `letters`). Transfer codes say `ARROWS1` to `ARROWS6` for the newest layout inside, so an older app refuses a code it can't read.

## Skyscrapers

20 buildings with setbacks and ledges, 600 to 4,400 arrows. Each one opens the next (`ladder`, `skyOpen`): Skyscraper 1 is open from the start, and clearing one opens the one after it. A word level that used to open a building (every 20 levels, starting at 20) still opens it too, so nothing a player had open ever closes. Saves use the keys `S1` to `S20`. Add `#sky` to the website address to unlock them all for a look.

## Routes

The main menu's **Pick a route** opens `routes()`: Words, Shapes, Skyscrapers, Landmarks, Giant towers, Time attack, Daily puzzle and Zen mode. Each route has its own list (`menu(route)`) and its own ladder, so nobody has to play the words to reach anything else. Anything left half done shows a "Back to" button on that screen. `arrows:clr` lists every shape, building and tower cleared at least once, so starting one over never closes the next one.

## Shapes

`web/shapes.js` (made by `scripts/make_shapes.py`) holds 40 outlines: mechanic stuff, classic shapes, animals and holiday ones. They are filled with arrows like the words and follow Easy, Medium or Hard (layouts 5, 4, 2; the seed is the shape's seed plus the layout). Cube, Block pyramid, Ball and Donut are stacked blocks like the skyscrapers (`BOX3`, layout 3). Keys `P1` to `P40`; each opens the next. Never change a released shape, its size or its seed. New ones go at the end. Transfer codes carry shapes in their own list (`p`), after everything else, so an older game reading a new code skips them.

## Daily puzzle and Zen mode

The daily puzzle (`D`) is the same shape and layout for everyone on a date (`dayPick`, Medium) and changes at midnight. `arrows:daily` keeps the day streak; each day pays more sockets, up to a week. Zen mode (`Z`) has no hearts and no clock: a random shape and layout, then the next one.

## Time attack

50 rescues (`RESCUES`, keys `R1` to `R50`; the first 30 use `RSHAPES`, the rest are bigger and use `RBIG`). The fire's height is the clock. Layouts are new every try and are not saved; only stars and best times are, in `arrows:rescue`. The mechanic has three sheets of poses, listed in `ART`: calling for help, parachuting and cheering (`web/rescue-*-poses.webp`, 3 x 2 poses each). `PANIC` and `CHEER` are the order the poses play in. He is always one whole drawing: `stamp` squashes, stretches and leans it, and poses change at the bottom of a squash. Cutting or bending the drawings was tried and looked rubbery. The fire (`fire-poses.webp`) and smoke (`smoke-puffs.webp`) are drawn by `drawFire`: mostly under the arrows, with a light pass over them (`UNDER`, `OVER`), so every arrow stays readable. Costs are in `RULES.rescue`, and `pace` sets the seconds per arrow.

## Points

10 per arrow, 5 per arrow blown up by a fuse, 250 per new star (`RULES.points`). Targets (`AIMS`, `aims()`, `aimHit()`) travel around the edges of the screen behind the puzzle; an arrow that flies through one scores 50, or 200 for the gold star. Now and then (`LOST`, counted in playing time) the lost 10mm socket goes by for 15 seconds: 500 points and 10 sockets, with the number found kept as `f` in `arrows:stats`. They are page elements under the canvas, stay out of Time attack, and Pause can turn them off (`arrows:aim`). Records: `streak` carries on between puzzles, with the longest in `arrows:stats` (`b`) beside the targets hit (`t`); `arrows:hi` holds the best score in each puzzle, without star points. The menu's High score is the best of any word level. All of it goes along in the transfer code (`st`, `hi`, `ht`). Lifetime totals live in `arrows:stats`. Players from before points are credited once from their saved progress (`pastWork`).

## Hearts and hints

Only in the iPhone app, because the website has no video ads. Try them in a browser by adding `#hearts` to the address. All the numbers are in `RULES` in `web/index.html`, and a live update can change them. Until the ad network is connected (`window.ArrowAds`), refills are free.

## Fuses and candy canes

30 arrows in a row with no mistake on a word level, or 50 on a tower, earns a fuse (`RULES.fuse`, up to 8 held). Light it on a stuck arrow and it blows up everything in its path. The candy cane look turns on by itself from December 1 to January 6, with a switch on the Levels screen; `#candy` previews it any time of year.

## Sockets and the shop
10mm sockets are the game's money, and for now they can only be earned. Amounts and prices are in `RULES.coins`.
- **Earned by:** the first clear of a level, new stars, every 100 arrows on a tower, finishing a tower, a rescue, the daily gift (a 7-day streak), and up to 5 videos a day.
- **Spent on:** hints, fuses, drills, full hearts, 20 more seconds in a rescue, and four extra styles (`cost` in `SKINS`). Everything that was free before still is.
- **Saved** in `arrows:bank` as total earned and total spent. Transfer codes keep the larger of each, so using a code twice never adds sockets.

## Selling sockets
`PACKS` in `web/index.html` says what each pack holds. The prices live in App Store Connect, and a pack shows up in the shop only when Apple has a price for it, so the website never shows any.
- Product IDs are `com.honestech.tenthousandarrows.` plus `sockets200`, `sockets1200`, `sockets3000` (Consumable) and `starter` (Non-Consumable, so it can be restored).
- `plugins/ads/.../ArrowsShopPlugin.swift` is StoreKit 2, `app/shop.js` connects it to the game. Apple is told a purchase is finished only after the game has saved it, and each one is saved under Apple's number for it, so it can't get lost or count twice.

## Music
Songs made by Juan in Suno, December 17 to 19, 2026. `song-afternoon-study-session.mp3` (Afternoon Study Session) plays on the menu, a little quieter than the levels, and starts over at its end. Time attack has two that take turns, one a run: `music-rush.mp3` (Chase the Red Dot) and `song-vintage-villainy.mp3` (`rushNow`). `SONGS` in `web/index.html` holds their loop start and end in seconds and their loudness; each file runs half a second past its loop end with the music from the loop start, so the join can't be heard. Words and towers have a playlist, `LIST`: ten `song-*.mp3` (80 kbps, all at -17 LUFS), each played to its end, then the next. A new visit starts one song further on (`arrows:track`), and the Sound button shows the song's name and has Next song. To add one: put the file in `web/` and a line in `LIST`. Only the song that is playing is kept in memory. iPhones cut a web app's sound when it is left and often don't give it back, so the sound engine is closed on the way out (`dropEngine`), made new on the way back, and checked all the time (`checkEngine`). Songs go on from where they were. The Sound button has separate switches for music and effects (`arrows:music`, `arrows:sound`).

## Nuts and wrenches
A nut holds a screw that is already in the puzzle until it is taken off with a wrench, so no released layout changes. Words from level 12 on (some have none, the most is 3), buildings and towers have them, never Time attack. They are placed only when a puzzle is started (`placeNuts`), so a game in progress from before has none; a save lists the ones still on (`nt`). Every number is in `RULES.wrench`: 2 to start, one for 40 in a row, 5 at most, 40 sockets in the shop. It can't end a game: when nothing else can move and there is no wrench, one is free (`freeWrench`). Fuses and drills take nuts along. The Wrench button in the bottom bar shows how many there are (hidden in Time attack), and Juan's picture `look-wrench.webp` turns the nut (`RING` is the middle of its ring end). `arrows:wrench` {n, r}, `arrows:nut` once explained.

## How screws are drawn
Flat strips, lit as if they were round. `lean()` packs the way each corner faces into the thread number, the vertex shader unpacks it (`nv`), and the fragment shader adds light, highlight, threads and a dark edge. Bends are cut on the slant so no two pieces overlap. Flat styles (Classic, Blue, Hot pink) skip all of it. A style's `base` is its metal color; `light` gives it a white cross slot.

## Locked cards
Locked levels, landmarks, skyscrapers and rescues carry a padlock and say what opens them. A tap explains it and offers the level to play next (`locked`). The line under Landmarks and Skyscrapers names the next one (`nextUp`).

## Taps
`pick` gives the screw under the finger. A neighbor is taken instead only within 3 px of its square (`EDGE`). A blocked screw with a free one within 8 px (`SOFT`) is a near thing: nothing flies and no heart is lost. In empty space a screw may be 12 px away (`TIP`). Measured with 1,500 taps a puzzle, the old rule (12 and 22 px) sent off the wrong screw for half the taps on a blocked one on the 500 tower.

## Colors and sets
`SKINS`: `base` is the metal, `tone` the stripe of a two-color style, `bad` makes a mistake blue instead of red (for red styles), `light` a white cross slot. `glow` styles shine: the blocks turn dark (`dk`), `shine()` lays the light on the wall under each piece (left out on towers of 2,500 and up), and `glow:2` gives every piece its own color. `bloom()` then spills the light past the letters: it copies the finished picture, keeps what shines, blurs it and lays it over, strong outside the blocks and weak on them. A finished letter lights up like a neon sign (`neon()`, used by `wordBody`). Two free choices sit beside the styles: `arrows:head` (`bolt` draws `boltHead()`, a 10 mm bolt, and the texts say bolts) and `arrows:aimart` (`nut` turns the targets into nuts). The Shooting Stars background (`galaxy`, 200 sockets) is drawn live like TwinTone's sky (`skyBuild`, `skyDraw`, `GAL`): two canvases under the game, with twinkling stars, shooting stars every few seconds and a comet (`comet()`) every 20–45 seconds; it stops in the background and stays still with Reduce Motion. `SETS` pairs screws with a background for a fifth less; someone who has one half pays only for the other (`setCost`). All are bought with sockets and kept in `bank.own`.

## Backgrounds
`WALLS` (nine drawn in CSS, and Juan's ten shop pictures `wall-*.webp`, 720 px wide and softened so the screws stand out), on the Style screen, bought with sockets and kept in `bank.own` as `wall-...`. The player's photo is shrunk to 1600 px and kept on the phone under `wall:photo`, outside the `arrows:` keys, so it is in no keychain copy or transfer code. The website uses a file picker. The app only offers it when the native picker `ArrowsPhoto` is there: the web file picker's Take Photo would crash an app without a camera permission text.

## Landmarks
`S21` to `S32` are skyscrapers with names (`SKY`: style, scale, name, level that also opens it), with their own ladder and their own route. Like the others, never reorder them or change a shape, a scale or a count in `SKYN`. New ones go at the end.

## Live updates

Every push to `main` that changes `web/` or `app/` also publishes a live update. The iPhone app downloads it in the background and switches the next time the game restarts, with no App Store review. A broken update rolls back by itself.

Changes to plugins (`package.json`), `capacitor.config.json`, anything in `ci/`, or `APP_VERSION` need a new App Store build; older builds ignore live updates made after that. Big new features should still go through App Review.

Never change the layout code (`build`, `buildWord`, `maskBody`, `boxes`, `carve`, `rng`, `SIZES`, `BOX3`) or the seeds in `web/levels.js` for released levels: saved games rebuild from them.

## The look

The garage look is on for everyone. Add `#old` to the website's address for the black one it replaced (`LOOK` in `web/index.html`). Its piece styles (screws, arrows, candy canes) are in `SKINS`, and its art is `web/look-*.webp`. The drill (`RULES.drill`) is earned with 25 in a row and clears 10.

## One letter at a time

All-side words (`T.v==2`) show one letter at a time (`foc`, -1 for the whole word). The row above the buttons switches letters. A cleared or stuck letter moves on by itself.

## Video ads

Rewarded videos come from Unity LevelPlay. `plugins/ads` is our own small iOS plugin around Unity's official SDK, and `app/ads.js` holds the App Key and Ad Unit ID. No tracking permission is asked for. In a TestFlight build, tap the word Levels on the Levels screen 7 times to see the ad status. Networks: ironSource Ads (built in) and Unity Ads (the adapter in `plugins/ads/Package.swift`).

## Progress and deleting the app

The iPhone app keeps a second copy of all progress in the phone's keychain, which iOS leaves in place when an app is deleted (`ArrowsKeep` in `plugins/ads`, `bringBack` in `web/index.html`). A new install with no progress reads it back. The build check deletes and reinstalls the app to prove it.
