# IONIQ 5 N at Knockhill: the game

A driving game in the browser: the Hyundai IONIQ 5 N on the surveyed Knockhill circuit. Hot laps, a track day with traffic, and races. It is a plain static site: no build step, no server program, no account. Settings, lap times and ghosts stay in the player's own browser.

## Play it on your own machine

```bash
cd game
python3 -m http.server 8000
```

Then open http://localhost:8000. Opening `index.html` by double click does not work: browsers block the 3D files.

## Put it online

The folder to publish is `game/`. All paths are relative, so it also works under a subfolder such as `you.github.io/repo/`. `src/` and `test/` are only needed to build and check, not to play.

Before you make it public: it shows real brand names, sponsors and a number plate. Check that you are happy with that.

### GitHub Pages
GitHub Pages can publish only the whole repository or a folder called `docs`, so this one goes through an action.

1. In the repository: Settings, Pages, Source: **GitHub Actions**.
2. Add the file `.github/workflows/pages.yml`:

   ```yaml
   name: Publish the game
   on:
     push:
       branches: [master]
     workflow_dispatch:
   permissions:
     contents: read
     pages: write
     id-token: write
   jobs:
     publish:
       runs-on: ubuntu-latest
       environment:
         name: github-pages
         url: ${{ steps.out.outputs.page_url }}
       steps:
         - uses: actions/checkout@v4
         - run: rm -rf game/src game/test
         - uses: actions/upload-pages-artifact@v3
           with:
             path: game
         - id: out
           uses: actions/deploy-pages@v4
   ```
3. Push. The address appears under Settings, Pages. A private repository needs a paid GitHub plan for this, and the page itself is public.

### Vercel
1. Add New, Project, and choose the repository.
2. **Root Directory**: `game`. Framework preset: **Other**. Leave the build command empty and the output directory at `.`.
3. Deploy.

## Controls

| | Keyboard | Controller (Xbox names) |
|---|---|---|
| Steer, go, brake | arrows or WASD | left stick, right and left trigger |
| Handbrake | Space | A |
| NGB (10 s of extra power) | Shift or N | X |
| Paddles | Q down, E up | LB, RB |
| N e-Shift off, automatic, paddles | X | cross left |
| Sound theme | Z | cross right |
| ESC off, sport, full | O | cross down |
| Camera, look back | C, B | Y, B |
| Head-up display, map, ghost, mute | H, M, G, U | cross up (display) |
| Back on the track | R | View |
| Pause | Esc or P | Start |

The mouse looks round, or steers if you choose that under Controls (left button goes, right button brakes). Steering wheels are set up by hand on the same page.

## What is in it

| Folder | What |
|---|---|
| `js/` | Game: `physics.js`, `ground.js`, `driver.js` and `world.js` run without a page; `stage.js` draws; `main.js` ties it together |
| `view/` | Drawing of the circuit, car, cabin and light |
| `assets/` | 3D files, pictures, fonts |
| `src/` | Scripts that build the assets |
| `test/` | Checks, below |

## Checks

```bash
node test/tests.mjs                       # speeds, braking and grip against published figures
node test/robot.mjs                       # laps driven by a robot
node test/contacts.mjs race 5 11 130 1    # a race of robots: contacts, trips off the road
node test/keys.mjs                        # laps with keys that are only on or off, reacting late: can a person drive it?
node test/roster.mjs                      # the other cars against published figures
node test/pit.mjs                         # out of the garage and on to the track
node test/pack.mjs                        # pack the .glb and .bin files again; run after changing any of them (add "check" to only compare)
node test/sound.mjs                       # levels and tones
node test/play.cjs pad                    # the page with a made-up controller (also: mouse, race); needs Playwright
```

These run in Chromium without a graphics card. The frame rate on a real one, and Safari, have to be tried by hand.

## Known and estimated
Published and used as given: size, weight, power, torque, top speed. Estimates: tyre curves (tuned until acceleration, braking and cornering match published tests), gear speeds of N e-Shift, paint shades, the sounds.

Sources and licences of the data are on the game's credits page, `credits.html`. It has to stay with the game: the map and survey licences ask for it.
