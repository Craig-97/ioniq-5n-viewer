# photograph | before | now, one row per corner
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/702872811153/scratchpad/'; W,H=800,450; T=46; F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
Q=[('Chicane exit, left: green strip added, gravel up to the line','AAFIEYGcjSM@maxres2','chX2'),('Chicane, right: raised red kerb and green strip added','kRQZdHNVU6U@maxres2','chR5'),('Chicane, left: twice as wide, green and red behind','bVp4aoyGpk0@maxres3','chL'),
   ('Hairpin: red strip in the right place, yellow humps, orange post','aFvAt6XnTn4@maxres3','hpI'),('Scotsman: red strip inside, green outside','eDUI7E8oW98@maxres3','sc'),('Duffus Dip: red strip inside, green outside','vr4pBUqmW18@maxres2','t1')]
im=Image.new('RGB',(3*W,60+len(Q)*(H+T)),(18,20,24)); d=ImageDraw.Draw(im)
for i,t in enumerate(('Video still, 2025 or 2026','Model before','Model now')): d.text((i*W+14,14),t,font=F(26),fill=(235,235,235))
for r,(t,f,k) in enumerate(Q):
    y=60+r*(H+T); d.text((14,y+9),t,font=F(22),fill=(200,210,220))
    for i,p in enumerate((S+'yt_2026/'+f+'.jpg',S+f'w_kh/a/B_{k}.png',S+f'w_kh/a/A_{k}.png')): im.paste(Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS),(i*W,y+T))
im.save('/home/user/ioniq5n-seat/reports/knockhill_kerbs_2026.jpg',quality=88)
