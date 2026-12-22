from PIL import Image
import numpy as np,sys
o=[]
for v in sys.argv[2:6]:
    im=Image.open(f'cmp_{v}.jpg'); w=im.width//3; a=np.asarray(im.crop((0,0,2*w,im.height))).astype(float)/255; a[:,:w]=np.clip(a[:,:w]/np.percentile(a[:,:w],96),0,1)**.62; a[:,w:]=np.clip(a[:,w:]*1.3,0,1)**.8; o.append(Image.fromarray((a*255).astype('uint8')))
H=max(o[0].height+o[1].height,o[2].height+o[3].height); W=Image.new('RGB',(2480,H)); W.paste(o[0],(0,0)); W.paste(o[1],(0,o[0].height)); W.paste(o[2],(1240,0)); W.paste(o[3],(1240,o[2].height)); W.save(sys.argv[1],quality=92)
