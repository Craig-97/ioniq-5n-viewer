import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *; import cv2
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/702872811153/scratchpad/w_kh/'; D=np.load(KH+'track.npz'); O=np.load(S+'old/track_b4line.npz'); v=D['v']; o=D['rl']; old=O['rl']; vo=O['v']
import glob; F=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Bold' in f and 'Sans' in f and 'Mono' not in f and 'Oblique' not in f and 'Italic' not in f]; font=lambda z:ImageFont.truetype(F[0],z)
def plan(a,b,W,H,labels):
    s=np.arange(a,b,.5); p=at(s,0*s); lo=p.min(0); hi=p.max(0); k=min((W-90)/(hi-lo)[0],(H-90)/(hi-lo)[1]); off=np.array([W,H])/2-(lo+hi)/2*k; J=np.full((H,W,3),(74,118,84),np.uint8); q=lambda p:np.round((p*k+off)*16).astype(np.int32).reshape(-1,1,2)
    r=np.arange(a-60,b+60,.5); band=lambda l0,l1,c:cv2.fillPoly(J,[np.r_[q(at(r,l0(r))),q(at(r,l1(r)))[::-1]]],c,cv2.LINE_AA,4)
    for sd in(1,-1): band(lambda x:col(hw,x)*sd,lambda x:(col(hw,x)+col(ED[sd][0],x)+col(ED[sd][1],x))*sd,(100,100,205)); band(lambda x:col(hw,x)*sd,lambda x:(col(hw,x)+col(ED[sd][0],x))*sd,(205,180,70))
    band(lambda x:col(hw,x),lambda x:-col(hw,x),(84,80,78))
    for sd in(1,-1): cv2.polylines(J,[q(at(r,(col(hw,r)-.16)*sd))],False,(245,245,245),2,cv2.LINE_AA,4)
    band(lambda x:col(o,x)+.95,lambda x:col(o,x)-.95,(255,255,255))
    cv2.polylines(J,[q(at(r,col(old,r)))],False,(190,190,190),2,cv2.LINE_AA,4)
    im=Image.fromarray(J[...,::-1]); d=ImageDraw.Draw(im)
    for x,dx,dy in labels:
        P=q(at(np.array([float(x)]),col(o,np.array([float(x)]))))[0,0]/16; t=f'{col(v,x)*2.237:.0f} mph'; u=f'was {col(vo,x)*2.237:.0f}'; w=max(d.textlength(t,font(27)),d.textlength(u,font(20))); X,Y=P[0]+dx,P[1]+dy; d.line([tuple(P),(X+w/2,Y+30)],fill=(255,255,255),width=2); d.rounded_rectangle([X-10,Y-6,X+w+10,Y+58],9,fill=(14,22,32)); d.text((X,Y-2),t,font=font(27),fill=(255,255,255)); d.text((X,Y+29),u,font=font(20),fill=(175,190,205)); d.ellipse([P[0]-6,P[1]-6,P[0]+6,P[1]+6],fill=(230,0,45))
    return im
W,H=960,600; out=Image.new('RGB',(W*2+20,110+H+20+540*2+20),(244,246,249)); d=ImageDraw.Draw(out); d.text((28,18),'New racing line: over the kerbs',font=font(40),fill=(16,26,38)); d.text((28,70),'White: the new line, as wide as the car. Grey: the middle of the old line.',font=font(24),fill=(70,85,100))
for i,(a,b,t,l) in enumerate(((225,425,'Turn 1, Duffus Dip',((240,-60,70),(293,-190,40),(340,60,-110),(394,-60,-130))),(690,850,'The chicane',((705,-190,-90),(728,60,30),(760,70,20),(810,-90,-140))))):
    im=plan(a,b,W,H,l); e=ImageDraw.Draw(im); e.rounded_rectangle([18,H-64,42+e.textlength(t,font(28)),H-16],9,fill=(14,22,32)); e.text((30,H-58),t,font=font(28),fill=(255,255,255)); out.paste(im,(i*(W+20),110))
for i,f in enumerate(('a_0','b_0','a_1','b_1')): out.paste(Image.open(S+'f/'+f+'.png').convert('RGB').resize((W,540),Image.LANCZOS),((i%2)*(W+20),110+H+20+(i//2)*560))
out.save('/home/user/ioniq5n-seat/reports/knockhill_racing_line.jpg',quality=90)
