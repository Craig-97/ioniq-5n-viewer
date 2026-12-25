"""The pictures of the people: body, head and hair of all 16 on one sheet, and how their clothes fold. ROCKET=... python -I people.py <folder of people.mjs> <assets>
On the body alpha says where the clothes are that may take another colour; on the hair it is the cut-out."""
import sys,os,json,struct,glob
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
src,out=sys.argv[1:3]; R=os.environ['ROCKET']+'/Assets/Avatars/'
raw=open(src+'/people.bin','rb').read(); n=struct.unpack('<I',raw[:4])[0]; H=json.loads(raw[4:4+n]); body=raw[4+n:]
CW,CH=1024,512; col=Image.new('RGBA',(CW*4,CH*4),(128,128,128,255)); nor=Image.new('RGB',(CW*2,CH*2),(128,128,255))
def tga(who,mat,what,mode):
    f=glob.glob(f'{R}*/{who}/Textures/{mat}_{what}.tga'); return Image.open(f[0]).convert(mode) if f else None
for i,p in enumerate(H['people']):
    x,y=(i%4)*CW,(i//4)*CH; m={k.split('_')[1]:k for k in p['mats']}
    b=tga(p['who'],m['body'],'color','RGB').resize((512,512),Image.LANCZOS); h0=tga(p['who'],m['head'],'color','RGB'); a=np.asarray(b,'f4')
    hd=np.asarray(h0.resize((256,256)),'f4'); s=np.median(hd[96:200,96:160].reshape(-1,3),0); cr=lambda q:np.stack([q[...,0],q[...,1]],-1)/(q.sum(-1,keepdims=True)+1)
    skin=(np.abs(cr(a)-cr(s[None,None])).max(-1)<.032)&(a.sum(-1)>s.sum()*.45)&(a[...,0]>a[...,2]*1.12)
    M=Image.new('L',(1024,1024),0); d=ImageDraw.Draw(M); suit='Construction_Male' in p['who']
    C=json.load(open(f'{src}/cloth_{i}.json')); up={}      # pieces of the cut: a piece belongs to the jacket when most of it does
    def root(k):
        while up.setdefault(k,k)!=k: up[k]=up[up[k]]; k=up[k]
        return k
    key=lambda t,k:(round(t[1+k*2]*2048),round(t[2+k*2]*2048))
    for t in C:
        j=root(key(t,0)); up[root(key(t,1))]=j; up[root(key(t,2))]=root(j)
    votes={}; ar=lambda t:abs((t[3]-t[1])*(t[6]-t[2])-(t[5]-t[1])*(t[4]-t[2]))
    for t in C: votes.setdefault(root(key(t,0)),[0]*5)[t[0]]+=ar(t)
    top={k:v[0]>max(v[1:]) for k,v in votes.items()}; full=Image.new('L',(512,512),0); fd=ImageDraw.Draw(full)
    for t in C:
        fd.polygon([(t[1+k*2]*512,t[2+k*2]*512) for k in range(3)],255,255); mine=top[root(key(t,0))] and t[0]<2
        if mine or suit and t[0]<2: q=[(t[1+k*2]*1024,t[2+k*2]*1024) for k in range(3)]; d.polygon(q,255,255)
    mk=np.asarray(M.filter(ImageFilter.MaxFilter(5)).resize((512,512),Image.LANCZOS),'f4')/255
    if not suit: sk=Image.fromarray((skin*255).astype('u1')).filter(ImageFilter.MedianFilter(5)); mk=mk*(1-np.asarray(sk.filter(ImageFilter.GaussianBlur(1)),'f4')/255)
    lum=(a/255)**2@np.array([.3,.6,.1]); p['lum']=round(float((lum*mk).sum()/max(mk.sum(),1)),4); p['cover']=round(float(mk.mean()),3)
    f_=np.asarray(full,'f4')/255; bl=lambda x,r:np.asarray(Image.fromarray(np.uint8(np.clip(x,0,255))).filter(ImageFilter.GaussianBlur(r)),'f4')      # no black gaps between the pieces
    for r_ in(3,12): w=bl(f_*255,r_)/255; g=np.stack([bl(a[...,c]*f_,r_) for c in range(3)],-1)/np.maximum(w,.02)[...,None]; a=np.where((f_<.5)&(w>.02),1,0)[...,None]*g+np.where((f_<.5)&(w>.02),0,1)[...,None]*a; f_=np.maximum(f_,(w>.02)*1.)
    b=Image.fromarray(np.uint8(np.clip(a,0,255))).convert('RGBA'); b.putalpha(Image.fromarray((mk*255).astype('u1'))); col.paste(b,(x,y)); col.paste(h0.resize((512,320),Image.LANCZOS).convert('RGBA'),(x+512,y))
    if 'opacity' in m:
        o=tga(p['who'],m['opacity'],'color','RGBA'); q=np.asarray(o,'f4').copy(); al=q[...,3:]/255; w=np.asarray(Image.fromarray(np.uint8(al[...,0]*255)).filter(ImageFilter.GaussianBlur(12)),'f4')/255+1e-3
        blur=np.stack([np.asarray(Image.fromarray(np.uint8(q[...,c]*al[...,0])).filter(ImageFilter.GaussianBlur(12)),'f4')/w for c in range(3)],-1); q[...,:3]=q[...,:3]*al+np.clip(blur,0,255)*(1-al); col.paste(Image.fromarray(np.uint8(q)).resize((512,192),Image.LANCZOS),(x+512,y+320))
    elif 'helmet' in m: col.paste(tga(p['who'],m['helmet'],'color','RGBA').convert('RGB').resize((512,192),Image.LANCZOS).convert('RGBA'),(x+512,y+320))
    for k,box in(('body',(0,0,256,256)),('head',(256,0,256,160))):
        t=tga(p['who'],m[k],'normal','RGB')
        if t: nor.paste(t.resize(box[2:],Image.LANCZOS),(x//2+box[0],y//2+box[1]))
    print(p['who'],p['lum'],p['cover'],m)
col.save(out+'/people.webp',quality=82,alpha_quality=80,method=5,exact=True); nor.save(out+'/people_n.jpg',quality=86)
h=json.dumps(H,separators=(',',':')); h+=' '*(-(len(h)+4)%4); open(out+'/people.bin','wb').write(struct.pack('<I',len(h))+h.encode()+body)
v=col.copy(); v.putalpha(255); v.convert('RGB').resize((2048,1024)).save(src+'/atlas.jpg'); col.getchannel('A').resize((1024,512)).save(src+'/mask.jpg')
