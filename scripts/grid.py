"""grid.py key x0 y0 x1 y1 [gamma] -> zoomed crop with grid, coordinates in 1900-wide units"""
import sys,os
from PIL import Image,ImageDraw,ImageFont
import numpy as np
Image.MAX_IMAGE_PIXELS=None
R='/home/user/ioniq5n-seat/refs/'
V=dict(B56='press2/hyundai-ioniq-5-n-barcelona-0324-56.jpg',K28='press/hyundai-ioniq-5-n-korean-plates-28.jpg',S12='press/hyundai-ioniq-5-n-studio-0623-12.jpg',
G='press/hyundai-ioniq-5-n-debut-goodwood-2023-circuit-interior-bucket-seat.jpg',K54='press/hyundai-ioniq-5-n-korean-plates-54.jpg',K55='press/hyundai-ioniq-5-n-korean-plates-55.jpg',
U57='press_uk/hyundai-uk-ioniq-5-n-soultronic-orange-57.jpg',K37='press/hyundai-ioniq-5-n-korean-plates-37.jpg',K36='press/hyundai-ioniq-5-n-korean-plates-36.jpg',K35='press/hyundai-ioniq-5-n-korean-plates-35.jpg',
K25='press/hyundai-ioniq-5-n-korean-plates-25.jpg',S13='press/hyundai-ioniq-5-n-studio-0623-13.jpg',S25='press/hyundai-ioniq-5-n-studio-0623-25.jpg',S28='press/hyundai-ioniq-5-n-studio-0623-28.jpg',
U56='press_uk/hyundai-uk-ioniq-5-n-soultronic-orange-56.jpg',U55='press_uk/hyundai-uk-ioniq-5-n-soultronic-orange-55.jpg',U30='press_uk/hyundai-uk-ioniq-5-n-performance-blue-30.jpg',U51='press_uk/hyundai-uk-ioniq-5-n-soultronic-orange-51.jpg',U23='press_uk/hyundai-uk-ioniq-5-n-performance-blue-23.jpg')
def small(k,w=5700):
    p=f'{R}cache_{k}.png'
    if not os.path.exists(p):
        im=Image.open(R+V[k]); im.draft('RGB',(w,w)) ; im=im.convert('RGB'); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); im.save(p,compress_level=1)
    return Image.open(p)
def crop(k,x0,y0,x1,y1,out,tone=True,W=1500,step=None,grid=True):
    im=small(k); s=im.width/1900
    c=im.crop([round(v*s) for v in (x0,y0,x1,y1)]); z=W/(x1-x0); c=c.resize((W,round((y1-y0)*z)),Image.LANCZOS)
    if tone:
        a=np.asarray(c).astype(float)/255; l=a.mean(2); lo,hi=np.percentile(l,[1,97]); a=np.clip((a-lo)/(hi-lo+1e-6),0,1)**0.6; c=Image.fromarray((a*255).astype('uint8'))
    if grid:
        d=ImageDraw.Draw(c,'RGBA'); st=step or max(10,int(round((x1-x0)/15/10))*10)
        for x in range(int(np.ceil(x0/st))*st,int(x1)+1,st):
            X=(x-x0)*z; d.line([(X,0),(X,c.height)],fill=(255,255,0,70)); d.text((X+2,1),str(x),fill=(255,60,60,255))
        for y in range(int(np.ceil(y0/st))*st,int(y1)+1,st):
            Y=(y-y0)*z; d.line([(0,Y),(c.width,Y)],fill=(255,255,0,70)); d.text((1,Y+1),str(y),fill=(80,255,255,255))
    c.save(out,quality=90)
if __name__=='__main__':
    k=sys.argv[1]; b=[float(v) for v in sys.argv[2:6]]; o=sys.argv[6]; crop(k,*b,f'{R}g/{o}.jpg')
