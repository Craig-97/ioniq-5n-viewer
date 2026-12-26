"""Adds scanned surfaces (Poly Haven, CC0) below the six that gs_col.jpg and gs_nrm.jpg hold.  scans.py TEXDIR ASSETS
6 painted metal, 7 dirty concrete, 8 plaster, 9 grey planks, 10 rusted zinc, 11 old asphalt, 12 trodden gravel and moss, 13 earth with small plants"""
import cv2,numpy as np,sys
D,A=sys.argv[1:3]; L=[('green_metal_rust',.35,1.),('dirty_concrete',.55,.9),('grey_plaster_03',.5,1.),('wood_planks_grey',.5,1.1),('rusty_metal_02',.2,1.),('asphalt_04',.25,1.15),('grass_path_3',.6,1.),('brown_mud_leaves_01',.5,1.)]
s2l=lambda c: np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); l2s=lambda c: np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
def wb(x,s): p=int(3*s)+2; return cv2.GaussianBlur(np.pad(x,((p,p),(p,p),(0,0)),mode='wrap').astype('f4'),(0,0),s)[p:-p,p:-p].reshape(x.shape)
import glob
def rd(m,k): a=cv2.imread(glob.glob(f'{D}/{m}_{k}.*')[0])[...,::-1]; return a if a.shape[0]==1024 else cv2.resize(a,(1024,1024),interpolation=3)
C0=cv2.imread(A+'/gs_col.jpg')[:6144,:,::-1]/255.; N0=cv2.imread(A+'/gs_nrm.jpg')[:6144,:,::-1]/255.; Cs=[C0];Ns=[N0]
for m,flat,gain in L:
    C=s2l(rd(m,'d')/255.); lo=wb(C,150); C=C/lo**flat*lo.mean((0,1))**flat; C/=C.mean((0,1)); C=np.clip(C**gain,0,None); C/=C.mean((0,1)); Cs.append(l2s(np.clip(C*.25,0,1)))
    N=rd(m,'n')/255.; H=rd(m,'h')[...,:1].astype('f4'); H=(H-wb(H,120))[...,0]; a,b=np.percentile(H,[1,99]); Ns.append(np.dstack([N[...,0],N[...,1],np.clip((H-a)/(b-a+1e-6),0,1)])); print(m,(s2l(rd(m,'d')/255.)).mean((0,1)).round(3),N[...,:2].std((0,1)).round(3))
def save(n,I,q,ss): cv2.imwrite(A+'/'+n,(np.clip(I,0,1)[...,::-1]*255+.5).astype(np.uint8),[1,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,ss,cv2.IMWRITE_JPEG_OPTIMIZE,1])
save('gs_col.jpg',np.concatenate(Cs),86,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420); save('gs_nrm.jpg',np.concatenate(Ns),84,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444)
