"""Perforation pitch and stitch pitch in mm from rectified photo patches."""
import numpy as np,pickle,curves as cu,grid,cv2
from side import *
C,CAM,Pp=pickle.load(open('../refs/curves.pkl','rb')); b=lambda c,t:cu.basis(len(C[c]),np.atleast_1d(t))@C[c]
def sample(view,cam,XYZ,h,seat=True):
    u=cu.project(cam,XYZ.reshape(-1,3),h).reshape(XYZ.shape[:2]+(2,)); im=np.asarray(grid.Image.open(grid.V[view] if grid.V[view][0]=='/' else grid.R+grid.V[view]).convert('L')); s=im.shape[1]/1900
    return cv2.remap(im,(u[...,0]*s).astype('f'),(u[...,1]*s).astype('f'),cv2.INTER_CUBIC),s
def peaks(p,mm,n=6):
    p=p.astype(float)-cv2.GaussianBlur(p.astype(float),(0,0),4/mm); p*=np.outer(np.hanning(p.shape[0]),np.hanning(p.shape[1])); F=np.abs(np.fft.fftshift(np.fft.fft2(p,(1024,1024)))); fr=np.fft.fftshift(np.fft.fftfreq(1024,mm)); F[np.hypot(*np.meshgrid(fr,fr))<.12]=0; o=[]
    for _ in range(n):
        i,j=np.unravel_index(F.argmax(),F.shape); o.append((round(fr[j],3),round(fr[i],3),round(F[i,j]/1e3,1))); F[max(0,i-9):i+10,max(0,j-9):j+10]=0
    return o
if __name__=="__main__":
  pass
mm=.25
# backrest insert centre panel, z -90..-200 , x -60..60 using ch curve y profile
z=np.arange(-80,-200,-mm); t=np.linspace(0,1,400); ch=b('ch',t); y=np.interp(-z,-ch[:,2],ch[:,1]); x=np.arange(-60,60,mm)
XX=np.stack([np.tile(x,(len(z),1)),np.tile(y[:,None],(1,len(x))),np.tile(z[:,None],(1,len(x)))],2)
for v,cam,h in (('K28',CAM['K28'],1267),('B56',CAM['B56'],1267),('S12',CAM['S12'],1267),('G',CAM['G'],1425)):
    p,s=sample(v,cam,XX,h); cv2.imwrite(f'../refs/g/perf_{v}.png',p); print('back',v,peaks(p,mm))
