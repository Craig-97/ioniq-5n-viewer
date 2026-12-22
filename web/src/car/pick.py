"""pick.py "ex,ey,ez>tx,ty,tz>fov" W H px,py ...   which part of car.glb / p_*.pkl a pixel of an out.js view shows"""
import sys,pickle,numpy as np,trimesh; from kit import finish; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
e,t,f=sys.argv[1].split('>'); e=np.array(e.split(','),float); t=np.array(t.split(','),float); f=np.radians(float(f)); W,H=int(sys.argv[2]),int(sys.argv[3])
z=t-e; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1.]); x/=np.linalg.norm(x); y=np.cross(x,z); o=[];d=[]
for a in sys.argv[4:]:
    u,v=map(float,a.split(',')); k=np.tan(f/2)/(H/2); d.append(z+x*(u-W/2)*k-y*(v-H/2)*k); o.append(e)
Vs,Fs,own,n=[],[],[],0; parts=[]
for g in ('side','front','rear','glass','mirror','sill','under','wipers','wheel'):
    for i,p in enumerate(pickle.load(open(f'p_{g}.pkl','rb'))):
        nd,m,V,N,F,uv=finish(p); Vs.append(V*[.988,1,1]); Fs.append(F+n); n+=len(V); own+=[len(parts)]*len(F); parts.append((g,i,nd,m,len(F)))
own=np.array(own); M=trimesh.Trimesh(np.vstack(Vs),np.vstack(Fs),process=False); d=np.array(d); d/=np.linalg.norm(d,axis=1)[:,None]
l,r,q=RI(M).intersects_location(np.array(o),d,multiple_hits=True); D=np.linalg.norm(l-e,axis=1)
for k in range(len(o)):
    j=np.where(r==k)[0]; j=j[np.argsort(D[j])][:4]; print(sys.argv[4+k],' | '.join(f'{parts[own[q[i]]]} at {l[i].round(0).tolist()}' for i in j))
