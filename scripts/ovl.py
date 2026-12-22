import pickle,numpy as np,sys,curves as cu,grid
from PIL import Image,ImageDraw
C,CAM,P=pickle.load(open('../refs/curves.pkl','rb'))
VW=dict(U57R=('U57',1000,60,1900,1268),U57L=('U57',0,60,1000,1000),K54L=('K54',900,60,1900,1267),B56=('B56',900,60,1900,1267))
import colorsys
def draw(name,out,sides=(1,-1)):
    v,x0,y0,x1,y1=VW[name]; grid.crop(v,x0,y0,x1,y1,'/tmp/_o.jpg',grid=False); im=Image.open('/tmp/_o.jpg'); z=im.size[0]/(x1-x0); d=ImageDraw.Draw(im)
    for i,c in enumerate(C):
        col=tuple(int(255*a) for a in colorsys.hsv_to_rgb(i/len(C),.9,1)); X=cu.basis(len(C[c]),np.linspace(0,1,200))@C[c]
        for m in sides:
            u=(cu.project(CAM[name],X*[m,1,1],cu.Hh[name])-[x0,y0])*z; d.line([tuple(a) for a in u],fill=col,width=2); d.text(tuple(u[130]),c,fill=col)
    im.save(out,quality=88)
if __name__=='__main__':
    for n in sys.argv[1:]: draw(n,f'../refs/g/o_{n}.jpg')
