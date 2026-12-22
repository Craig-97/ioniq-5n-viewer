import sys,numpy as np
from PIL import Image,ImageDraw
import grid
"""zoom.py KEY x0 y0 x1 y1 out [gamma]: crop from the ORIGINAL file, tone-lifted shadows, grid in 1900-units"""
def zoom(k,x0,y0,x1,y1,out,g=.5,W=1500,step=None):
    im=Image.open(grid.R+grid.V[k]).convert('RGB'); s=im.width/1900; c=im.crop([round(v*s) for v in (x0,y0,x1,y1)]); z=W/(x1-x0); c=c.resize((W,round((y1-y0)*z)),Image.LANCZOS); a=np.asarray(c).astype(float)/255; hi=np.percentile(a.mean(2),98.5); a=np.clip(a/hi,0,1)**g; c=Image.fromarray((a*255).astype('uint8')); d=ImageDraw.Draw(c,'RGBA'); st=step or max(5,int(round((x1-x0)/12/5))*5)
    for x in range(int(np.ceil(x0/st))*st,int(x1)+1,st): X=(x-x0)*z; d.line([(X,0),(X,c.height)],fill=(255,255,0,60)); d.text((X+2,1),str(x),fill=(255,60,60,255))
    for y in range(int(np.ceil(y0/st))*st,int(y1)+1,st): Y=(y-y0)*z; d.line([(0,Y),(c.width,Y)],fill=(255,255,0,60)); d.text((1,Y+1),str(y),fill=(80,255,255,255))
    c.save(out,quality=92)
if __name__=='__main__':
    a=sys.argv; zoom(a[1],*map(float,a[2:6]),grid.R+'g/'+a[6]+'.jpg',float(a[7]) if len(a)>7 else .5)
