"""Dimensions read back from the finished mesh (mm, world frame: x right, y rearward, z up from the floor line of the rails)."""
import pickle,numpy as np,geo
M=pickle.load(open('../refs/mesh.pkl','rb')); g=lambda *k:np.concatenate([m['v'] for m in M if m['name'].startswith(k)])
A=(geo.TILT*geo.Rp).as_matrix(); b=-A@geo.J0-[0,0,geo.FLOOR]; S=lambda W:(W-b)@A
back=('headrest','bolster','insert','rear_','trim','centre_block'); B=S(g(*back)); a=np.concatenate([m['v'] for m in M])
p=lambda n,v:print(f'{n}|{v}')
p('overall W x D x H',np.round(a.max(0)-a.min(0))); 
soft=g('headrest','bolster','insert','rear_','cushion'); p('upholstery W x D x H',np.round(soft.max(0)-soft.min(0)))
p('backrest width max',round(np.ptp(B[:,0]))); p('backrest length along back',round(np.ptp(B[:,2])))
for z in (250,200,150,100,0,-100,-200,-300,-400,-500):
    q=B[np.abs(B[:,2]-z)<4]; p(f'backrest width at z={z}',round(np.ptp(q[:,0])))
c=geo.C; tr=np.asarray(geo.tr); rt=np.asarray(geo.rt)
p('cutout front outline',(round(2*tr[:,0].max(),1),round(np.ptp(tr[:,2]),1))); p('cutout rear outline',(round(2*rt[:,0].max(),1),round(np.ptp(rt[:,2]),1)))
C=g('cushion'); L=geo.TILT.inv().apply(C+[0,0,geo.FLOOR]); p('cushion W',round(np.ptp(L[:,0]))); p('cushion depth',round(np.ptp(L[:,1])))
p('front edge height top',round(g('cushion_centre')[:,2].max())); i=[m for m in M if m['name']=='insert_centre'][0]['v']; p('insert centre w',round(np.ptp(S(i)[:,0])))
p('N logo',[ (m['name'],np.round(np.ptp(S(m['v']),0),1).tolist()) for m in M if m['name'].startswith('N_')][:6]); p('plate',np.round(np.ptp(S(g('centre_block')),0),1))
v=S(g('trim')); p('trim depth y',round(np.ptp(v[:,1]),1))
print(sum(len(m['v']) for m in M),sum(len(m['f']) for m in M))
