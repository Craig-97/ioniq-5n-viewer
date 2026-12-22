"""Packs the scanned surfaces for the page.  pack.py OUTDIR
gs_col.jpg  1024 x 6144: colour divided by its own mean (0.25 = mean, sRGB), so the map of the place sets the hue.  gs_nrm.jpg: normal x, y and height.
layers: 0 asphalt, 1 old cracked asphalt, 2 mown turf, 3 rough grass, 4 gravel, 5 worn earth.   gs_sky.jpg: real sky, upper half, turned and stretched so that its sun stands where ours does"""
import cv2,numpy as np,sys
D='/home/user/ioniq5n-seat/refs/scans/'; OUT=sys.argv[1]; SE=29
L=[('asphalt/asphalt_pit_lane_diff_1k.jpg','asphalt/asphalt_pit_lane_nor_gl_1k.jpg','asphalt/asphalt_pit_lane_disp_1k.jpg',.55,1.35),
   ('asphalt/asphalt_02_diff_1k.jpg','asphalt/asphalt_02_nor_gl_1k.jpg','asphalt/asphalt_02_disp_1k.jpg',.6,1.2),
   ('grass/Grass001_1K-JPG_Color.jpg','grass/Grass001_1K-JPG_NormalGL.jpg','grass/Grass001_1K-JPG_Displacement.jpg',1.,1.),
   ('grass/Grass004_1K-JPG_Color.jpg','grass/Grass004_1K-JPG_NormalGL.jpg','grass/Grass004_1K-JPG_Displacement.jpg',1.,1.),
   ('gravel/Gravel036S_1K-JPG_Color.jpg','gravel/Gravel036S_1K-JPG_NormalGL.jpg','gravel/Gravel036S_1K-JPG_Displacement.jpg',.8,1.),
   ('soil/grass_path_2_diff_1k.jpg','soil/grass_path_2_nor_gl_1k.jpg','soil/grass_path_2_disp_1k.jpg',.8,1.)]
s2l=lambda c: np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); l2s=lambda c: np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
def wb(x,s): p=int(3*s)+2; return cv2.GaussianBlur(np.pad(x,((p,p),(p,p),(0,0)),mode='wrap').astype('f4'),(0,0),s)[p:-p,p:-p]
A=[];B=[]
for c,n,h,flat,gain in (L if 'sky' not in sys.argv else []):
    C=s2l(cv2.imread(D+c)[...,::-1]/255.); lo=wb(C,150); C=C/lo**flat*lo.mean((0,1))**flat          # large blotches would show the repeat
    m=C.mean((0,1)); C=C/m; g=C.mean(-1,keepdims=True); C=g+(C-g)*.75; C=np.clip(C**gain,0,None); C/=C.mean((0,1)); A.append(l2s(np.clip(C*.25,0,1)))
    N=cv2.imread(D+n)[...,::-1]/255.; H=cv2.imread(D+h,0).astype('f4'); H=H-wb(H[...,None],120).reshape(H.shape); a,b=np.percentile(H,[1,99]); B.append(np.dstack([N[...,0],N[...,1],np.clip((H-a)/(b-a),0,1)])); print(c.split('/')[1][:22],'mean',m.round(3),'normal spread',N[...,:2].std((0,1)).round(3))
def save(n,I,q): cv2.imwrite(OUT+'/'+n,(np.clip(I,0,1)[...,::-1]*255+.5).astype(np.uint8),[1,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444 if 'nrm' in n else cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420,cv2.IMWRITE_JPEG_OPTIMIZE,1])
if A: save('gs_col.jpg',np.concatenate(A,0),82); save('gs_nrm.jpg',np.concatenate(B,0),80)
# sky
h=cv2.imread(D+'sky/kloofendal_48d_partly_cloudy_puresky_2k.hdr',-1)[...,::-1].astype('f4'); Hh,W=h.shape[:2]; k=h.sum(2); sj,si=np.unravel_index(k.argmax(),k.shape); se=90-180*(sj+.5)/Hh; sa=360*(si+.5)/W; print('sun in the photograph',se.round(1),sa.round(1))
w,hh=2048,640; el=(np.arange(hh)+.5)/hh; el=90*(.55*el+.45*el*el); az=(np.arange(w)+.5)/w*360          # rows from the horizon up, finer near it; columns clockwise from north
es=np.where(el<SE,el*(se/SE)**(el/SE)**2*1.,se+(el-SE)*(90-se)/(90-SE)); X=((az-222+sa)%360)/360*W-.5; Y=(90-es)/180*Hh-.5; P=np.pad(h,((0,0),(8,8),(0,0)),mode='wrap'); mx,my=np.meshgrid(X+8,Y); S=cv2.remap(P,mx.astype('f4'),my.astype('f4'),cv2.INTER_CUBIC); S=np.maximum(S,0)
d=np.arccos(np.clip(np.sin(np.radians(el))[:,None]*np.sin(np.radians(SE))+np.cos(np.radians(el))[:,None]*np.cos(np.radians(SE))*np.cos(np.radians(az-222))[None],-1,1)); print('median',np.median(S,(0,1)).round(3),'horizon',S[:40].mean((0,1)).round(3),'99.5%',np.percentile(S,99.5).round(2),'near sun',S[(d>.06)&(d<.1)].mean(0).round(2))

# graded so that a level surface under it (sun disc left out, it is drawn live) gets exactly the sky light everything else was worked out with
SKYC=np.array([.47,.58,.77]); T_=np.minimum(S,3.2*np.median(S.mean(-1))*1.6); w_=np.sin(np.radians(el))*np.cos(np.radians(el))*np.gradient(el); m=(T_.mean(1)*w_[:,None]).sum(0)/w_.sum(); g=SKYC/m; print('gain',g.round(3)); T_=T_*g
Lm=T_.mean(-1,keepdims=True); T_=np.clip(Lm+(T_-Lm)*1.12,0,None)
near=np.clip(1-d/np.radians(9),0,1)[...,None]**1.5; T_=T_*(1-near)+near*np.minimum(T_,2.2)          # the photograph's own sun: calm it, ours goes on top
hz=T_[4:40].mean(0); az_=np.cos(np.radians(az-222)); A_=np.stack([np.ones(w),np.clip(az_,0,1)**3],1); c_,*_=np.linalg.lstsq(A_,hz,rcond=None); print('haze base',c_[0].round(3),'towards the sun +',c_[1].round(3),'max',T_.max().round(2),'zenith',T_[-60:].mean((0,1)).round(3),'mid',T_[300:340].mean((0,1)).round(3))
save('gs_sky.jpg',np.sqrt(np.clip(T_/4,0,1)),90)
