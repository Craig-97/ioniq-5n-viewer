import sys,numpy as np,cv2
from PIL import Image,ImageDraw
import grid
def clz(k,x0,y0,x1,y1,out,W=1500,clip=6.,st=10):
    im=Image.open(grid.R+grid.V[k]).convert('RGB'); s=im.width/1900; z=W/(x1-x0); c=im.crop([round(v*s) for v in (x0,y0,x1,y1)]).resize((W,round((y1-y0)*z)),Image.LANCZOS); a=np.asarray(c).astype(float).mean(2)/255; a=np.log(a+.012); a=cv2.GaussianBlur(a,(0,0),1.2); a=(a-a.min())/(a.max()-a.min()); a=cv2.createCLAHE(clip,(5,5)).apply((a*255).astype('uint8')); c=Image.fromarray(a).convert('RGB'); d=ImageDraw.Draw(c,'RGBA')
    for x in range(int(np.ceil(x0/st))*st,int(x1)+1,st): X=(x-x0)*z; d.line([(X,0),(X,c.height)],fill=(255,255,0,55)); d.text((X+2,1),str(x),fill=(255,60,60,255))
    for y in range(int(np.ceil(y0/st))*st,int(y1)+1,st): Y=(y-y0)*z; d.line([(0,Y),(c.width,Y)],fill=(255,255,0,55)); d.text((1,Y+1),str(y),fill=(0,255,255,255))
    c.save(grid.R+'g/'+out+'.jpg',quality=92)
a=sys.argv; clz(a[1],*map(float,a[2:6]),a[6],st=int(a[7]))
