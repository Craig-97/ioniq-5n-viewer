"""Lays the pictures of gloves, boots, helmet and small things into one sheet (kit_n: slope x, slope y, roughness; kit_c: colour) and moves their uvs there."""
from bake import *; import glob
SW,SH=2048,2048
PLACE=dict(helmet=(0,0),glove=(0,0),boot=(0,0))
def main():
    fs=sorted(glob.glob(K+'/tile_*.npz')); T={os.path.basename(f)[5:-4]:np.load(f) for f in fs}; sz={k:t['n'].shape[:2] for k,t in T.items()}; o=sorted(sz,key=lambda k:-sz[k][0]); pos={}; x=y=0; rowh=0; Wd=max(1280,max(s[1] for s in sz.values()))
    Wd=int(os.environ.get('KITW',Wd))
    # shelves
    shelf=[]; 
    for k in o:
        h,w=sz[k]
        for s in shelf:
            if s[2]+w<=Wd and h<=s[1]: pos[k]=(s[2],s[0]); s[2]+=w; break
        else: y=sum(s[1] for s in shelf); shelf.append([y,h,w]); pos[k]=(0,y)
    Hd=sum(s[1] for s in shelf); n=np.full((Hd,Wd,3),.5); n[...,2]=.6; c=np.full((Hd,Wd,3),.02)
    for k,t in T.items(): (x,y),(h,w)=pos[k],sz[k]; n[y:y+h,x:x+w]=t['n']; c[y:y+h,x:x+w]=t['c']
    json.dump(dict(size=[Wd,Hd],pos={k:list(map(float,v)) for k,v in pos.items()},sz={k:list(map(float,v)) for k,v in sz.items()}),open(K+'/kit.json','w')); print('sheet',Wd,Hd,pos,'kB',jpg(K+'/kit_n.jpg',n,int(os.environ.get('KITQ',78)))//1000,jpg(K+'/kit_c.jpg',srgb(c),80,2)//1000)
if __name__=='__main__': main()
