"""Where a spot is, in mm.
tri.py U33:812,455 O56:640,410 [..]        the same spot marked in two or more photos -> position and how well the rays meet
tri.py U33:812,455 x=120 | y=.. | z=..     one photo, and the plane the spot lies in
tri.py -p X,Y,Z [..]                       where mm points fall in every photo that can see them"""
import sys; from cam import *
a=sys.argv[1:]
if a[0]=='-p':
    for s in a[1:]:
        X=[float(q) for q in s.split(',')]; print(s,{v:np.round(proj(v,X)[0][0]).astype(int).tolist() for v in C if proj(v,X)[1][0]>0 and (proj(v,X)[0][0]>0).all() and proj(v,X)[0][0][0]<1500 and proj(v,X)[0][0][1]<PH[v]['h']})
else:
    R=[(s.split(':')[0],*map(float,s.split(':')[1].split(','))) for s in a if ':' in s]; pl=[s for s in a if '=' in s]; B=[ray(*r) for r in R]
    if pl: i='xyz'.index(pl[0][0]); v=float(pl[0][2:]); o,d=B[0]; print(np.round(o+d*(v-o[i])/d[i],1).tolist())
    else:
        M=sum(np.eye(3)-np.outer(d,d) for _,d in B); X=np.linalg.solve(M,sum((np.eye(3)-np.outer(d,d))@o for o,d in B)); ang=max(np.degrees(np.arccos(np.clip(abs(p[1]@q[1]),-1,1))) for p in B for q in B); print(np.round(X,1).tolist(),'miss px',{r[0]:round(float(np.linalg.norm(proj(r[0],X)[0][0]-r[1:])),1) for r in R},f'rays cross at {ang:.0f} deg'+(' (weak)' if ang<6 else ''))
