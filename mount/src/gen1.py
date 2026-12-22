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
  param stop: length = 21 in 15..26 "Crush stop, short of the rear plate"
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
  frame bolt_axis = place(origin: [0, -52, 0], z: [0, -1, 0], x: [1, 0, 0])
  bolt_hole = hole(bolt_axis, at: [0, 0], d: 8.6)
  sketch head_plan on xz(62) {{ sink = circle(d: 17.5) }}
  head_sink = cut(head_plan, depth: 10)
  frame print_bed = place(origin: [0, -62, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame bolt_seat = place(origin: [0, -52, 0], z: [0, -1, 0], x: [1, 0, 0])
}}
'''
# ---------------------------------------------------------------- rear plate
L=mf.S2M(mf.R); L=L[:,[0,2]]; t,b=L[::2],L[1::2]; crest=Polygon(np.r_[t,b[::-1]]); 
fl=crest.buffer(9.).intersection(box(-47,-60,90,60)).buffer(-14).buffer(14).buffer(3).buffer(-3); FX,Fn=pts(fl)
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
{ASA}{GREY}{pr(6,50)}  param reach: length = 135 in 120..160 "Hub to open end"
  param depth: length = 19 in 16..24 "Thickness"
  // Tapered from the round hub into the box channel.
  sketch side_view on xz {{
    hub = circle(d: 50)
    taper = polygon([[0, -25], [14, -24.4], [52, -20.4], [reach, -20.4], [reach, 20.4], [52, 20.4], [14, 24.4], [0, 25]], corner: [0, 60, 60, 5, 5, 60, 60, 0])
    outline = hub + taper
  }}
  body = extrude(side_view, depth, down: true)
  outer_edge = chamfer(edges(body.back, body.sides), 1.6)
  // Channel for the slider, open toward the seat and at the end.
  sketch channel_plan on xz {{ channel = rect(reach, 30.5, center: [29 + reach / 2, 0], corner: 1) }}
  channel = cut(channel_plan, depth: 12.2)
  // Cross teeth on the channel floor lock the length every 5 mm.
  sketch rack_plan on xy {{
{rk([99.5+5*k for k in range(7)],12.6,10.9,4.3,1.0)}
  }}
  rack = extrude(rack_plan, 31, both: true)
{teeth('hub_teeth','xz',12.5,24.,40,1.4,1.)}
  frame hub_axis = place(origin: [0, depth, 0], z: [0, 1, 0], x: [1, 0, 0])
  hub_hole = hole(hub_axis, at: [0, 0], d: 8.6)
  // Two M5 bolts clamp the slider; their heads sit flush.
  clamp_holes = hole(hub_axis, at: [[102, 0], [124, 0]], d: 5.5, counterbore_d: 9.6, counterbore_depth: 5)
  frame print_bed = place(origin: [0, depth, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame hub = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame rail = place(origin: [175, 0, 0], z: [1, 0, 0], x: [0, 0, 1])
  frame knob_seat = place(origin: [0, depth, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame bolt_seats = place(origin: [102, depth - 5, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame bolt_seat_2 = place(origin: [124, depth - 5, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame clamp_place = place(origin: [113, 4.6, 0], z: [0, 1, 0], x: [1, 0, 0])
}}
'''
# ---------------------------------------------------------------- slider
ticks='\n'.join(f'    tick_{e} = rect(0.7, {5 if e%20==0 else 3}, center: [{-40-e}, {2.5 if e%20==0 else 1.5}])' for e in range(0,65,5))
nums='\n'.join(f'    number_{e} = text("{e}", height: 3.6, font: bold, at: [{-40-e}, 6.4], align: center)' for e in (0,20,40,60))
files['slider.part']=HEAD+f'''part "Slider" {{
  // Inner half of the extending arm. X = 0 is the wrist joint at its outer end; Y = 0 is the side toward the seat.
{ASA}{GREY}{pr(6,60)}  sketch bar_plan on xz {{ bar = rect(145, 30, center: [-72.5, 0], corner: 1) }}
  bar = extrude(bar_plan, 12, down: true)
  // Wrist end, as thick as the arm.
  sketch wrist_plan on xz {{
    disc = circle(d: 41)
    shoulder = polygon([[-37, -15], [-12, -16.6], [0, -20.5], [0, 20.5], [-12, 16.6], [-37, 15]], corner: [0, 14, 0, 0, 14, 0])
    outline = disc + shoulder
  }}
  wrist = extrude(wrist_plan, 19, down: true)
  wrist_edge = chamfer(edges(wrist.back, wrist.sides), 1.6)
  // Slot for the two clamp bolts, with a wider groove for the clamp bar.
  sketch slot_plan on xz {{ opening = slot(from: [-133.6, 0], to: [-50.4, 0], width: 5.7) }}
  long_slot = cut(slot_plan)
  sketch groove_plan on xz {{ opening = slot(from: [-133.6, 0], to: [-50.4, 0], width: 10.5) }}
  bar_groove = cut(groove_plan, depth: 4.6)
  // Grooves that drop over the arm's cross teeth, 5 mm apart.
  sketch rack_plan on xy {{
{rk([-140.5+5*k for k in range(20)],12.4,10.7,4.7,1.3)}
  }}
  rack = cut(rack_plan, both: true, depth: 40)
{teeth('wrist_teeth','xz',11.,19.8,40,1.4,0.)}
  // M6 wrist bolt from behind, head flush.
  frame back_axis = place(origin: [0, 19, 0], z: [0, 1, 0], x: [1, 0, 0])
  wrist_hole = hole(back_axis, at: [0, 0], d: 6.5, counterbore_d: 11.4, counterbore_depth: 6.4)
  // Scale on the top edge: read the extension in mm at the end of the arm.
  sketch scale_plan on xy(15) {{
{ticks}
{nums}
  }}
  scale_marks = cut(scale_plan, depth: 0.5)
  frame print_bed = place(origin: [-70, 0, -15], z: [0, 0, -1], x: [1, 0, 0])
  frame rail = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 0, 1])
  frame wrist_axis = place(origin: [0, -1.5, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame bolt_seat = place(origin: [0, 12.6, 0], z: [0, 1, 0], x: [1, 0, 0])
}}
'''
files['clamp_bar.part']=HEAD+f'''part "Clamp bar" {{
  // Rides in the slider's groove and holds the two M5 nuts, so the arm is locked from behind with one hex key.
{ASA}{BLUE}{pr(5,100)}  sketch tongue_plan on xz {{ tongue = slot(from: [-11, 0], to: [11, 0], width: 10) }}
  tongue = extrude(tongue_plan, 4.9)
  sketch cap_plan on xz(4.8) {{ cap = slot(from: [-11, 0], to: [11, 0], width: 15.5) }}
  cap = extrude(cap_plan, 4.8)
  cap_edge = chamfer(edges(cap.front, cap.sides), 0.8)
  frame axis_line = place(origin: [0, -9.6, 0], z: [0, -1, 0], x: [1, 0, 0])
  bolt_holes = hole(axis_line, at: [[-11, 0], [11, 0]], d: 5.5)
  sketch nut_plan on xz(9.6) {{ nuts = repeat(ngon(6, across: 8.2), at: [[-11, 0], [11, 0]]) }}
  nut_pockets = cut(nut_plan, depth: 4.2)
  frame print_bed = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame seat = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
}}
'''
# ---------------------------------------------------------------- head
files['head.part']=HEAD+f'''part "Swivel head" {{
  // Levels on the slider's wrist teeth, and carries the pan joint on top. X = 0, Z = 0 is the wrist axis; Y = 0 is the joint face.
{ASA}{GREY}{pr(6,60)}  sketch disc_plan on xz {{ disc = circle(d: 41) }}
  disc = extrude(disc_plan, 11)
  // Side view of the body: 45 degree underside, so it prints without supports.
  sketch side_view on yz {{ profile = polygon([[0, -14], [-11, -20.5], [-37.5, 6], [-37.5, 22], [0, 22]], corner: [0, 0, 5, 0, 0]) }}
  body = extrude(side_view, 33, both: true)
  // Plan view trims the front to a round nose under the pan joint.
  sketch plan_view on xy(60) {{ outline = path([-16.5, 0], line([-16.5, -21]), arc([16.5, -21], through: [0, -37.5]), line([16.5, 0])) + rect(41, 11, center: [0, -5.5]) }}
  trimmed = cut(plan_view, outside: true)
  top_edge = chamfer(edges(body.top, trimmed.walls), 0.8)
{teeth('wrist_teeth','xz',11.,19.8,40,1.4,1.).replace('draft: 30 deg)','draft: 30 deg, down: true)')}
{teeth('pan_teeth','xy(22) at_pan',9.,15.6,36,1.2).replace('xy(22) at_pan','pan_plane')}
  // M6 wrist bolt, with its nut slid in from the side.
  frame wrist_axis = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
  wrist_hole = hole(wrist_axis, at: [0, 0], d: 6.5, depth: 17.4)
  frame nut_side = place(origin: [-5.2, -11, 0], z: [-1, 0, 0], x: [0, 1, 0])
  sketch nut_slot_plan on nut_side {{ nut_slot = rect(5.5, 10.3) }}
  nut_slot = cut(nut_slot_plan, depth: 30)
  // M5 pan bolt from below.
  pan_hole = hole(pan_top, at: [0, 0], d: 5.5)
  sketch pan_sink_plan on xy(4) {{ sink = circle(d: 10, center: [0, -21]) }}
  pan_sink = cut(pan_sink_plan, depth: 30)
  frame print_bed = place(origin: [0, -5, -20.5], z: [0, 0, -1], x: [1, 0, 0])
  frame joint_face = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame pan_axis = place(origin: [0, -21, 23.3], z: [0, 0, 1], x: [1, 0, 0])
  frame pan_bolt_seat = place(origin: [0, -21, 4], z: [0, 0, -1], x: [1, 0, 0])
}}
'''.replace('  sketch pan_teeth_plan','  frame pan_top = place(origin: [0, -21, 22], z: [0, 0, 1], x: [1, 0, 0])\n  sketch pan_teeth_plan').replace('on pan_plane','on pan_top')
# ---------------------------------------------------------------- fork
files['fork.part']=HEAD+f'''part "Camera fork" {{
  // Pans on the swivel head and ends in the standard three-finger action camera hinge.
{ASA}{BLUE}{pr(6,100)}  param finger: length = 3 in 2.6..3.4 "Finger thickness"
  param gap: length = 3.3 in 3..3.6 "Gap between fingers"
  sketch base_plan on xy {{ outline = rect(30, 30, corner: 9) }}
  base = extrude(base_plan, 12)
  base_edge = chamfer(edges(base.top, base.sides), 1.2)
{teeth('pan_teeth','xy',9.,15.,36,1.2,1.).replace('draft: 30 deg)','draft: 30 deg, down: true)')}
  // Three fingers and a thicker outer one that traps the M5 nut.
  sketch finger_view on yz {{ outline = circle(d: 15, center: [0, 22.5]) + rect(15, 12.5, center: [0, 16.25]) }}
  middle = extrude(finger_view, finger, both: true)
  right_finger = extrude(finger_view, finger + 3.6, from: finger / 2 + gap)
  left_finger = extrude(finger_view, finger, from: 0 - finger * 3 / 2 - gap)
  frame hinge_side = place(origin: [finger * 3 / 2 + gap + 3.6, 0, 22.5], z: [1, 0, 0], x: [0, 1, 0])
  hinge_hole = hole(hinge_side, at: [0, 0], d: 5.2)
  sketch hinge_nut_plan on hinge_side {{ nut = ngon(6, across: 8.2) }}
  hinge_nut = cut(hinge_nut_plan, depth: 4)
  // M5 pan bolt from below, with its nut slid in from the back.
  frame under = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
  pan_hole = hole(under, at: [0, 0], d: 5.5, depth: 10.6)
  sketch nut_slot_plan on xz {{ nut_slot = rect(8.3, 4.5, center: [0, 6.25]) }}
  nut_slot = cut(nut_slot_plan, depth: 20)
  frame print_bed = place(origin: [-15, 0, 8], z: [-1, 0, 0], x: [0, 1, 0])
  frame pan_axis = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame hinge = place(origin: [0, 0, 22.5], z: [1, 0, 0], x: [0, 0, 1])
}}
'''
# ---------------------------------------------------------------- knob
files['knob.part']=HEAD+f'''part "Locking knob" {{
  // Turns the M8 lock nut that holds the arm at its angle. No tool needed.
{ASA}{BLUE}{pr(5,60)}  sketch star on xz {{ outline = round(circle(d: 41) - spin(circle(d: 13, center: [24.5, 0]), count: 8), 2) }}
  grip = extrude(star, 19, down: true)
  back_edge = chamfer(edges(grip.back, grip.sides), 1.5)
  sketch nut_plan on xz {{ nut = ngon(6, across: 13.15) }}
  nut_pocket = cut(nut_plan, depth: 8.1)
  sketch bore_plan on xz {{ bore = circle(d: 8.8) }}
  bore = cut(bore_plan, depth: 16)
  frame print_bed = place(origin: [0, 19, 0], z: [0, 1, 0], x: [1, 0, 0])
  frame seat = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
}}
'''
if __name__=='__main__':
    import os
    for k,v in files.items(): open(OUT+k+'.txt','w').write(v)
    if os.path.exists(OUT+'main.part.txt'): os.remove(OUT+'main.part.txt')
