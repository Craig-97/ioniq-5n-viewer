from bar import *
im=r('xbBPRNTsHUA_maxres1'); f=lambda x0,x1,y0,y1:im[y0:y1,x0:x1].reshape(-1,3).mean(0)[::-1].round().astype(int).tolist()
print('R wall',f(950,1050,393,402),f(1150,1250,400,410),'grass shade',f(1050,1150,420,430),'asphalt',f(700,800,470,520),'timber',f(130,190,345,360),'green building',f(208,250,338,341),f(320,330,335,345),'roof',f(180,270,322,328),'pit wall',f(200,260,375,390),'fence post',f(200,203,325,340))
for la in(14,19,22): print('timber top at lat',la,[(x,wall('dash1',x,(343,),la,2045,2160)) for x in(125,180,240,300,400,440)])
print('mast', [ (la,wall('dash1',212,(208,),la,2045,2140)) for la in(6.6,8,12,19)],'arm',[(x,wall('dash1',x,(210,),6.6,2045,2140)) for x in(196,232)])
im=r('xbBPRNTsHUA_maxres3'); print('dash3 R wall',f(900,1000,385,392),f(1100,1250,395,405),'bank',f(1000,1100,350,365),'L fence',f(100,200,372,380)); 
a=cv2.resize(im[320:430,0:640],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); b=cv2.resize(im[300:430,640:1280],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
n2=r('nhdEPkt4FVU_maxres2'); c=cv2.resize(n2[330:460,340:1240],None,fx=2.13,fy=2.13,interpolation=cv2.INTER_CUBIC); cv2.imwrite(SC+'w_gfx/r5.jpg',np.concatenate([v[:,:1917] if v.shape[1]>=1917 else np.pad(v,((0,0),(0,1917-v.shape[1]),(0,0))) for v in(a,b,c)]))
print('nhd2 wood etc',[(x,bar('nhd2',x,(400,),('R4',))) for x in(400,500,600,700,800,900,1000,1100,1200)])
