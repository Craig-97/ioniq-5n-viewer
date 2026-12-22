"""run.py MODULES VIEWS : build the named parts at the same time (kept in /tmp cache), then lay them over the photographs"""
import sys,pickle,importlib,numpy as np,trimesh,time,os; from multiprocessing import Pool
K=os.environ.get('CAB','/tmp/claude-0/s/702872811153/scratchpad/m')+'/cab_'; ALL=['dash','wheel','console','doors','body','floor']
def one(m): O=importlib.import_module(m).parts(); pickle.dump(O,open(K+m+'.pkl','wb')); return m,sum(len(o[3]) for o in O if o[3] is not None)
def lay(a):
    from shade import over; v,mods,out=a; L=[]
    for m in mods:
        for n,mat,V,F,*r in pickle.load(open(K+m+'.pkl','rb')):
            if F is None or mat.startswith('dec') or mat in('glass','frit','belt') or n in ('driver','rear'): continue
            V=np.asarray(V,float)
            if v=='A' and m in('doors','body') and V[:,0].min()>300: continue
            if v=='A' and m=='body': F=np.asarray(F); F=F[V[F][:,:,0].max(1)<560]
            if n in('wheel','rim','hands','shoes'): V=V+[WX,0,0]
            L.append(trimesh.Trimesh(V,F,process=False))
    img=over(v,trimesh.util.concatenate(L),out+v+'.jpg'); from PIL import Image; Image.fromarray(img).save(out+v+'_s.jpg',quality=88); return v
WX=371.6
if __name__=='__main__':
    t=time.time(); b=[m for m in sys.argv[1].split(',') if m]
    with Pool(int(os.environ.get('JOBS',4))) as p:
        for m,n in p.imap_unordered(one,b): print(m,n,'triangles',round(time.time()-t,1),'s')
        have=[m for m in ALL if os.path.exists(K+m+'.pkl')]
        if len(sys.argv)>2: p.map(lay,[(v,have,K) for v in sys.argv[2]],1)
    print(round(time.time()-t,1),'s')
