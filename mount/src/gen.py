"""Writes the Partdown files of the camera mount from the measured opening.  Lengths mm."""
import numpy as np,sys,math; from plug import *; import mframe as mf
from shapely.geometry import Polygon,box
OUT='../c71960c1-5c25-4db6-88a4-2c955dc85a08/project/'
f2=lambda x:'0' if abs(x)<.005 else f'{x:.2f}'.rstrip('0').rstrip('.')
fmt=lambda A:'['+', '.join('['+', '.join(f2(x) for x in r)+']' for r in A)+']'
ASA='  material "ASA" (density: 1070 kg/m3)\n'; GREY='  color "#5b5e64"\n'; BLUE='  color "#7fb0e6"\n'; ST='  material "304 stainless"\n  color "#b9bdc4"\n  bought\n'
def pr(w,i): return f'  made by print(walls: {w}, infill: {i})\n  or made by print(process: "SLS"), material "PA12"\n'
def outl(W,uin,tag):
    s=''
    for i,w in enumerate(W): X,n=pts(sect(w,uin)); s+=f'  let {tag}{i} = {fmt(X)}\n  let {tag}{i}_out = {fmt(n)}\n'
    return s
def sk(name,y,tag,extra='pad'): return f'  sketch {name} on xz({f2(-y)}) {{ outline = spline(plot(i, from: 0, to: {N-1}, count: {N}, at: [{tag}[i][0] - ({extra}) * {tag}_out[i][0], {tag}[i][1] - ({extra}) * {tag}_out[i][1]])) }}\n'
def teeth(name,plane,rin,rout,n,H,phase=0.,clr=.06):
    """ring of face teeth: wedge outlines, 30 degree flanks, half a pitch wide at mid height"""
    hb=lambda r:math.pi*r/(2*n)+H/2*math.tan(math.radians(30))-clr
    P=[(rin,-hb(rin)),(rout,-hb(rout)),(rout,hb(rout)),(rin,hb(rin))]
    return f'  sketch {name}_plan on {plane} {{\n    tooth = polygon({fmt(P)})\n    ring_of_teeth = spin(turn(tooth, {f2(phase*180/n)} deg), count: {n})\n  }}\n  {name} = extrude({name}_plan, {H}, draft: 30 deg)\n'
HEAD='partdown 2\n'
files={}
# ---------------------------------------------------------------- front plate
files['front_plate.part']=HEAD+f'''part "Front plate" {{
  // Wedges into the front of the seat's shoulder opening, inside the trim ring, so nothing stands proud of the seat.
  // Axes: X outboard, Y rearward along the clamp bolt, Z up. Y = 0 is the rear lip of the opening.
{ASA}{GREY}{pr(5,40)}  param pad: length = 1.5 in 0..3 "Pad gap to the trim"
  param stop: length = 20 in 18.5..26 "Crush stop, short of the rear plate"
  // rough: these outlines were measured from photographs of the seat, to about 1 mm
{outl(FW,-46.,'cut')}{sk('face',-62.,'cut0','pad + 1.6')}{sk('rim',-60.4,'cut0')}{sk('throat_1',-56.,'cut1')}{sk('throat_2',-51.,'cut2')}{sk('throat_3',-46.,'cut3')}
  // Bevel around the visible face.
  bevel = loft([face, rim])
  // The wedge that seats on the pads and centres itself.
  wedge = loft([rim, throat_1, throat_2, throat_3])
  // Tube toward the rear plate: the two meet before the seat trim can be crushed.
  sketch tube_plan on xz(50) {{ outline = circle(d: 27) }}
  tube_stop = extrude(tube_plan, 50 - stop, down: true)
  // M8 clamp bolt, with its head and washer sunk below the face.
  frame bolt_axis = place(origin: [0, -51, 0], z: [0, -1, 0], x: [1, 0, 0])
  bolt_hole = hole(bolt_axis, at: [0, 0], d: 8.6)
  sketch head_plan on xz(62) {{ sink = circle(d: 17.5) }}
  head_sink = cut(head_plan, depth: 11)
  frame print_bed = place(origin: [0, -62, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame bolt_seat = place(origin: [0, -51, 0], z: [0, -1, 0], x: [1, 0, 0])
}}
'''
# ---------------------------------------------------------------- rear plate
op=sect(-1.,-47.); fl=op.buffer(8.).intersection(box(-48,-60,80,60)).buffer(-12).buffer(12).buffer(4).buffer(-4); FX,Fn=pts(fl)
files['rear_plate.part']=HEAD+f'''part "Rear plate" {{
  // Sits on the rear lip of the opening. Its plug keys into the opening so it cannot turn, and the toothed ring carries the arm.
{ASA}{GREY}{pr(6,50)}  param pad: length = 1.5 in 0..3 "Pad gap to the trim"
  param n_teeth: count = 40 in 24..60 "Teeth in the arm joint"
  // rough: these outlines were measured from photographs of the seat, to about 1.5 mm at the back
{outl(RW,-47.,'cut')}  let flange = {fmt(FX)}
{sk('plug_0',-3.,'cut0')}{sk('plug_1',-7.,'cut1')}{sk('plug_2',-12.,'cut2')}{sk('plug_3',-18.,'cut3')}
  // Plug that keys into the opening.
  plug = loft([plug_3, plug_2, plug_1, plug_0])
  neck = extrude(plug_0, 5.6, down: true)
  // Flange that bears on the rear lip through a 2 mm rubber pad.
  sketch flange_plan on xz(-2.2) {{ outline = spline(flange) }}
  flange_body = extrude(flange_plan, 5.8, down: true)
  flange_edge = chamfer(edges(flange_body.back, flange_body.sides), 1.2)
  // Toothed ring: 40 teeth, so the arm locks every 9 degrees and cannot slip.
{teeth('arm_teeth','xz(-8)',12.5,24.,40,1.4).replace('draft: 30 deg)','draft: 30 deg, down: true)')}
  // M8 bolt with a trapped nut: it clamps the plates by itself, so the arm can be loosened without freeing the clamp.
  frame bolt_axis = place(origin: [0, 8, 0], z: [0, 1, 0], x: [1, 0, 0])
  bolt_hole = hole(bolt_axis, at: [0, 0], d: 8.6)
  sketch nut_plan on bolt_axis {{ nut = ngon(6, across: 13.3) }}
  nut_pocket = cut(nut_plan, depth: 6.9)
  // Hole for a safety cord.
  frame cord = place(origin: [-41, 8, -6], z: [0, 1, 0], x: [1, 0, 0])
  cord_hole = hole(cord, at: [0, 0], d: 4.5)
  frame print_bed = place(origin: [0, -18, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame arm_axis = place(origin: [0, 9.5, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame nut_seat = place(origin: [0, 1.1, 0], z: [0, 1, 0], x: [1, 0, 0])
}}
'''
# ---------------------------------------------------------------- arm (outer sleeve)
rk=lambda xs,y0,y1,b,t:'\n'.join(f'    tooth_{i} = polygon({fmt([(x-b/2,y0),(x+b/2,y0),(x+t/2,y1),(x-t/2,y1)])})' for i,x in enumerate(xs))
files['arm.part']=HEAD+f'''part "Arm" {{
  // Outer half of the extending arm. The hub turns on the rear plate's teeth; the slider runs in the channel.
  // Axes: X outward along the arm, Y rearward, Z up. The hub's axis is X = 0, and Y = 0 is the side toward the seat.
{ASA}{GREY}{pr(8,100)}  param reach: length = 135 in 120..160 "Hub to open end"
  param depth: length = 28 in 27.5..34 "Thickness"
  // Tapered from the round hub into the box channel.
  sketch side_view on xz {{
    hub = circle(d: 50)
    taper = polygon([[0, -25], [14, -24.8], [52, -23.6], [reach, -23.6], [reach, 23.6], [52, 23.6], [14, 24.8], [0, 25]], corner: [0, 60, 60, 4, 4, 60, 60, 0])
    // Ears for the two clamp bolts, one each side of the bar.
    ears = polygon([[88, -22], [103, -30.4], [121, -30.4], [reach, -22], [reach, 22], [121, 30.4], [103, 30.4], [88, 22]], corner: [0, 8, 8, 0, 0, 8, 8, 0])
    outline = hub + taper + ears
  }}
  body = extrude(side_view, depth, down: true)
  outer_edge = chamfer(edges(body.back, body.sides), 1.6)
  // Channel for the slider, open toward the seat and at the end.
  sketch channel_plan on xz {{ channel = rect(reach, 34.5, center: [34 + reach / 2, 0], corner: 9) }}
  channel = cut(channel_plan, depth: 20.2)
  // Rounded inside corners, where the load would otherwise start a crack.
  channel_corner = fillet(edges(channel.floor, channel.walls), 3)
  // Cross teeth on the channel floor lock the length every 5 mm.
  sketch rack_plan on xy {{
{rk([99.5+5*k for k in range(1,7)],20.6,18.9,4.3,1.0)}
  }}
  rack = extrude(rack_plan, 35, both: true)
{teeth('hub_teeth','xz',12.5,24.,40,1.4,1.)}
  frame hub_axis = place(origin: [0, depth, 0], z: [0, 1, 0], x: [1, 0, 0])
  hub_hole = hole(hub_axis, at: [0, 0], d: 8.6)
  // The knob's nose sinks into the hub, so a standard M8 x 80 bolt reaches both nuts with its 28 mm of thread.
  sketch knob_plan on hub_axis {{ recess = circle(d: 25.5) }}
  knob_recess = cut(knob_plan, depth: depth - 9.5)
  // Two M5 bolts beside the slider pull the cap down on it; their heads sit flush.
  clamp_holes = hole(hub_axis, at: [[112, 22.9], [112, -22.9]], d: 5.5, counterbore_d: 9.6, counterbore_depth: 6)
  frame print_bed = place(origin: [0, depth, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame hub = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame rail = place(origin: [175, 0, 0], z: [1, 0, 0], x: [0, 0, 1])
  frame knob_seat = place(origin: [0, 9.5, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame bolt_seats = place(origin: [112, depth - 6, 22.9], z: [0, 1, 0], x: [1, 0, 0])
  frame bolt_seat_2 = place(origin: [112, depth - 6, -22.9], z: [0, 1, 0], x: [1, 0, 0])
  frame clamp_place = place(origin: [112, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
}}
'''
# ---------------------------------------------------------------- slider
ticks='\n'.join(f'    tick_{e} = rect(0.7, {5 if e%20==0 else 3}, center: [{-40-e}, {2.5 if e%20==0 else 1.5}])' for e in range(0,65,5))
nums='\n'.join(f'    number_{e} = text("{e}", height: 3.6, font: bold, at: [{-40-e}, 6.4], align: center)' for e in (0,20,40,60))
ticks_u=ticks.replace('center: [-','center: [').replace('tick_','under_tick_'); nums_u=nums.replace('at: [-','at: [').replace('number_','under_number_')
files['slider.part']=HEAD+f'''part "Slider" {{
  // Inner half of the extending arm. X = 0 is the wrist joint at its outer end; Y = 0 is the side toward the seat.
{ASA}{GREY}{pr(8,100)}  sketch bar_plan on xz {{
    outline = round(rect(140, 34, center: [-70, 0]) + circle(d: 41), 9)
  }}
  // One thickness all along, so the back is flat and prints on the bed. Its corners are cut to clear the arm's inside corners.
  body = extrude(bar_plan, 20, down: true)
  back_edge = chamfer(edges(body.back, body.sides), 3)
  // Grooves that drop over the arm's cross teeth, 5 mm apart.
  sketch rack_plan on xy {{
{rk([-135.5+5*k for k in range(1,19)],20.4,18.7,4.7,1.3)}
  }}
  rack = cut(rack_plan, both: true, depth: 40)
{teeth('wrist_teeth','xz',11.,19.8,40,1.4,0.)}
  // M6 wrist bolt from behind, head flush.
  frame back_axis = place(origin: [0, 20, 0], z: [0, 1, 0], x: [1, 0, 0])
  wrist_hole = hole(back_axis, at: [0, 0], d: 6.5, counterbore_d: 11.4, counterbore_depth: 7.4)
  // Scale on the top edge: read the extension in mm at the end of the arm.
  sketch scale_plan on xy(17) {{
{ticks}
{nums}
  }}
  scale_marks = cut(scale_plan, depth: 0.5)
  // The same scale underneath, so one slider suits either side of the car.
  frame under = place(origin: [0, 0, -17], z: [0, 0, -1], x: [-1, 0, 0])
  sketch scale_plan_under on under {{
{ticks_u}
{nums_u}
  }}
  scale_marks_under = cut(scale_plan_under, depth: 0.5)
  frame print_bed = place(origin: [-70, 20, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame rail = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 0, 1])
  frame wrist_axis = place(origin: [0, -1.5, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame bolt_seat = place(origin: [0, 12.6, 0], z: [0, 1, 0], x: [1, 0, 0])
}}
'''
files['clamp_bar.part']=HEAD+f'''part "Clamp cap" {{
  // Presses the solid slider onto the arm's teeth. Two M5 bolts pull it down, one each side of the slider, with their nuts trapped here.
{ASA}{BLUE}{pr(6,80)}  sketch cap_plan on xz(0.4) {{ outline = polygon([[-23, -22.5], [-9, -30.4], [9, -30.4], [23, -22.5], [23, 22.5], [9, 30.4], [-9, 30.4], [-23, 22.5]], corner: [3, 8, 8, 3, 3, 8, 8, 3]) }}
  cap = extrude(cap_plan, 8)
  cap_edge = chamfer(edges(cap.front, cap.sides), 1.2)
  // A raised pad, so the cap bears on the slider before it touches the arm.
  sketch pad_plan on xz(0.4) {{ pad = rect(45, 33.6, corner: 2) }}
  pad = extrude(pad_plan, 0.4, down: true)
  frame axis_line = place(origin: [0, -8.4, 0], z: [0, -1, 0], x: [1, 0, 0])
  bolt_holes = hole(axis_line, at: [[0, 22.9], [0, -22.9]], d: 5.5)
  sketch nut_plan on xz(8.4) {{ nuts = repeat(ngon(6, across: 8.2), at: [[0, 22.9], [0, -22.9]]) }}
  nut_pockets = cut(nut_plan, depth: 4.6)
  frame print_bed = place(origin: [0, -8.4, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame seat = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame nut_seat_1 = place(origin: [0, -3.8, 22.9], z: [0, -1, 0], x: [1, 0, 0])
  frame nut_seat_2 = place(origin: [0, -3.8, -22.9], z: [0, -1, 0], x: [1, 0, 0])
}}
'''
# ---------------------------------------------------------------- head
files['head.part']=HEAD+f'''part "Swivel head" {{
  // Levels on the slider's wrist teeth, and carries the pan joint on top. X = 0, Z = 0 is the wrist axis; Y = 0 is the joint face.
{ASA}{GREY}{pr(6,60)}  sketch disc_plan on xz {{ disc = circle(d: 41) }}
  disc = extrude(disc_plan, 11)
  // Side view of the body: flat foot and a 45 degree underside, so it prints without supports.
  sketch side_view on yz {{ profile = polygon([[0, -20.5], [-15, -20.5], [-39, 3.5], [-39, 22], [0, 22]], corner: [0, 3, 5, 0, 0]) }}
  body = extrude(side_view, 33, both: true)
  // Plan view trims the front to a round nose under the pan joint.
  sketch plan_view on xy(60) {{ outline = path([-16.5, 0], line([-16.5, -22.5]), arc([16.5, -22.5], through: [0, -39]), line([16.5, 0])) + rect(41, 11, center: [0, -5.5]) }}
  trimmed = cut(plan_view, outside: true)
  top_edge = chamfer(edges(body.top, trimmed.walls), 0.8)
{teeth('wrist_teeth','xz',11.,19.8,40,1.4,1.).replace('draft: 30 deg)','draft: 30 deg, down: true)')}
{teeth('pan_teeth','xy(22) at_pan',9.,15.6,36,1.2).replace('xy(22) at_pan','pan_plane')}
  // M6 wrist bolt, with its nut slid in from the side.
  frame wrist_axis = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
  wrist_hole = hole(wrist_axis, at: [0, 0], d: 6.5, depth: 16.4)
  frame nut_side = place(origin: [-5.9, -11, 0], z: [-1, 0, 0], x: [0, 1, 0])
  sketch nut_slot_plan on nut_side {{ nut_slot = rect(5.5, 10.3) }}
  nut_slot = cut(nut_slot_plan, depth: 30)
  // M5 pan bolt from below.
  pan_hole = hole(pan_top, at: [0, 0], d: 5.5)
  sketch pan_sink_plan on xy(4) {{ sink = circle(d: 10, center: [0, -22.5]) }}
  pan_sink = cut(pan_sink_plan, depth: 30)
  frame print_bed = place(origin: [0, -7, -20.5], z: [0, 0, -1], x: [1, 0, 0])
  frame joint_face = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame pan_axis = place(origin: [0, -22.5, 23.3], z: [0, 0, 1], x: [1, 0, 0])
  frame nut_seat = place(origin: [0, -8.25, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame pan_bolt_seat = place(origin: [0, -22.5, 4], z: [0, 0, -1], x: [1, 0, 0])
}}
'''.replace('  sketch pan_teeth_plan','  frame pan_top = place(origin: [0, -22.5, 22], z: [0, 0, 1], x: [1, 0, 0])\n  sketch pan_teeth_plan').replace('on pan_plane','on pan_top')
# ---------------------------------------------------------------- fork
files['fork.part']=HEAD+f'''part "Camera fork" {{
  // Pans on the swivel head and ends in the standard three-finger action camera hinge.
{ASA}{BLUE}{pr(6,100)}  param finger: length = 3 in 2.6..3.4 "Finger thickness"
  param gap: length = 3.3 in 3..3.6 "Gap between fingers"
  sketch base_plan on xy {{ outline = rect(31, 31, corner: [12, 12, 2, 2]) }}
  base = extrude(base_plan, 14.4)
  base_edge = chamfer(edges(base.top, base.side(outline.bottom)), 1.2)
{teeth('pan_teeth','xy',9.,15.,36,1.2,1.).replace('draft: 30 deg)','draft: 30 deg, down: true)')}
  // Fingers stand flush with the back, so it prints lying on its back with the layers running up them. Three fingers and a thicker outer one that traps the M5 nut.
  sketch finger_view on yz {{ outline = circle(d: 15, center: [8, 22.5]) + rect(15, 10, center: [8, 17.5]) }}
  middle = extrude(finger_view, finger, both: true)
  right_finger = extrude(finger_view, finger + 3.6, from: finger / 2 + gap)
  left_finger = extrude(finger_view, finger, from: 0 - finger * 3 / 2 - gap)
  frame hinge_side = place(origin: [finger * 3 / 2 + gap + 3.6, 8, 22.5], z: [1, 0, 0], x: [0, 1, 0])
  hinge_hole = hole(hinge_side, at: [0, 0], d: 5.2)
  sketch hinge_nut_plan on hinge_side {{ nut = ngon(6, across: 8.2) }}
  hinge_nut = cut(hinge_nut_plan, depth: 4)
  // M5 pan bolt from below, with its nut slid in from the back.
  frame under = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
  pan_hole = hole(under, at: [0, 0], d: 5.5, depth: 11.2)
  sketch nut_slot_plan on xz(4.8) {{ nut_slot = rect(8.3, 4.5, center: [0, 6.25]) }}
  nut_slot = cut(nut_slot_plan, depth: 25)
  frame print_bed = place(origin: [0, 15.5, 8], z: [0, 1, 0], x: [1, 0, 0])
  frame pan_axis = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame nut_seat = place(origin: [0, 0, 4], z: [0, 0, 1], x: [0, 1, 0])
  frame hinge_head = place(origin: [0 - finger * 3 / 2 - gap, 8, 22.5], z: [-1, 0, 0], x: [0, 0, 1])
  frame hinge_nut_seat = place(origin: [finger * 3 / 2 + gap - 0.4, 8, 22.5], z: [1, 0, 0], x: [0, 1, 0])
  frame hinge = place(origin: [0, 8, 22.5], z: [1, 0, 0], x: [0, 0, 1])
}}
'''
# ---------------------------------------------------------------- knob
files['knob.part']=HEAD+f'''part "Locking knob" {{
  // Turns the M8 lock nut that holds the arm at its angle. No tool needed. Its nose sinks into the arm's hub.
{ASA}{BLUE}{pr(5,60)}  sketch nose_plan on xz {{ nose = circle(d: 24.5) }}
  nose = extrude(nose_plan, 18, down: true)
  sketch star on xz(-17.4) {{ outline = round(circle(d: 41) - spin(circle(d: 13, center: [24.5, 0]), count: 8), 2) }}
  grip = extrude(star, 15, down: true)
  back_edge = chamfer(edges(grip.back, grip.sides), 1.5)
  // A little shallower than the nut, so the nut and not the plastic presses on the washer.
  sketch nut_plan on xz {{ nut = ngon(6, across: 13.15) }}
  nut_pocket = cut(nut_plan, depth: 6.3)
  sketch bore_plan on xz {{ bore = circle(d: 8.8) }}
  bore = cut(bore_plan, depth: 21)
  frame print_bed = place(origin: [0, 32.4, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame seat = place(origin: [0, -0.3, 0], z: [0, 1, 0], x: [1, 0, 0])
}}
'''
# ---------------------------------------------------------------- pads
files['front_pad.part']=HEAD+f'''part "Front pad" {{
  // Soft sleeve around the front plate, so only TPU touches the seat's trim.
  material "TPU 95A" (density: 1210 kg/m3)
  color "#c2c6cc"
  made by print(walls: 4, infill: 100)
  or made by "cut 1.5 mm EPDM foam tape"
  param pad: length = 1.5 in 0..3 "Pad gap to the trim"
{outl(FW,-46.,'cut')}{sk('rim',-60.4,'cut0','0.05')}{sk('throat_1',-56.,'cut1','0.05')}{sk('throat_2',-51.,'cut2','0.05')}{sk('throat_3',-46.,'cut3','0.05')}{sk('in_rim',-60.4,'cut0','pad - 0.05')}{sk('in_1',-56.,'cut1','pad - 0.05')}{sk('in_2',-51.,'cut2','pad - 0.05')}{sk('in_3',-46.,'cut3','pad - 0.05')}  sleeve = loft([rim, throat_1, throat_2, throat_3])
  inside_cut = cut(loft: [in_rim, in_1, in_2, in_3])
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, -60.4, 0], z: [0, -1, 0], x: [1, 0, 0])
}}
'''
files['rear_pad.part']=HEAD+f'''part "Rear pad" {{
  // Soft gasket between the rear plate and the trim, with a sleeve around the plug.
  material "TPU 95A" (density: 1210 kg/m3)
  color "#c2c6cc"
  made by print(walls: 4, infill: 100)
  or made by "cut 1.5 mm EPDM foam tape"
  param pad: length = 1.5 in 0..3 "Pad gap to the trim"
{outl(RW,-47.,'cut')}  let flange = {fmt(FX)}
{sk('out_0',-3.,'cut0','0.05')}{sk('out_1',-7.,'cut1','0.05')}{sk('out_2',-12.,'cut2','0.05')}{sk('out_3',-18.,'cut3','0.05')}{sk('in_0',-3.,'cut0','pad - 0.05')}{sk('in_1',-7.,'cut1','pad - 0.05')}{sk('in_2',-12.,'cut2','pad - 0.05')}{sk('in_3',-18.,'cut3','pad - 0.05')}  sleeve = loft([out_3, out_2, out_1, out_0])
  collar = extrude(out_0, 4, down: true)
  sketch flange_plan on xz(-0.2) {{ outline = spline(flange) }}
  gasket = extrude(flange_plan, 2, down: true)
  inside_cut = cut(loft: [in_3, in_2, in_1, in_0])
  inside_cut_2 = cut(in_0, depth: 10)
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, 2.2, 0], z: [0, 1, 0], x: [1, 0, 0])
}}
'''
# ---------------------------------------------------------------- bought hardware
def bolt(title,d,head_d,head_h,key,length,des,sizes):
    return HEAD+f'''part "{title}" {{
{ST}  designation "{des}"
  param length: length = {length} in {sizes} "Length"
  sketch head_plan on xy {{ head = circle(d: {head_d}) }}
  head = extrude(head_plan, {head_h})
  head_edge = chamfer(edges(head.top, head.sides), {min(.8,head_h*.12):.2f})
  sketch key_plan on head.top {{ key = ngon(6, across: {key}) }}
  key = cut(key_plan, depth: {head_h*.55:.1f})
  sketch shank_plan on xy {{ shank = circle(d: {d}) }}
  shank = extrude(shank_plan, length, down: true)
  shank_tip = chamfer(edges(shank.bottom, shank.sides), {d*.1:.1f})
  frame under_head = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
}}
'''
def ring(title,shape,hole,h,des):
    return HEAD+f'''part "{title}" {{
{ST}  designation "{des}"
  sketch plan on xy {{ outline = {shape} - circle(d: {hole}) }}
  body = extrude(plan, {h})
  frame underside = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
  frame topside = place(origin: [0, 0, {h}], z: [0, 0, 1], x: [1, 0, 0])
}}
'''
files['bolt_m8.part']=bolt('Clamp bolt M8',8,13,8,6,80,'ISO 4762 M8 x {length}','60..120')
files['bolt_m6.part']=bolt('Wrist bolt M6',6,10,6,5,30,'ISO 4762 M6 x {length}','20..50')
files['bolt_m5.part']=bolt('Bolt M5',5,8.5,5,4,20,'ISO 4762 M5 x {length}','10..50')
files['nut_m8.part']=ring('Nut M8','ngon(6, across: 13)',8,6.5,'ISO 4032 M8')
files['washer_m8.part']=ring('Washer M8','circle(d: 16)',8.4,1.6,'ISO 7089 M8')
files['nut_m6.part']=ring('Nut M6','ngon(6, across: 10)',6,5.2,'ISO 4032 M6')
files['nut_m5.part']=ring('Nut M5','ngon(6, across: 8)',5,4,'DIN 934 M5')
files['thumbscrew.part']=HEAD+f'''part "Hinge thumbscrew M5" {{
  material "304 stainless"
  color "#7fb0e6"
  bought
  designation "M5 x 20 action camera thumbscrew"
  sketch grip_plan on xy {{ outline = round(circle(d: 14) + spin(circle(d: 5, center: [7, 0]), count: 3), 1.5) }}
  grip = extrude(grip_plan, 8)
  sketch shank_plan on xy {{ shank = circle(d: 5) }}
  shank = extrude(shank_plan, 20, down: true)
  frame under_head = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
}}
'''
files['camera.part']=HEAD+f'''part "Osmo Action 4 with adapter" {{
  // rough: stand-in for the DJI Osmo Action 4 (70.5 x 44.2 x 32.8 mm, 145 g) on its quick-release adapter. Not to be made.
  // Y = 0 is the hinge axis's plane; the lens looks toward -Y.
  mass 172 g
  color "#777b82"
  bought
  param rise: length = 17 in 12..25 "Hinge to the camera's underside"
  sketch body_plan on xz(16.4) {{ body = rect(70.5, 44.2, center: [0, rise + 22.1], corner: 6) }}
  body = extrude(body_plan, 32.8 - 4, down: true)
  sketch lens_plan on xz(16.3) {{ lens = rect(27, 27, center: [18.5, rise + 28], corner: 7) }}
  lens = extrude(lens_plan, 4)
  sketch glass_plan on xz(20.3) {{ glass = circle(d: 17, center: [18.5, rise + 28]) }}
  glass = cut(glass_plan, depth: 0.8)
  sketch adapter_plan on xz(12) {{ adapter = rect(34, 5.5, center: [0, rise - 2.65], corner: 1.5) }}
  adapter = extrude(adapter_plan, 24, down: true)
  sketch prong_view on yz {{ outline = circle(d: 14.6) + rect(14.6, rise - 4, center: [0, (rise - 4) / 2]) }}
  prong_a = extrude(prong_view, 2.9, from: 1.7)
  prong_b = extrude(prong_view, 2.9, from: 0 - 4.6)
  frame side = place(origin: [6, 0, 0], z: [1, 0, 0], x: [0, 0, 1])
  pin_hole = hole(side, at: [0, 0], d: 5.2)
  frame hinge = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 0, 1])
  frame lens_centre = place(origin: [18.5, -19.5, rise + 28], z: [0, -1, 0], x: [1, 0, 0])
}}
'''
files['main.asm']=HEAD+f'''assembly "IONIQ 5 N seat camera mount" {{
  // Clamps an action camera to the front passenger seat's shoulder opening, on the side toward the middle of the car.
  param side: count = 0 in 0..1 "Car: 0 right-hand drive, 1 left-hand drive"
  param height_click: count = 3 in -1..6 "Arm height, clicks of 9 deg"
  param extend_click: count = 5 in 0..12 "Arm length, clicks of 5 mm"
  param pan_click: count = 0 in -9..9 "Camera pan, clicks of 10 deg"
  param tilt: angle = 7 in -60..60 "Camera tilt"
  let way = [-1, 1][side]
  let lift = height_click * 9 deg
  let arm_low = [-54 deg, -9 deg][side]
  let arm_high = [9 deg, 54 deg][side]
  let level_low = [126 deg, -9 deg][side]
  let level_high = [189 deg, 54 deg][side]
  let level_at = [180 deg - lift, lift][side]
  // The two plates are the only parts that differ between the cars. All others turn over.
  use front_plate = part("front_plate.part", mirror: [yz, none][side])
  use rear_plate = part("rear_plate.part", mirror: [yz, none][side])
  use front_pad = part("front_pad.part", mirror: [yz, none][side])
  use rear_pad = part("rear_pad.part", mirror: [yz, none][side])
  use arm = part("arm.part")
  use slider = part("slider.part")
  use clamp_bar = part("clamp_bar.part")
  use head = part("head.part")
  use fork = part("fork.part")
  use knob = part("knob.part")
  use camera = part("camera.part")
  use clamp_bolt = part("bolt_m8.part")
  use clamp_nut = part("nut_m8.part")
  use lock_nut = part("nut_m8.part")
  use front_washer = part("washer_m8.part")
  use lock_washer = part("washer_m8.part")
  use wrist_bolt = part("bolt_m6.part")
  use wrist_nut = part("nut_m6.part")
  use pan_bolt = part("bolt_m5.part", length: 30)
  use pan_nut = part("nut_m5.part")
  use arm_bolts = part("bolt_m5.part", length: 30, copies: 2)
  use arm_nuts = part("nut_m5.part", copies: 2)
  use thumbscrew = part("thumbscrew.part")
  use hinge_nut = part("nut_m5.part")
  frame opening = place(origin: [0, 0, 0], z: [0, 0, 1], x: [way, 0, 0])
  frame bolt_line = place(origin: [0, -51, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame clamp_nut_line = place(origin: [0, 1.1, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame arm_axis = place(origin: [0, 9.5, 0], z: [0, -1, 0], x: [way, 0, 0])
  joint front_place = fixed(opening, front_plate.origin, same_way: true)
  joint rear_place = fixed(opening, rear_plate.origin, same_way: true)
  joint front_pad_place = fixed(opening, front_pad.origin, same_way: true)
  joint rear_pad_place = fixed(opening, rear_pad.origin, same_way: true)
  joint front_washer_place = fixed(bolt_line, front_washer.underside)
  joint clamp_bolt_place = fixed(front_washer.topside, clamp_bolt.under_head)
  joint clamp_nut_place = fixed(clamp_nut_line, clamp_nut.underside)
  // Joint 1: raises and lowers the arm in clicks of 9 degrees.
  joint height = revolute(arm_axis, arm.hub, limit: arm_low..arm_high, at: way * lift)
  joint lock_washer_place = fixed(arm.knob_seat, lock_washer.underside)
  joint lock_nut_place = fixed(lock_washer.topside, lock_nut.underside)
  joint knob_place = fixed(lock_washer.topside, knob.seat, same_way: true)
  // Joint 2: the extender, in clicks of 5 mm.
  joint extend = prismatic(arm.rail, slider.rail, same_way: true, limit: 0..60, at: extend_click * 5)
  joint bar_place = fixed(arm.clamp_place, clamp_bar.seat, same_way: true)
  joint arm_bolt_1 = fixed(arm.bolt_seats, arm_bolts[0].under_head)
  joint arm_bolt_2 = fixed(arm.bolt_seat_2, arm_bolts[1].under_head)
  joint arm_nut_1 = fixed(clamp_bar.nut_seat_1, arm_nuts[0].underside)
  joint arm_nut_2 = fixed(clamp_bar.nut_seat_2, arm_nuts[1].underside)
  // Joint 3: levels the camera, in the same 9 degree clicks as the arm, so the same number of clicks brings it back to level.
  joint level = revolute(slider.wrist_axis, head.joint_face, same_way: true, limit: level_low..level_high, at: level_at)
  joint wrist_bolt_place = fixed(slider.bolt_seat, wrist_bolt.under_head)
  joint wrist_nut_place = fixed(head.nut_seat, wrist_nut.underside)
  // Joint 4: turns the camera left and right in clicks of 10 degrees.
  joint pan = revolute(head.pan_axis, fork.pan_axis, same_way: true, limit: -90..90 deg, at: pan_click * 10 deg)
  joint pan_bolt_place = fixed(head.pan_bolt_seat, pan_bolt.under_head)
  joint pan_nut_place = fixed(fork.nut_seat, pan_nut.underside)
  // Joint 5: the ordinary action camera hinge.
  joint tilting = revolute(fork.hinge, camera.hinge, same_way: true, limit: -60..60 deg, at: tilt)
  joint thumbscrew_place = fixed(fork.hinge_head, thumbscrew.under_head)
  joint hinge_nut_place = fixed(fork.hinge_nut_seat, hinge_nut.underside)
  fit clamp_threads = threaded(clamp_bolt, clamp_nut)
  fit lock_threads = threaded(clamp_bolt, lock_nut)
  fit wrist_threads = threaded(wrist_bolt, wrist_nut)
  fit pan_threads = threaded(pan_bolt, pan_nut)
  fit arm_threads = threaded(arm_bolts, arm_nuts)
  fit hinge_threads = threaded(thumbscrew, hinge_nut)
}}
'''
import json,time
files['design.json']=json.dumps({"v":1,"createdOnFiles":{"v":1,"at":"2026-12-22T01:50:00Z"},"title":"IONIQ 5 N seat camera mount","units":"metric","couldInjure":True,"suggest":[{"title":"Try it","about":"Move the arm through its clicks"},{"title":"Build it","about":"Print settings, parts and assembly"}]},indent=1)
if __name__=='__main__':
    import os
    for k,v in files.items(): open(OUT+k+('' if k.endswith('.json') else '.txt'),'w').write(v)
