"""photos of the outside, short names, at any width; never mirrored"""
import cv2,json,os,numpy as np
R='/home/user/ioniq5n-seat/refs/'; W0=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
def nm(k):
    a,b=k[0],k[1:]
    if a=='G': return f'press/hyundai-ioniq-5-n-debut-goodwood-2023-studio-exterior-{b.zfill(2)}.jpg'
    if a=='D': return f'press/hyundai-ioniq-5-n-debut-goodwood-2023-studio-detail-{b.zfill(2)}.jpg'
    if a=='S': return f'press/hyundai-ioniq-5-n-studio-0623-{b.zfill(2)}.jpg' if b[-1]!='b' else f'press/hyundai-ioniq-5-n-studio-0623-{b}.jpg'
    if a=='T': return f'press_uk/hyundai-ioniq-5-n-uk-pricing-specs-technical-{b.zfill(2)}.jpg'
    if a=='K': return f'press/hyundai-ioniq-5-n-korean-plates-{b.zfill(2)}.jpg'
    if a=='U': return f'press_uk/hyundai-uk-ioniq-5-n-performance-blue-{b.zfill(2)}.jpg'
    if a=='O': return f'press_uk/hyundai-uk-ioniq-5-n-soultronic-orange-{b.zfill(2)}.jpg'
    if a=='B': return f'press2/hyundai-ioniq-5-n-barcelona-0324-{b}.jpg'
    if a=='R': return f'press2/hyundai-ioniq-5-n-racetrack-0324-{b}.jpg'
    if a=='F': return f'press2/hyundai-ioniq-5-n-debut-gfos-recap-{b.zfill(2)}.jpg'
    if a=='E': return f'press/hyundai-ioniq-5-n-debut-goodwood-2023-event-{b.zfill(2)}.jpg'
    if a=='X': return f'press2/hyundai-ioniq-5-n-debut-gfos-recap-day1-{b}.jpg'
    if a=='N': return f'press2/hyundai-ioniq-5-n-goodwood-2023-n-day-{b.zfill(2)}.jpg'
def full(k):
    c=W0+f'cache/{k}.npy'
    if os.path.exists(c): return np.load(c,mmap_mode='r')
    im=cv2.imread(R+nm(k),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION); os.makedirs(W0+'cache',exist_ok=True); np.save(c,im); return np.load(c,mmap_mode='r')
def size(k): return full(k).shape[1],full(k).shape[0]
def tone(im,t=.36): a=im/255.; m=np.clip(np.median(a),.03,.9); return (np.clip(a**(np.log(t)/np.log(m)),0,1)*255).astype('u1')
def crop(k,b,W,t=.36):
    """b in the photo's 1500 px frame"""
    im=full(k); s=im.shape[1]/1500; H=im.shape[0]/s; x0,y0,x1,y1=max(b[0],0),max(b[1],0),min(b[2],1500),min(b[3],H); a=np.asarray(im[int(y0*s):int(y1*s),int(x0*s):int(x1*s)]); z=W/(x1-x0); h=round(W*(y1-y0)/(x1-x0)); a=cv2.resize(a,(W,h),interpolation=cv2.INTER_AREA if z<s else cv2.INTER_CUBIC); return (tone(a,t) if t else a),z,(x0,y0,x1,y1)
def ruled(k,b,W=1500,t=.36,step=None,al=.4):
    a,z,(x0,y0,x1,y1)=crop(k,b,W,t); st=step or next(q for q in (1,2,5,10,20,50,100) if q*z>=70); a=a.copy()
    for ax,lo,hi in ((0,x0,x1),(1,y0,y1)):
        for g in np.arange(np.ceil(lo/st)*st,hi,st):
            p=int(round((g-lo)*z)); ov=a.copy(); cv2.line(ov,(p,0) if ax==0 else (0,p),(p,a.shape[0]) if ax==0 else (a.shape[1],p),(0,220,255),1); a=cv2.addWeighted(ov,al,a,1-al,0); q=(p+3,11) if ax==0 else (2,p+12); cv2.putText(a,f'{g:g}',q,0,.4,(0,0,0),3,cv2.LINE_AA); cv2.putText(a,f'{g:g}',q,0,.4,(0,235,255),1,cv2.LINE_AA)
    return a
if __name__=='__main__':
    import sys
    o,k,*r=sys.argv[1:]; b=[float(v) for v in r[0].split(',')] if r and ',' in r[0] else [0,0,1500,9999]; r=[v for v in r if ',' not in v]; W=int(r[0]) if r else 1500; t=float(r[1]) if len(r)>1 else .36; st=float(r[2]) if len(r)>2 else None
    a=ruled(k,b,W,t,st) if st!=0 else crop(k,b,W,t)[0]; cv2.imwrite(o,a,[1,90]); print(size(k),a.shape)
