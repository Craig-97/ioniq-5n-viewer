import sys
from PIL import Image
o,n,*f=sys.argv[1:]; n=int(n); I=[Image.open(x).convert('RGB') for x in f]; h=max(i.height for i in I); w=max(i.width for i in I); r=(len(I)+n-1)//n; W=Image.new('RGB',(w*n,h*r)); [W.paste(i,(w*(k%n),h*(k//n))) for k,i in enumerate(I)]; W.save(o,quality=90)
