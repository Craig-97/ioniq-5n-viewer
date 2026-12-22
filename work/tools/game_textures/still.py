"""bend the straight-line pictures as the fitted lens does and lay them under the stills: still.py PREFIX OUT names.."""
from fits import *
import sys; pre,out=sys.argv[1:3]; P_=json.load(open(SC+'w_gfx/fits.json')); w=.62; NM=dict(dash3='xbBPRNTsHUA_maxres3',dash1='xbBPRNTsHUA_maxres1',nhd3='nhdEPkt4FVU_maxres3',zpd1='zpdY9j-MTD4_maxres1',zpd2='zpdY9j-MTD4_maxres2',nhd1='nhdEPkt4FVU_maxres1',nhd2='nhdEPkt4FVU_maxres2')
rows=[]
for k in sys.argv[3:]:
    a=cv2.imread(f'{pre}_{k}.png'); f,q=P_[k][5],P_[k][7]; X,Y=np.meshgrid(np.arange(1280)+.5,np.arange(720)+.5); u=(X-640)/f; v=(Y-360)/f; r=np.hypot(u,v)+1e-9; r0=np.tan(np.arctan(r*q)/q); s=r0/r; b=cv2.remap(a,(640+u*s*f*w-.5).astype('f4'),(360+v*s*f*w-.5).astype('f4'),cv2.INTER_CUBIC); im=cv2.imread(SC+'yt_frames/'+NM[k]+'.jpg')
    rows.append(np.concatenate([im,b],1))
cv2.imwrite(out,np.concatenate(rows))
