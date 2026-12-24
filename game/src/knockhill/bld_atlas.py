"""Third page of the atlas: what the buildings of the paddock are clad with, and their signs.  All drawn here after looking at photographs, nothing is cut from one.  page() -> colour, normal (x, y, gloss), cells; rows from y = 2048 units down."""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import pit_atlas as pa
from pit_atlas import txt,relief,cub
S=2; W=1024*S; HU=704; H=HU*S; Y0=2048
CELL={'gclad':(0,0,256,128),'gsheet':(256,0,256,128),'brick':(512,0,256,128),'harl':(768,0,256,128),
 'roofg':(0,128,256,128),'roofl':(256,128,256,128),'gryclad':(512,128,256,128),'breeze':(768,128,128,128),'fasg':(896,128,128,64),'slate':(896,192,128,64),
 'racectl':(0,256,1024,72),
 's_paddock':(0,328,320,64),'s_cafebar':(320,328,192,56),'s_kinn':(512,328,256,72),'s_garry':(768,328,256,80),
 's_kart':(0,400,256,88),'s_kartred':(256,400,256,64),'s_checker':(512,408,256,96),'s_social':(768,408,256,48),'s_merch':(768,456,160,64),'s_scrut':(928,456,96,48),
 's_office':(0,488,192,40),'s_media':(192,488,192,32),'s_toilets':(384,504,128,32),'s_ladies':(512,504,96,32),'s_gents':(608,504,96,32),'s_time':(704,504,64,32),
 's_break':(0,528,192,64),'s_hot':(192,536,192,64),'s_lic':(384,536,192,64),'s_medic':(576,536,160,32),'s_recep':(576,568,96,24),'s_noentry':(736,536,64,80),'s_helmet':(672,568,64,24),
 's_gsg':(0,600,512,56),'s_wheels':(512,600,192,56),'oldwood':(800,520,224,64),'s_way':(704,616,96,88),'s_asm':(800,584,160,32),'greenchk':(800,616,128,64),'teal':(960,584,64,32),'s_wc':(928,616,96,32),'s_k':(928,648,48,48),'olive2':(976,648,48,48),'s_pad1':(0,656,48,48)}
def page():
    A=np.full((H,W,3),.5,'f4'); N=np.zeros((H,W,3),'f4'); N[...,2]=.3
    def put(n,a,hh=None,k=.2,gl=.3):
        x,y,w,h=[v*S for v in CELL[n]]; a=np.asarray(a,'f4'); a=a/255. if a.max()>1.5 else a
        if a.shape[:2]!=(h,w): a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
        A[y:y+h,x:x+w]=np.clip(a,0,1); N[y:y+h,x:x+w,:2]=0 if hh is None else relief(hh,k); N[y:y+h,x:x+w,2]=gl
    size=lambda n:(CELL[n][3]*S,CELL[n][2]*S)
    def worn(a,streak=.10,foot=.0):
        h,w=a.shape[:2]; y=((np.arange(h)+.5)/h)[:,None]; f=1-streak*np.clip(.4+.4*cub(h,w,5,9,3),0,1)-streak*.6*np.clip(cub(h,w,2,w//10),0,2)*(1-.4*y); m=np.clip((y-.86+.03*cub(h,w,3,20))*7,0,1)*foot; return a*f[...,None]*(1-m[...,None])+np.array([.33,.33,.27])*m[...,None]
    def ribs(n,col,period,face,depth,vert=True,streak=.10,gl=.42,foot=0.):
        """profiled steel sheet: flat pans and raised ribs, dark in the corner of each"""
        h,w=size(n); t=(np.arange(w if vert else h)+.5)/period%1; up=np.clip((.5-np.abs(t-.5)-(.5-face/2))*period/3.+.5,0,1); ed=np.exp(-((np.abs(t-.5)-face/2)*period/2.2)**2); sh=(.90+.10*up)*(1-.30*ed*(t>.5))*(1+.06*ed*(t<.5))
        sh=np.tile(sh[None],(h,1)) if vert else np.tile(sh[:,None],(1,w)); hh=np.tile(up[None],(h,1)) if vert else np.tile(up[:,None],(1,w)); a=np.array(col,'f4')*sh[...,None]; put(n,worn(a.astype('f4'),streak,foot),hh*depth+cub(h,w,3,8)*.5,.5,gl)
    # vertical green cladding 4 x 2 m, five ribs to the metre; horizontal sheets of the scrutineering bay; roofs with ribs running up the slope
    ribs('gclad',(.425,.515,.435),25.6,.42,5,True,.10,.42,.25); ribs('gsheet',(.415,.525,.435),32,.55,5,False,.12,.42); ribs('gryclad',(.60,.615,.62),25.6,.42,5,True,.12,.42,.3)
    ribs('roofg',(.300,.345,.305),25.6,.35,5,True,.16,.25); ribs('roofl',(.44,.54,.475),25.6,.35,5,True,.18,.32)
    h,w=size('fasg'); a=np.full((h,w,3),(.235,.295,.262),'f4'); put('fasg',worn(a,.16),cub(h,w,2,8)*.6,.4,.45)
    h,w=size('slate'); a=np.full((h,w,3),(.300,.315,.340),'f4'); put('slate',worn(a,.10),cub(h,w,2,8)*.6,.4,.5); h,w=size('teal'); put('teal',np.full((h,w,3),(.06,.46,.46),'f4'),None,0,.5); h,w=size('olive2'); put('olive2',np.full((h,w,3),(.36,.37,.29),'f4')*(1+.05*cub(h,w,4,6))[...,None],None,0,.3)
    # buff brick, 2.7 x 1.35 m: courses of 75 mm
    h,w=size('brick'); r=np.random.default_rng(5); a=np.full((h,w,3),(.60,.58,.53),'f4'); hh=np.zeros((h,w),'f4'); ch=h/18; cw=w/12
    for j in range(18):
        for i in range(-1,13):
            x0=int((i+.5*(j%2))*cw+2); x1=int((i+1+.5*(j%2))*cw-2); y0,y1=int(j*ch+2),int((j+1)*ch-1); q=np.random.default_rng(j*31+(i%12)); c=np.array([.66,.545,.40])*(1+q.normal(0,.08))+q.normal(0,.012,3)
            if x1>0 and x0<w: a[y0:y1,max(x0,0):x1]=c; hh[y0:y1,max(x0,0):x1]=3.
    put('brick',worn(a*(1+.05*cub(h,w,60,100))[...,None],.10),cv2.GaussianBlur(hh,(0,0),.9)+cub(h,w,60,120)*.35,.6,.12)
    h,w=size('harl'); g=cv2.GaussianBlur(r.standard_normal((h,w)).astype('f4'),(0,0),1.5); g/=g.std(); a=np.full((h,w,3),(.82,.79,.71),'f4')*(1+.045*g)[...,None]; put('harl',worn(a,.14,.35),g*1.3,.8,.08)
    # pierced screen blocks 290 mm square, four petals round a ring: the holes are painted dark
    h,w=size('breeze'); y,x=np.mgrid[0:h,0:w].astype('f4'); p=w/4; u,v=(x%p)/p*2-1,(y%p)/p*2-1; c=[np.hypot(u-a_,v-b_) for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1))]; band=lambda d,r0,t:np.clip((t-np.abs(d-r0))*p/3,0,1); solid=np.maximum.reduce([band(d,1.,.21) for d in c]+[np.clip((np.maximum(np.abs(u),np.abs(v))-.90)*p/3,0,1)]); sh=1-.25*np.clip(np.roll(1-solid,4,0),0,1)
    a=np.where(solid[...,None]>.5,np.array([.66,.61,.52])*sh[...,None]*(1+.05*cub(h,w,40,40))[...,None],np.array([.055,.06,.055])*(1+1.2*v[...,None])); put('breeze',worn(a.astype('f4'),.10),cv2.GaussianBlur(solid.astype('f4'),(0,0),1.2)*7,.6,.1)
    h,w=size('oldwood'); r=np.random.default_rng(21); g=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f4'),(0,0),sigmaX=34,sigmaY=.9); g/=g.std(); g2=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f4'),(0,0),sigmaX=60,sigmaY=6); g2/=g2.std(); a=np.array([.43,.40,.35],'f4')*(1+.13*g[...,None]+.10*g2[...,None]); a=np.where((g<-1.7)[...,None],a*.55,a); put('oldwood',np.clip(a,0,1),g*1.2,.3,.3)          # plank left out in the weather, grain along it
    h,w=size('greenchk'); a=np.zeros((h,w,3),'f4'); y,x=np.mgrid[0:h,0:w]; m=((x//(w//4)+y//(h//2))%2)==0; a[:]=np.where(m[...,None],(.10,.105,.11),(.40,.46,.33)); put('greenchk',worn(a,.1),((x%16)<3)*3.,.4,.35)
    # ---- signs
    WH=(244,245,244); DK=(34,37,41); SL=(66,71,80); GOLD=(250,190,20); RED=(196,26,32)
    def sign(n,bg,f,gl=.5,q=2,ribbed=False):
        h,w=size(n); im=Image.new('RGB',(w*q,h*q),bg); f(im,ImageDraw.Draw(im),w*q,h*q); a=np.asarray(im.resize((w,h),Image.LANCZOS),'f4')/255; put(n,worn(a,.05),None,0,gl)
    T=lambda t,f,s,c=WH,x=.5,y=.5,an='mm',sh=0:(lambda im,d,w,h:txt(im,(w*x,h*y),t,f,h*s,c,an,sh)); many=lambda *k:(lambda im,d,w,h:[z(im,d,w,h) for z in k]); box=lambda x0,y0,x1,y1,c,**k:(lambda im,d,w,h:d.rectangle((x0*w,y0*h,x1*w,y1*h),fill=c,**k)); badge=lambda x,y,s:(lambda im,d,w,h:mark(im,(x*w,y*h),h*s))
    def mark(im,c,h):
        w=h*2.35; x,y=c; d=ImageDraw.Draw(im)
        for i in range(12):
            for j in range(2):
                if (i+j)%2==0: q=x-w*.30+i*w*.05; d.polygon([(q+h*.04,y-h*.42+j*h*.09),(q+w*.05+h*.04,y-h*.42+j*h*.09),(q+w*.05,y-h*.33+j*h*.09),(q,y-h*.33+j*h*.09)],fill=WH)
        d.rounded_rectangle((x-w*.48,y-h*.21,x+w*.48,y+h*.21),radius=h*.09,fill=(250,205,20)); txt(im,(x,y),'KNOCKHILL','xi',h*.33,(200,20,28),'mm',0,int(h*.02),(20,20,20)); txt(im,(x,y+h*.36),'Racing Circuit','ser',h*.20,WH,'mm')
    # the long board over race control: black, dealer group on the left, the makes on the right as plain words
    def rc(im,d,w,h):
        d.rounded_rectangle((w*.030,h*.26,w*.066,h*.74),h*.12,outline=WH,width=int(h*.07)); txt(im,(w*.075,h*.50),'John Clark Motor Group','sb',h*.33,WH); txt(im,(w*.455,h*.33),'RACE','round',h*.40,WH,'mm'); txt(im,(w*.455,h*.68),'CONTROL','round',h*.40,WH,'mm')
        for i,t in enumerate(('ALPINE','AUDI','BMW','CUPRA','DACIA')): txt(im,(w*(.64+i*.083),h*.33),t,'sb',h*.17,WH,'mm')
        for i,t in enumerate(('MINI','NISSAN','RENAULT','SEAT','ŠKODA','VW')): txt(im,(w*(.625+i*.068),h*.68),t,'sb',h*.17,WH,'mm')
    sign('racectl',(27,29,32),rc); sign('s_paddock',SL,T('PADDOCK','sb',.78)); sign('s_cafebar',SL,many(box(.03,.14,.97,.86,WH),T('CAFE & BAR','sb',.50,SL)))
    ser=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',100)
    def kin(im,d,w,h):
        f=ser.font_variant(size=int(h*.40)); d.text((w/2,h*.34),'KINNAIRDS',font=f,fill=WH,anchor='mm'); txt(im,(w/2,h*.76),'B I S T R O','m',h*.18,WH,'mm'); d.line((w*.05,h*.76,w*.32,h*.76),fill=WH,width=int(h*.02)); d.line((w*.68,h*.76,w*.95,h*.76),fill=WH,width=int(h*.02))
    sign('s_kinn',(58,64,74),kin); sign('s_k',SL,lambda im,d,w,h:(d.rectangle((w*.2,h*.2,w*.8,h*.8),outline=WH,width=int(w*.05)),d.text((w/2,h/2),'K',font=ser.font_variant(size=int(h*.42)),fill=WH,anchor='mm')))
    def ga(im,d,w,h):
        for y0,y1,c in((.12,.20,DK),(.24,.42,RED),(.46,.56,WH),(.60,.70,DK),(.76,.88,DK)): d.rectangle((0,y0*h,w,y1*h),fill=c)
        d.rectangle((w*.15,0,w*.85,h),fill=(246,246,244)); txt(im,(w/2,h*.34),'GARRY STAGG','bi',h*.24,RED,'mm'); txt(im,(w/2,h*.74),'COMMENTARY TOWER','bi',h*.15,(40,52,78),'mm')
    sign('s_garry',(246,246,244),ga)
    def kr(im,d,w,h): d.polygon([(w*.60,h*.98),(w*.74,h*.98),(w*.97,h*.42),(w*.90,h*.28),(w*.62,h*.10),(w*.86,h*.34),(w*.86,h*.46)],fill=RED); txt(im,(w*.40,h*.20),'KNOCKHILL','xi',h*.20,DK,'mm'); txt(im,(w*.41,h*.55),'KARTING','xi',h*.50,RED,'mm',.12)
    sign('s_kart',(246,246,246),kr); sign('s_kartred',(38,46,42),many(T('KNOCKHILL KARTING','b',.32,(206,40,38),y=.36),T('On a gas','ser',.36,(206,40,38),y=.76)))
    def ck(im,d,w,h):
        for i in range(8):
            for j in range(3): c=WH if (i+j)%2 else (20,20,22); sk=h*.18; x0,x1=i*w/8,(i+1)*w/8; y0,y1=j*h/3,(j+1)*h/3; o=lambda y:(1-y/h)*sk*2-sk; d.polygon([(x0+o(y0),y0),(x1+o(y0),y0),(x1+o(y1),y1),(x0+o(y1),y1)],fill=c)
        d.rectangle((0,0,w*.05,h),fill=RED); d.rectangle((w*.95,0,w,h),fill=RED); d.rectangle((w*.36,h*.18,w*.64,h*.76),fill=(20,20,22)),mark(im,(w/2,h*.45),h*.5)
    sign('s_checker',(20,20,22),ck); sign('s_social',(28,30,33),many(badge(.42,.5,.95),lambda im,d,w,h:[(d.rounded_rectangle((x*w-h*.27,h*.23,x*w+h*.27,h*.77),h*.1,fill=c),txt(im,(x*w,h*.5),t,'b',h*.4,WH,'mm')) for x,c,t in((.07,(200,30,60),'▶'),(.17,(190,60,140),'O'),(.86,(50,90,170),'f'),(.95,(40,150,220),'t'))]))
    sign('s_merch',DK,many(T('OFFICIAL','x',.30,y=.32),T('MERCHANDISE','x',.27,y=.70))); sign('s_scrut',(24,25,27),many(T('SCRUTINEERING','b',.20,y=.36),T('BAY','b',.24,y=.68))); sign('s_office',DK,T('CIRCUIT OFFICE','x',.50)); sign('s_media',(120,126,128),T('MEDIA CENTRE','x',.72))
    for n,t in(('s_toilets','TOILETS'),('s_ladies','LADIES'),('s_gents','GENTS'),('s_medic','MEDICAL CENTRE'),('s_recep','RECEPTION'),('s_helmet','HELMET STORE')): sign(n,(26,30,29),T(t,'x',.50 if n!='s_helmet' else .3))
    sign('s_time',(24,25,27),T('TIMEKEEPERS','b',.28)); sign('s_break',SL,many(T('BREAKFAST','sb',.32,y=.32),T('& LUNCH','sb',.32,y=.68))); sign('s_hot',SL,many(T('HOT & COLD FOOD','sb',.27,y=.32),T('SIT IN & TAKEAWAY','sb',.27,y=.68))); sign('s_lic',SL,many(T('LICENCED','sb',.32,y=.32),T('BAR','sb',.32,y=.68)))
    sign('s_noentry',(246,246,244),many(box(0,0,1,.05,RED),box(0,.95,1,1,RED),box(0,0,.05,1,RED),box(.95,0,1,1,RED),T('STRICTLY','x',.13,RED,y=.18),T('NO','x',.17,RED,y=.36),T('ENTRY','x',.17,RED,y=.54),T('AUTHORISED','b',.075,DK,y=.74),T('PERSONS ONLY','b',.075,DK,y=.84)))
    def gsg(im,d,w,h): [d.rectangle((x+i*h/4,j*h/4,x+(i+1)*h/4,(j+1)*h/4),fill=WH if (i+j)%2 else DK) for x in(0,w-h*1.5) for i in range(6) for j in range(4)]; txt(im,(w*.27,h*.5),'GSG','xi',h*.86,(240,130,20),'mm'); txt(im,(w*.37,h*.33),'MOTORCYCLE','x',h*.33,WH); txt(im,(w*.37,h*.70),'PERFORMANCE','x',h*.33,WH)
    sign('s_gsg',DK,gsg); sign('s_wheels',(244,244,244),many(T('wheels','xi',.42,RED,y=.30,x=.45),T('around','xi',.42,DK,y=.68,x=.52)));
    sign('s_way',(24,25,27),many(badge(.5,.20,.34),T('RACE CONTROL','b',.10,y=.50),T('PITLANE','b',.10,y=.68),T('CIRCUIT OFFICE','b',.10,y=.86))); sign('s_asm',(246,246,244),T('ASSEMBLY AREA','x',.52,RED))
    def wc(im,d,w,h):
        for x,s in((.2,0),(.5,1),(.8,2)): d.ellipse((x*w-h*.09,h*.10,x*w+h*.09,h*.28),fill=WH); d.polygon([(x*w-h*(.06 if s!=2 else .10),h*.32),(x*w+h*(.06 if s!=2 else .10),h*.32),(x*w+h*(.12 if s!=2 else .22),h*.66),(x*w-h*(.12 if s!=2 else .22),h*.66)],fill=WH); d.rectangle((x*w-h*.08,h*.64,x*w+h*.08,h*.90),fill=WH)
    sign('s_wc',(84,88,92),wc); sign('s_pad1',(248,248,246),many(T('Paddock','b',.20,DK,y=.16),T('1','x',.72,RED,y=.60)))
    N[...,:2]=N[...,:2]*.5+.5; return np.clip(A,0,1),np.clip(N,0,1),{k:[x,y+Y0,x+w,y+h+Y0] for k,(x,y,w,h) in CELL.items()}
if __name__=='__main__':
    import sys; A,N,_=page(); cv2.imwrite(sys.argv[1],(A[...,::-1]*255).astype('u1'))
