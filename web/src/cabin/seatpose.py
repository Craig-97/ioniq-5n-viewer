import numpy as np,trimesh,sys; from shade import *
def seat(path='../../assets/seat_lo.glb'):
    g=trimesh.load(path,process=False); VV,FF,o=[],[],0
    for n in g.graph.nodes_geometry:
        T,k=g.graph[n]; m=g.geometry[k]; v=np.asarray(m.vertices,float)/65535; v=v@T[:3,:3].T+T[:3,3]; VV.append(v); FF.append(np.asarray(m.faces)+o); o+=len(v)
    V=np.concatenate(VV)*1000; F=np.concatenate(FF); return np.stack([V[:,0],-V[:,2],V[:,1]],1),F
V,F=seat(); print(V.min(0).round(),V.max(0).round())
def place(dy,dz,rec=0,piv=(0,60,280)):
    a=np.radians(rec); W=V.copy(); 
    if rec: up=W[:,2]>330; c,s=np.cos(a),np.sin(a); y,z=W[:,1]-piv[1],W[:,2]-piv[2]; W[up,1]=(piv[1]+c*y+s*z)[up]; W[up,2]=(piv[2]-s*y+c*z)[up]
    L=[]
    for sx in (-1,1): Q=W*[1,1,1]+[sx*371,dy,dz]; L.append(trimesh.Trimesh(Q,F,process=False))
    return trimesh.util.concatenate(L)
def cush(dy,dz):
    k=(V[F][:,:,2].max(1)<330)&(V[F][:,:,1].max(1)<-20); L=[trimesh.Trimesh(V+[sx*371,dy,dz],F[k],process=False) for sx in (-1,1)]; return trimesh.util.concatenate(L)
if __name__=='__main__':
    dy,dz,rec=map(float,sys.argv[2:5])
    for v in sys.argv[1]: over(v,place(dy,dz,rec) if v=='F' else cush(dy,dz),f'/tmp/claude-0/s/702872811153/scratchpad/m/sp_{v}.jpg')
