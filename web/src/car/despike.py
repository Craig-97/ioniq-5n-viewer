"""boundary corners that stand out of the line between their neighbours (a missing sliver) are put back on it"""
import pickle,numpy as np; from panels import loops_of
def run(f='skin.pkl'):
    S=pickle.load(open(f,'rb')); V=S['body']['V']; n=0
    for l in loops_of(S['body']['F']):
        l=np.array(l); 
        for q in range(2):
            a,b,c=V[np.roll(l,1)],V[l],V[np.roll(l,-1)]; u=c-a; L=np.linalg.norm(u,axis=1); h=np.linalg.norm(b-(a+c)/2,axis=1); 
            aa,cc=V[np.roll(l,2)],V[np.roll(l,-2)]; ok=(np.linalg.norm(np.cross(a-aa,cc-c),axis=1)/np.linalg.norm(a-aa,axis=1)/np.linalg.norm(cc-c,axis=1)<.35)
            s=np.linalg.norm(np.cross(b-a,c-b),axis=1)/(np.linalg.norm(b-a,axis=1)*np.linalg.norm(c-b,axis=1)); bad=(s>.5)&ok&(h<20)
            for i in np.where(bad)[0]: print(l[i],V[l[i]].round(1),'->',((a[i]+c[i])/2).round(1)); V[l[i]]=(a[i]+c[i])/2; n+=1
            if not bad.any(): break
    pickle.dump(S,open(f,'wb')); return n
if __name__=='__main__': print(run(),'moved')
