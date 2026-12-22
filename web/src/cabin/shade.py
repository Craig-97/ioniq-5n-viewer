"""Ray-cast a set of meshes from a solved photo camera, for laying over the photograph."""
import numpy as np,json,trimesh; from scipy.spatial.transform import Rotation as R; from PIL import Image
from q import J
SZ=dict(F=(1500,1000),E=(1500,1000),C=(1500,996),B=(1500,1001),A=(1500,1001),H=(1500,863)); MIR=dict(F=1,E=1,C=-1,B=-1,A=-1,H=1)
SRC=dict(A='press_uk/hyundai-uk-ioniq-5-n-soultronic-orange-55.jpg',B='press_uk/hyundai-uk-ioniq-5-n-soultronic-orange-56.jpg',C='press_uk/hyundai-uk-ioniq-5-n-performance-blue-33.jpg',E='press/hyundai-ioniq-5-n-studio-0623-13.jpg',F='press2/hyundai-ioniq-5-n-barcelona-0324-62.jpg',H='press/hyundai-ioniq-5-n-debut-goodwood-2023-studio-interior-01.jpg')
def photo(v,w=1500):
    Image.MAX_IMAGE_PIXELS=None; im=Image.open('/home/user/ioniq5n-seat/refs/'+SRC[v]); im.draft('RGB',(w,w)); im=im.convert('RGB').resize((w,round(SZ[v][1]*w/1500)),Image.LANCZOS); return im.transpose(0) if MIR[v]<0 else im
def cast(v,M,k=.8):
    """M: trimesh in car mm (driver on +X); returns shaded RGB, hit mask, edge map"""
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    c=np.array(J['cams'][v]); W,H=int(1500*k),int(SZ[v][1]*k); x,y=np.meshgrid((np.arange(W)+.5)/k,(np.arange(H)+.5)/k); d=np.stack([(x-750)/c[6],(y-c[7])/c[6],np.ones_like(x)],-1).reshape(-1,3); Rr=R.from_rotvec(c[:3]).inv(); d=Rr.apply(d); d/=np.linalg.norm(d,axis=1)[:,None]
    r=RayMeshIntersector(M); o=np.broadcast_to(c[3:6],d.shape); t=r.intersects_first(o,d); hit=t>=0; n=M.face_normals[np.maximum(t,0)]; s=np.abs((n*d).sum(1)); up=n[:,2]; img=np.zeros((H*W,3)); a=.25+.55*s+.2*np.clip(up,0,1); img[hit]=a[hit,None]*255
    # edges: change of normal or of depth
    p=np.full(len(d),1e5); tri=M.triangles[np.maximum(t,0)][:,0]; den=(n*d).sum(1); den=np.where(np.abs(den)<1e-6,1e-6,den); p[hit]=(((tri-o)*n).sum(1)/den)[hit]; p=p.reshape(H,W); nn=n.reshape(H,W,3)
    e=np.zeros((H,W),bool)
    for ax in (0,1): dn=(nn*np.roll(nn,1,ax)).sum(-1)<.86; dz=np.abs(p-np.roll(p,1,ax))>np.minimum(p,np.roll(p,1,ax))*.012; e|=dn|dz
    return img.reshape(H,W,3).astype('u1'),hit.reshape(H,W),e
def over(v,M,out,k=.8,col=(0,255,140)):
    img,h,e=cast(v,M,k); ph=np.array(photo(v,int(1500*k)))[:img.shape[0]]; ph=(255*(ph/255.)**.55).astype('u1'); a=ph.copy(); a[e[:a.shape[0]]]=col; Image.fromarray(a).save(out,quality=88); return img
