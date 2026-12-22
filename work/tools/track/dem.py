import numpy as np,cv2,math,glob,re
D='/tmp/claude-0/s/702872811153/scratchpad/kh/'
from pyproj import Transformer
def mosaic(z):
    F=[(int(a),int(b),f) for f in glob.glob(D+f'terr/{z}_*.png') for a,b in [re.findall(r'_(\d+)_(\d+)\.png',f)[0]]]
    x0=min(f[0] for f in F); y0=min(f[1] for f in F); x1=max(f[0] for f in F); y1=max(f[1] for f in F); H=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    for x,y,f in F:
        i=cv2.imread(f)[...,::-1].astype(np.float32); H[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=i[...,0]*256+i[...,1]+i[...,2]/256-32768
    return H,x0,y0
if __name__=='__main__':
    H,x0,y0=mosaic(15); print(H.shape,H.min(),H.max())
    n=2**15; T=Transformer.from_crs(32630,4326,always_xy=True); cx,cy=468516,6220608
    g=np.arange(-600,601,2.); X,Y=np.meshgrid(cx+g,cy-g*.8); lo,la=T.transform(X,Y); px=((lo+180)/360*n-x0)*256-.5; py=((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0)*256-.5
    Z=cv2.remap(H,px.astype(np.float32),py.astype(np.float32),cv2.INTER_LINEAR); print(Z.min(),Z.max())
    gy,gx=np.gradient(Z,1.6,2.); sh=np.clip(.6+ -gx*1.5+gy*1.5,0,1); v=(Z-Z.min())/(Z.max()-Z.min()); im=cv2.applyColorMap((v*255).astype(np.uint8),cv2.COLORMAP_VIRIDIS)*sh[...,None]
    for l in range(int(Z.min()),int(Z.max())+1,2): im[np.abs(Z-l)<.05+np.hypot(gx,gy)*.7]=255 if l%10==0 else 0
    cv2.imwrite(D+'out/dem.png',im)
