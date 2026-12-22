import sys,glob,os
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
Image.MAX_IMAGE_PIXELS=None
d0,out=sys.argv[1:3]; W=240;H=160;C=10
def th(f):
    try:
        im=Image.open(f); im.draft('RGB',(W*2,H*2)); im.thumbnail((W-4,H)); return f,im.convert('RGB')
    except Exception as e: return f,None
if __name__=='__main__':
    fs=sorted(glob.glob(d0+'/*.*'))
    with ProcessPoolExecutor(4) as ex: r=list(ex.map(th,fs))
    n=0
    for s in range(0,len(r),80):
        ch=r[s:s+80]; R=(len(ch)+C-1)//C; sh=Image.new('RGB',(W*C,(H+12)*R),'white');d=ImageDraw.Draw(sh)
        for i,(f,im) in enumerate(ch):
            if im: sh.paste(im,((i%C)*W,(i//C)*(H+12)+11)); d.text(((i%C)*W,(i//C)*(H+12)),os.path.basename(f).replace('hyundai-ioniq-5-n-','')[-38:],fill='black')
        sh.save(f'{out}{n}.jpg',quality=85); n+=1
    print(n,len(fs))
