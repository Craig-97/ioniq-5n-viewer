"""Camera, fork and head at the ends of pan and tilt against the seat (dense surface samples, nearest-point tree)."""
import re; src=open('clear.py').read().split("P=pose()")[0]; exec(src)
w={}
for h in range(-18,55,9):
    for e in (0,60):
        for p in (-90,-60,-30,0,30,60,90):
            for t in (-45,0,45):
                P=pose(h,e,None,p,t)
                for n in ('camera','fork'):
                    g,q=gap(n,P[n])
                    if g<w.get(n,(99,))[0]: w[n]=(round(float(g),1),h,e,p,t)
print(w)
