"""OUT MODE specs… : renders p_*.pkl from photo cameras (see view.py)"""
import pickle,sys,glob,json,numpy as np,cv2,ph; from view import render,look,D,shade; from kit import finish
COL=json.load(open('cols.json'))
def load(pats=('p_*.pkl',)):
    Vs=[];Fs=[];Ns=[];C=[];n=0
    for g in pats:
        for f in sorted(glob.glob(g)):
            for p in pickle.load(open(f,'rb')):
                nd,mat,V,N,F,uv=finish(p)
                if mat in('x_glass','x_lens','x_glass_d') or mat.startswith('x_glass_'): continue
                Vs.append(V);Fs.append(F+n);Ns.append(N[F]);C.append(np.tile(np.array(COL.get(mat.split('#')[0],(.5,.1,.5)))*float((mat+'#1').split('#')[1]),(len(F),1)));n+=len(V)
    return np.vstack(Vs),np.vstack(Fs),np.vstack(Ns),np.vstack(C)
if __name__=='__main__':
    a=sys.argv[1:]; S=load(); out=[]
    for sp in a[2:]:
        k,*r=sp.split(':'); W=1400
        if k=='cam': v=[float(q) for q in r[0].split(',')]; b=[float(q) for q in r[1].split(',')] if len(r)>1 else (0,300,1500,1200); im,_,_=render(S,look(v[:3],v[3:6],v[6]),b,W,a[1])
        else:
            b=[float(q) for q in r[0].split(',')] if r and r[0] else (0,150,1500,850); im,h,z=render(S,np.array(D['C'][k]),b,W,a[1])
            if len(r)>1:
                g,_,_=ph.crop(k,b,W,.4 if 'l' in r[1] else 0); g=cv2.resize(g,(im.shape[1],im.shape[0]))
                if 's' in r[1]: im=np.vstack([im,g])
                else: im=np.where(h[...,None],(g*.5+im*.5).astype('u1'),g)
        out.append(im)
    w=max(o.shape[1] for o in out); cv2.imwrite(a[0],np.vstack(out),[1,88])
