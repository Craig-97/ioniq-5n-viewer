import sys,json; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
from survey import lap_points
import cv2
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/702872811153/scratchpad/'; fo=lambda z,b=0:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'%('Bold' if b else 'Regular'),z)
D=np.load(KH+'track.npz'); H=D['h']; off=262.51
a=cv2.imread(S+'w_gfx/chic2.png'); h=a.shape[0]//2; A=a[h:]; A=cv2.cvtColor(A,cv2.COLOR_BGR2RGB); W=1600; k=980/A.shape[1]; A=Image.fromarray(A).resize((980,int(A.shape[0]*k)),Image.LANCZOS)
O=Image.new('RGB',(W,A.height+20+2*300+16),'white'); O.paste(A,(0,0)); d=ImageDraw.Draw(O)
x0=1010; d.text((x0,14),'Knockhill chicane: model against the laser survey',font=fo(22,1),fill='#111')
T=['Grey picture: what the laser saw from above.','Orange: the edges of the road in the model.','Light blue: the outer edge of the kerbs in the model.','Yellow: metres along the lap.','','Direction of travel: 237° in, 193° between the bends,','258° out. So 44° to the left, then 65° to the right.','Tightest radius on the centre line: 22 m in both.']
for i,t_ in enumerate(T): d.text((x0,54+i*25),t_,font=fo(18),fill='#333')
Q=lap_points(C,L,8); Q=Q[(Q[:,0]>680)&(Q[:,0]<870)&(np.abs(Q[:,1])<1)&(Q[:,5]>0)]
bx,by,bw,bh=x0+40,330,520,250; s0,s1,y0,y1=680,870,229.5,234.7; X=lambda s:bx+(s-s0)/(s1-s0)*bw; Y=lambda y:by+bh-(y-y0)/(y1-y0)*bh
for y in range(230,235): d.line([(bx,Y(y)),(bx+bw,Y(y))],fill='#ddd'); d.text((bx-36,Y(y)-9),str(y),font=fo(15),fill='#555')
for s in range(700,871,40): d.text((X(s)-14,by+bh+4),str(s),font=fo(15),fill='#555')
for s,y in zip(Q[:,0],Q[:,2]): d.ellipse([X(s)-1.5,Y(y)-1.5,X(s)+1.5,Y(y)+1.5],fill='#9aa7b5')
d.line([(X(s),Y(float(H[int(s*n/L)])+off)) for s in range(681,870)],fill='#e8641b',width=3)
d.text((bx,by-28),'Height of the road, metres above sea level (dots: laser, orange: model)',font=fo(15),fill='#333'); d.text((bx+150,by+bh+24),'metres along the lap',font=fo(15),fill='#555'); d.text((bx,by+bh+52),'Up to 9 % uphill into the left-hand bend, over the top at 750 m,',font=fo(17),fill='#333'); d.text((bx,by+bh+75),'then slightly down into the right-hand one.',font=fo(17),fill='#333')
r=np.interp(Q[:,0]*n/L,np.arange(n),H)+off-Q[:,2]; print('height difference cm: median',round(float(np.median(r)*100),1),'95 %',round(float(np.percentile(np.abs(r),95)*100),1),len(r))
y=A.height+10; V=['c690','c715','c740','c765','c795']; w=(W-16)//3
cells=[(0,y),(w+8,y),(2*w+16,y),(0,y+306),(w+8,y+306)]
for v,(cx,cy) in zip(V,cells): p=Image.open(S+f'w_kh/ch_{v}.png').convert('RGB').resize((w,int(w*9/16)),Image.LANCZOS).crop((0,0,w,int(w*9/16))); O.paste(p,(cx,cy)); d.rectangle([cx,cy,cx+74,cy+26],fill='#111'); d.text((cx+8,cy+3),v[1:]+' m',font=fo(18,1),fill='white')
O.save('/home/user/ioniq5n-seat/reports/knockhill_chicane_check.jpg',quality=88); print(O.size)
