# Driver: what is here and how to put it in

Nothing in `web/site/` or `web/src/cabin/` was changed. Edits and first view checked again on 22 December, 16:30, with the new `car.glb` and `exterior.js`. The pictures in `pics/` were taken shortly before those two files arrived.

## Files to take over
| File | Goes to | Size |
|---|---|---|
| `out/driver.glb` | `web/site/assets/driver.glb` | 2,428,912 bytes, pictures included (limit 2.5 MB) |
| `out/driver.js` | `web/site/parts/driver.js` | 8.3 kB |
| `edits.json` | 16 replacements in `app.js`, 1 in `ui.js` | each old text occurs exactly once |

`python3 web/src/driver/apply.py web/site` does all three. It writes nothing if one of the old texts is no longer found exactly once. Tested on a clean copy.

## Numbers
| | Result | Limit |
|---|---|---|
| Triangles in the file | 42,019 (both belts); 40,447 drawn | 60,000 |
| Draw calls | 5 (suit, gloves, boots, head, belt) | 10 |
| `bend()` per frame | 0.003 ms, on this machine's processor | 0.3 ms |
| Pictures | suit 2048 x 2048, gloves/boots/helmet 1280 x 2624; a normal and a colour JPEG each | |

Only while driving through the lens there are 4 more draw calls with 146,000 triangles that write depth only (see `hide` below).

## Edits, in words (exact text in `edits.json`)
**app.js**
1. Import `buildDriver`; add `driver: 'assets/driver.glb'` to `FILES`; load it with the others.
2. `bend(a)` turns the wheel and calls `figure.bend(a)`. The two-bone arms, `arms`, `SHOULDER`, `WRIST` go.
3. **The driver's seat goes 100 mm further back**: `other.position.set(..., z + .17)` instead of `z + .07`. A 1.78 m person does not fit behind the wheel otherwise. `figure.side(h)` stands next to it and picks the belt for left- or right-hand drive.
4. `figure.show(on, fromTheEyes)` replaces the visibility of the five old nodes. From the driver's eyes only sleeves and gloves are drawn.
5. `light_.inside(...)` leaves out `figure.root` instead of `part.driver`.
6. `block = figure.hide([other, part.centre, part.cabin, part.wheel])`, visible only inside `shootLive`. The whole driver is now drawn live over the stored cabin picture, so the seat and the console have to cut him off there.
7. `alive` uses `figure.ghost(...)`: unseen while the cabin picture is stored, but still throwing his shadow.

**ui.js**: the "Driver's seat" view moves to `[742, -215, 1050]`, looking at `[700, -900, 800]`. The old point would now be behind the headrest.

**v2.js**: nothing. The present `vendor/three.min.js` has all that is needed, so no new bundle was built.

**cabin.js**: `suit`, `glove`, `helmet`, `visor` and `boards.helmet` with its `paint` call are no longer used by the page once the old nodes are gone. `belt` stays, the driver uses it.

**body.py**: drop from "# ---- driver: a plain figure in a plain helmet" (line 512) to just before `return O`, and the function `torusarc`. **export.py**: drop `hands`, `shoes`, `driver`, `arm_u`, `arm_l` from the lists in lines 5, 66, 83, 84 and 93. This frees 41,343 triangles and about 818 kB in `cabin.glb`. It can wait: the page no longer draws these nodes after the edits. I have not run your export without them.

## How it is made
- Body: MakeHuman base mesh, average man, 1.78 m, posed to the joints in the brief. It is not in the file, only what he wears.
- Suit: cut and sewn on the body, then draped by an own cloth solver (`cloth.c`) in nine wheel positions from -100° to 100°. The page keeps the straight position and six fold shapes (25, 50, 100° each way) over 16 bones, and a table of the bones for every 5°.
- Gloves closed on the measured rim; boots; helmet with visor, vents, spoiler, balaclava and chin strap; belt pulled tight over the finished suit, tongue in the car's buckle.
- No brand names or logos on suit, gloves, boots or helmet.

## Sources and licences
- MakeHuman base mesh, body targets, skeleton and weights: CC0 1.0. Kept in `mh/` with its licence text. None of its program code is used.
- Everything else (cloth solver, patterns, helmet, gloves, boots, pictures) is made here by the scripts in this folder. No photographs and no pretrained models.

## Checked in the page
Laps 0, 345 and 800 with the wheel straight and at both full locks, passenger, behind the seats, driver's eyes, both hands of drive, and driving. No page errors.
- Shoulder strap clears the helmet by at least about 54 mm in the wheel positions measured.
- Stored and live picture of the same spot agree but for the wheel's own shadow on the console, which the page already left out while driving, and a hairline along the seat's edge.

## Limits and guesses
- **Not a photograph yet from close up.** From the action camera he reads as a person in a suit. Close up the suit is very clean and evenly coloured, with no dirt, wear or print, and in the shade the navy goes nearly black, so few folds show there.
- **No reference photos.** The brief asked for 6 to 10. Wikimedia refused automated downloads without contact details, which I may not send. `refs/driver/` holds only category pages. The look is judged from general knowledge, not side by side with photos.
- **Speed on a real graphics card is not measured**; there is only a software renderer here. If driving gets slower, try `figure.hide(list, .006)` first: a coarser grid for the depth-only shapes.
- Fine creases are part of the picture and belong to the straight position. The large folds move, the small ones do not.
- The belt stays still while the body moves under it. The suit is pressed in under both belts, so there is a faint groove where the belt of the other hand of drive would lie.
- At full lock the elbow on the buckle side is pushed over the belt by up to 54 mm. This is hidden from the passenger's camera.
- While driving, shadows of the arms are renewed only when the page renews its shadow picture, as before.
- Boots were placed by the pedals in the model and checked by eye and by distance, see below; they do not move with speed.
- Guessed: grip at 9 and 3, head turn of up to 11° into the corner, colours of the accents, seat position.

Nearest distance of the boots to the car: right one 0.6 mm (accelerator), left one 2.7 mm (footrest).

## Pictures
All in `/home/user/ioniq5n-seat/web/src/driver/pics/`: `cam_lap{0,345,800}_{straight,full_left,full_right}.jpg`, `cam_lap0_lhd.jpg`, `cam_lap345_lhd.jpg`, `cam_lap0_lhd_full_right.jpg`, `passenger_*`, `behind_seats_*`, `drivers_eyes_*` (each `rhd` and `lhd`), `close_*`, `drive_*`. The old figure, under the earlier light: `before_old_figure.jpg`.

## Building it again
`DW=<empty folder> sh web/src/driver/build.sh` (about 11 minutes on two cores, 300 MB in between; needs `.venv` and `gcc`). Tried once from nothing: it works and looks the same, but is not identical byte for byte (42,021 triangles, 2,437 kB). It writes to `out/`; set `DOUT` for another folder.
