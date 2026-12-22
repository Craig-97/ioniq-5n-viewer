# IONIQ 5 N: seat, camera mount, car and Knockhill in the browser

A true-size Hyundai IONIQ 5 N front bucket seat with a 3D printable action camera mount, the cabin, the outside of the car, and Knockhill Racing Circuit with a driven lap. Private project; brand names, sponsors and photo-derived artwork are in it.

## Open the viewer
It is a plain static site. From this folder:

```bash
python3 -m http.server 8000 --directory web/site
```

Then open http://localhost:8000. Opening `index.html` by double click does not work, because browsers block modules and data loaded from disk. No build step, no account, nothing to install. The lettering comes from Google Fonts, so it falls back to a system font without internet.

## What is where
| Folder | What |
|---|---|
| `web/site` | The finished viewer, ready to host |
| `web/src` | What builds its 3D files: `seat.py`, `mountglb.py`, `cabin/`, `car/`, `driver/`, `tyre/`, `knockhill/`, `looks/` (ground and tree pictures), `trace/` (path tracing, finished but not used) |
| `web/assets` | Earlier versions of the seat, mount and cabin files |
| `mount` | The camera mount: `src/gen.py` and helpers, print files in `src/stl`, the 3D build project in the folder with the long name |
| `scripts` | The seat: measuring from photos, geometry, materials, Blender scene and renders |
| `out` | Blender file, seat as GLB, materials, renders, comparison sheets, list of photo sources |
| `refs` | Measurements taken from the photos, the cut-out of the laser survey, lists of sources |
| `work/knockhill` | Prepared circuit data: lap line, heights, walls, trees, map data |
| `work/tools` | Test and check scripts used along the way, as they were; many have fixed paths |
| `reports` | Comparison pictures |
| `game` | Plan and barrier positions for the driving game (not built yet) |

## Rebuild
Python 3.13 with the packages in `requirements.txt` in a virtual environment called `.venv` in this folder. Several scripts name `/home/user/ioniq5n-seat` directly, so put the project there or change those lines. Run each script from its own folder.

- **Circuit:** the letters pick the stages, listed at the top of `build.sh`.

  ```bash
  KH=$PWD/work/knockhill/ sh web/src/knockhill/build.sh agptmi
  ```

- **Bodywork:** `web/src/car/build.sh`, about 4 minutes. It reads only the measured data stored beside it.
- **Driver:** `web/src/driver/build.sh`, long; `DW` names a folder for about 300 MB of working files. Then `apply.py` puts it into the site.
- **Cabin:** `web/src/cabin/run.py`, then `export.py` and `gi.py`; `CAB` names the working folder.
- **Seat:** `scripts/geo.py`, `scene.py`, `render.py`, then `web/src/seat.py` for the browser version.
- **Mount:** `mount/src/gen.py`, then `web/src/mountglb.py`.
- **three.js:** `web/site/vendor/three.min.js` is a cut-down build; the list of what it holds is `web/src/dl/v.js`, versions in `package.json` beside it.

## What is not here
Left out because it can be downloaded again or is too big for GitHub:
- Press photos of the car (`out/photo_sources.md` lists them) and video stills
- Raw laser survey points and the older survey flight (`web/src/knockhill/SOURCES.md`; `data/survey_cut.py` fetches them)
- The six single satellite scenes; `work/knockhill/s2/stack.npz` holds their median, which is all the scripts use
- CC0 ground, sky and tree scans (`refs/scans/SOURCES.txt`, fetched by `get.sh`)
- The 3D build tool's own files, Python packages

## Licences to show if this is ever hosted
Map data, laser survey and satellite pictures ask for a credit line. The viewer already shows it; the text is in `web/site/circuit.js` (`credit`), details in `web/src/knockhill/SOURCES.md` and `web/src/tyre/SOURCES.txt`.
