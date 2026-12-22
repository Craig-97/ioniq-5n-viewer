"""The suit as it is sewn: a loose, smooth skin round the standing body (level set of a softened distance field), open at neck, wrists and ankles, remeshed in even quads. Out: k/pattern.npz"""
from pose import *
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf,map_coordinates,label
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
H=.004; TARGET=int(os.environ.get('QUADS',9000))
EASE={'spine01':.014,'spine02':.017,'spine03':.030,'spine04':.036,'spine05':.030,'root':.024,'pelvis':.022,'clavicle':.010,'shoulder01':.010,'upperarm01':.018,'upperarm02':.020,'lowerarm01':.019,'lowerarm02':.013,'wrist':.007,'upperleg01':.023,'upperleg02':.024,'lowerleg01':.026,'lowerleg02':.026,'foot':.016,'neck01':.009,'neck02':.008,'neck03':.007,'breast':.016}
def ease(B):
    kk=float(os.environ.get('EK','1.5')); e=np.array([EASE.get(b.split('.')[0],.008)*(1 if b.startswith(('neck','clav')) else kk) for b in B.B]); e=B.W@e; h=B.h; V=B.V
    for S in 'LR':       # sleeves narrow to the knitted cuff, trouser legs to the ankle
        a,b=h['lowerarm01.'+S],h['wrist.'+S]; t=((V-a)@(b-a))/((b-a)@(b-a)); k=(B.W[:,[B.ix['lowerarm01.'+S],B.ix['lowerarm02.'+S],B.ix['wrist.'+S]]].sum(1)>.5); e=np.where(k,np.interp(t,[0,.55,.80,.93,1],np.array([.019,.017,.014,.0045,.0035])*kk),e)
        a,b=h['lowerleg01.'+S],h['foot.'+S]; t=((V-a)@(b-a))/((b-a)@(b-a)); k=(B.W[:,[B.ix['lowerleg01.'+S],B.ix['lowerleg02.'+S]]].sum(1)>.5); e=np.where(k,np.interp(t,[0,.4,.75,.9,1],np.array([.025,.024,.026,.018,.010])*kk),e)
    return e
def field(V,F,lo,hi,h=H):
    n=np.ceil((hi-lo)/h).astype(int)+1; R=RI(trimesh.Trimesh(V,F,process=False)); x,y=np.meshgrid(np.arange(n[0]),np.arange(n[1]),indexing='ij'); o=np.stack([lo[0]+x*h+1.3e-5,lo[1]+y*h+1.7e-5,0*x+lo[2]-.05],-1).reshape(-1,3)
    l,i,_=R.intersects_location(o,np.tile([0,0,1.],(len(o),1)),multiple_hits=True); occ=np.zeros((n[0]*n[1],n[2]+1),np.int32); k=np.clip(np.ceil((l[:,2]-lo[2])/h).astype(int),0,n[2]); np.add.at(occ,(i,k),1); O=(np.cumsum(occ,1)%2==1)[:,:n[2]].reshape(n[0],n[1],n[2]); return O,(edt(~O)-edt(O))*h
def cuts(B):
    """planes (point, outward direction, bones) where the suit ends"""
    h=B.h; o=[]
    for S in 'LR':
        a,b=h['lowerarm01.'+S],h['wrist.'+S]; d=nz(b-a); o.append((b-d*.012,d,.12)); a,b=h['lowerleg01.'+S],h['foot.'+S]; d=nz(b-a); o.append((b-d*.030,d,.16))
    a=h['neck01']; d=nz(np.array([0,1.,.30])); o.append((a+d*.030,d,.11)); return o
def build():
    B=Body(); lo=B.V.min(0)-.05; hi=B.V.max(0)+.05; e=ease(B); O,D=field(B.V,B.F,lo,hi); D=gf(D.astype('f4'),3.2); g=np.stack(np.meshgrid(*[np.arange(n) for n in D.shape],indexing='ij'),-1); band=(D<.09); P=lo+g[band]*H; d,i=cKDTree(B.V).query(P,k=6,workers=2); w=1/(d+.004)**2; E=np.full(D.shape,.012,'f4'); E[band]=(e[i]*w).sum(1)/w.sum(1); E=gf(E,3.); f=D-E
    for p,d,r in cuts(B): q=lo+g*H-p; ax=q@d; rad=np.sqrt(np.maximum((q*q).sum(-1)-ax*ax,0)); f=np.where((rad<r)&(ax>-.03)&(ax<.45),np.maximum(f,ax+0*rad),f)
    V,F,_,_=marching_cubes(f,0.); V=lo+V*H; lab=trimesh.graph.connected_component_labels(np.concatenate([F[:,:2],F[:,1:]]),node_count=len(V)); F=F[lab[F[:,0]]==np.bincount(lab[F[:,0]]).argmax()]; u,i=np.unique(F,return_inverse=True); m=trimesh.Trimesh(V[u],i.reshape(-1,3),process=False); print('raw',len(m.vertices),len(m.faces),m.volume)
    if m.volume<0: m.invert()
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('p'); trimesh.smoothing.filter_taubin(m,iterations=6); me.from_pydata((np.asarray(m.vertices)*100).tolist(),[],m.faces.tolist()); ob=bpy.data.objects.new('p',me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True); print(bpy.ops.object.quadriflow_remesh(target_faces=TARGET,use_preserve_boundary=False,use_preserve_sharp=False,use_mesh_symmetry=False,smooth_normals=False,seed=3)); me=ob.data; V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)/100; Q=[list(p.vertices) for p in me.polygons]; print('quads',len(V),len(Q),{len(q) for q in Q}); Q=np.array([q if len(q)==4 else q+[q[-1]] for q in Q])
    # take the caps off, and let the open edges end on the cutting planes
    c=V[Q].mean(1); n=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]); n=nz(n); keep=np.ones(len(Q),bool); rim=[]
    for p,d,r in cuts(B): q=c-p; ax=q@d; rad=np.sqrt(np.maximum((q*q).sum(1)-ax*ax,0)); keep&=~((rad<r)&(ax>-.0045)&(ax<.3))
    Q=Q[keep]; lab=trimesh.graph.connected_component_labels(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),node_count=len(V)); big=np.bincount(lab[Q[:,0]]).argmax(); Q=Q[lab[Q[:,0]]==big]; u,i=np.unique(Q,return_inverse=True); V=V[u]; Q=i.reshape(-1,4)
    e=np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1); ue,ce=np.unique(e,axis=0,return_counts=True); bv=np.unique(ue[ce==1])
    for p,d,r in cuts(B): q=V[bv]-p; ax=q@d; k=(np.abs(ax)<.02)&(np.linalg.norm(q-ax[:,None]*d,axis=1)<r); V[bv[k]]-=ax[k][:,None]*d
    # weights from the body under it
    m=trimesh.Trimesh(B.V,B.F,process=False); 
    d,j=cKDTree(B.V).query(V,k=8,workers=2); w=1/(d+.003)**2; w/=w.sum(1)[:,None]; Ws=np.einsum('vk,vkb->vb',w,B.W[j]); E=np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1); E=np.unique(E[E[:,0]!=E[:,1]],axis=0); from scipy.sparse import coo_matrix; A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(V),)*2).tocsr(); A=A.multiply(1/np.maximum(A.sum(1),1)).tocsr()
    for _ in range(2): Ws=.5*Ws+.5*(A@Ws)
    el=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1); print('edge mm',np.round(np.quantile(el,[.02,.5,.98])*1000,2)); np.savez(K+'/pattern.npz',V=V,Q=Q,W=Ws,E=E); return V,Q
if __name__=='__main__':
    from look import *; V,Q=build(); F=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]; B=Body(); c=(.25,.35,.6)
    save(W+'/pics/pattern.jpg',[shade([(V,F,c),(B.V,B.F,(.75,.6,.5))],e,t,28,(700,900)) for e,t in (((0,0.1,4),(0,0,0)),((3,.4,-2.6),(0,0,0)),((.5,1.2,1.2),(.1,.6,0)),((.3,-.9,1),(.1,-.2,.1)))],4)
