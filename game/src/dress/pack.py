"""Puts the thinned objects into one file and their pictures into three tall ones.  pack.py PARTS MODELS ASSETS
dress.bin: JSON head, then per level positions (int16, of the object's reach), normals (int8) + layer, uv (uint16, 0..1 from -1..3), index.   dress_c.jpg colour, dress_n.jpg normal x y and roughness, dress_a.jpg metal, cover, hollow shade"""
import numpy as np,json,sys,struct,cv2,glob
P,M,A=sys.argv[1:4]; S=512
KEEP='metal_tool_chest metal_toolbox tool_cart plastic_jerrycan metal_jerrycan_green metal_jerrycan propane_tank plastic_crate_01 plastic_crate_02 wooden_crate_02 cardboard_box_01 trashbag metal_trash_can<0 metal_trash_can>0 hand_truck industrial_storage_cart concrete_road_barrier power_box_01 utility_box_01 utility_box_02 water_manhole_cover ladder_sectioned_01 Barrel_01 barrel_03 exterior_aircon_unit<0 exterior_aircon_unit>0 folding_wooden_stool plastic_monobloc_chair_01 outdoor_table_chair_set_01 planter_box_01 old_tyre small_lpg_tank plastic_broom garden_hose_wall_mounted_01 security_camera_02.0 fern_02.0 fern_02.1 fern_02.2 fern_02.3 rock_moss_set_01.0 rock_moss_set_01.1 rock_moss_set_01.2 rock_07 tree_stump_01 dry_branches_medium_01.0 dry_branches_medium_01.1 dry_branches_medium_01.2 WetFloorSign_01'.split()
layer={}; C=[];N=[];X=[]
def rd(p,grey=False): a=cv2.imread(p,0 if grey else 1); return cv2.resize(a if grey else a[...,::-1],(S,S),interpolation=3).astype('f4')/255
def lay(m,k):
    key=(m,k)
    if key in layer: return layer[key]
    J=json.load(open(f'{P}/{m}.json')); q=J.get(k) or {}
    if not q.get('c'): return None
    c=cv2.imread(f'{M}/{m}/'+q['c'],-1); c=np.dstack([c]*3) if c.ndim==2 else c; al=np.ones((S,S),'f4')
    if q['alpha']!='OPAQUE':
        a=glob.glob(f'{M}/{m}/textures/*alpha*')+glob.glob(f'{M}/{m}/textures/*mask*')
        al=cv2.resize(c[...,3],(S,S),interpolation=3)/255. if c.ndim>2 and c.shape[2]==4 else rd(a[0],True) if a else al
        if al.min()>.9: print('no cover for',m,k)
    c=cv2.resize(c[...,:3][...,::-1],(S,S),interpolation=3).astype('f4')/255
    if al.min()<.5:      # colour of the leaf runs on into the empty part, or a pale rim shows from afar
        w=(al>.5).astype('f4'); f=c*w[...,None]; s=w.copy()
        for sg in(2,6,20,60): b=cv2.GaussianBlur(f,(0,0),sg); d=cv2.GaussianBlur(s,(0,0),sg); t=(s<.5)&(d>1e-3); f[t]=b[t]/d[t][...,None]; s[t]=1
        c=np.where(w[...,None]>0,c,f)
    n=rd(f'{M}/{m}/'+q['n']) if q.get('n') else np.full((S,S,3),.5,'f4'); r=rd(f'{M}/{m}/'+q['r']) if q.get('r') else np.dstack([np.ones((S,S)),np.full((S,S),q['ro']),np.full((S,S),q['me'])]).astype('f4')
    ao=r[...,0] if r[...,0].std()>.01 else np.ones((S,S),'f4'); layer[key]=len(C); C.append(c); N.append(np.dstack([n[...,0],n[...,1],r[...,1]])); X.append(np.dstack([r[...,2],al,ao])); return layer[key]
blob=bytearray(); H=[]
def put(a): 
    while len(blob)%4: blob.append(0)
    o=len(blob); blob.extend(a.tobytes()); return [o,a.size]
for name in KEEP:
    m=name.split('.')[0].strip('<>0') if name[-2:] in('<0','>0') else name.split('.')[0]; z=dict(np.load(f'{P}/{name if name[-2] not in"<>" else m}.npz'))
    if name[-2:] in('<0','>0'):      # two that stand side by side in one file
        mid=(z['P0'][:,0].min()+z['P0'][:,0].max())/2
        for l in range(3): c=z[f'P{l}'].reshape(-1,3,3)[...,0].mean(1); k=np.repeat((c<mid)==(name[-2]=='<'),3); [z.__setitem__(q+str(l),z[q+str(l)][k]) for q in'PNUM']
        lo=z['P0'].min(0); hi=z['P0'].max(0); o=[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]; [z.__setitem__(f'P{l}',z[f'P{l}']-o) for l in range(3)]; name=m+('_a' if name[-2]=='<' else '_b')
    mats=json.loads(str(z['mats'])); J=json.load(open(f'{P}/{m}.json')); R=float(np.abs(z['P0']).max()); L=[lay(m,k) for k in mats]; leaf=any((J.get(k) or {}).get('alpha','OPAQUE')!='OPAQUE' for k in mats); lods=[]
    for l in range(3):
        p,n,u,mi=(z[k+str(l)] for k in'PNUM'); la=np.array([-1 if x is None else x for x in L])[np.clip(mi,0,len(L)-1)]; k=la>=0; p,n,u,la=p[k],n[k],u[k],la[k]
        a=np.c_[np.round(p/R*32767),np.zeros(len(p))].astype('i2'); b=np.c_[np.round(n*127),la].astype('i1'); w=np.round(np.clip((u+1)/4,0,1)*65535).astype('u2'); q=np.concatenate([a.view('u1').reshape(len(a),-1),b.view('u1').reshape(len(a),-1),w.view('u1').reshape(len(a),-1)],1); _,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
        lods.append(dict(pos=put(a[i]),nor=put(b[i]),uv=put(w[i]),idx=put(inv.astype('u2' if len(i)<65536 else 'u4')),n=int(len(i))))
    lo=z['P0'].min(0); hi=z['P0'].max(0); H.append(dict(name=name,R=round(R,5),lo=lo.round(3).tolist(),hi=hi.round(3).tolist(),leaf=leaf,lods=lods))
h=json.dumps(H,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); open(A+'/dress.bin','wb').write(struct.pack('<I',len(h))+h+bytes(blob))
def save(n,I,q,ss): cv2.imwrite(A+'/'+n,(np.clip(np.concatenate(I),0,1)[...,::-1]*255+.5).astype(np.uint8),[1,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,ss,cv2.IMWRITE_JPEG_OPTIMIZE,1])
save('dress_c.jpg',C,86,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420); save('dress_n.jpg',N,84,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444); save('dress_a.jpg',X,84,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444); print(len(C),'layers',len(blob)/1e6,'MB'); print({k[1]:v for k,v in layer.items()})
