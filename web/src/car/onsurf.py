import pickle,json,numpy as np,trimesh,ba,fit
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
S=pickle.load(open('skin.pkl','rb')); D=json.load(open('fit.json'))
_m={k:trimesh.Trimesh(v['V'],v['F'],process=False) for k,v in S.items()}
def hit(ph,q,part='body',sg=1):
    """photo pixels -> points on the left half skin (sg=-1: pixels on the car's right side)"""
    o,d=ba.rays(D['C'][ph],np.array(q,float)); o=o*[sg,1,1]; d=d/np.linalg.norm(d,axis=1)[:,None]*[sg,1,1]; t=RI(_m[part]); l,r,_=t.intersects_location(np.repeat(o[None],len(d),0),d,multiple_hits=False); out=np.full((len(d),3),np.nan); out[r]=l; return out
def pr(ph,P): return fit.cam(np.repeat(np.array([D['C'][ph]]),len(P),0),np.array(P,float))
