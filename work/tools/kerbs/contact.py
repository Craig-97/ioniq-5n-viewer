import cv2,glob,sys,os,numpy as np
d,out=sys.argv[1:3]; ids=sorted({os.path.basename(f).split('@')[0] for f in glob.glob(d+'/*@*.jpg')}); ids=[i for i in ids if len(sys.argv)<4 or i in sys.argv[3:]]; R=[]
for v in ids:
    fs=[]
    for k in('maxresdefault','1','2','3'):
        c=[f'{d}/{v}@{p}{k}.jpg' for p in(('maxres','hq') if k in '123' else ('',))]; c=[f for f in c if os.path.exists(f)]
        im=cv2.imread(c[0]) if c else None
        if im is None: im=np.zeros((270,480,3),np.uint8)
        if im.shape[0]*4==im.shape[1]*3: h=im.shape[0]; im=im[h//8:h-h//8]
        fs.append(cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA))
    r=np.hstack(fs); cv2.putText(r,v,(6,20),0,.6,(0,0,0),3); cv2.putText(r,v,(6,20),0,.6,(0,255,255),1); R.append(r)
cv2.imwrite(out,np.vstack(R)); print(ids)
