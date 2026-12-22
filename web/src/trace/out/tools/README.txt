Tools of the path-traced picture. Before use: export NODE_PATH as for web/src/shot.js; SITE=folder of the page (default web/site, must hold the edits), OUT=folder for pictures (default: here).
t1.js     '#car' 960 600 96 NAME "js to run first"     live view and traced picture (env MAX seconds)
sweep.js  [from to]                                     every view: finished? as bright as the live view?
ui.js     button, plate, saving, stopping, other views      lost.js  graphics context lost in mid-picture
csp2.js   [noworker]                                    the sandboxed page under its content rules
cap.js, gt.py                                           as in web/src and web/src/cabin; gt.py with the sky the right way round
skydir.py CAPDIR GT.PY                                  which way round does Cycles see the captured sky?
ref.js    OUTDIR samples w h 0,1,2,3 "{options}"        linear pictures of the reference views (env GT=capture folder); refcmp.py compares
plain-materials.txt                                     options for ref.js: the plain materials of gt.py
bvhtest.mjs                                             the search tree against trying every triangle
normals.mjs                                             turned and mirrored parts keep the right surface directions
broken.js, resize.js                                    a shader that will not compile; the window resized in mid-picture
probe.js, dbg.js                                        what one point of the picture hits, and why it shows what it shows
seen.js, spots.js                                       what a point in the car sees all round; readings at chosen spots
shadow.js                                               is the car's shadow where the sun puts it?
mem.js                                                  graphics memory the tracer asks for at one megapixel
