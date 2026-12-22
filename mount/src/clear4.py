import re,json; src=open('clear.py').read().split("P=pose()")[0]; exec(src)
bad=[]; near={}
for h in range(-18,55,9):
    for e in (0,20,40,60):
        for p in range(-90,91,10):
            for t in (-45,-20,0,20,45):
                P=pose(h,e,None,p,t); X=parts['camera'][::3]@P['camera'][:3,:3].T+P['camera'][:3,3]; d=float(K.query(X,distance_upper_bound=30,workers=2)[0].min())
                if d<4: bad.append((h,e,p,t,round(d,1)))
print(len(bad)); 
for h in range(-18,55,9): print(h,[b[1:] for b in bad if b[0]==h][:14],len([b for b in bad if b[0]==h]))
