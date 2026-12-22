import sys; sys.path.insert(0,'/tmp/claude-0/s/702872811153/scratchpad/w_gfx/src'); from over import *
Y=SC+'yt_frames/'; r=lambda q:cv2.imread(Y+q+'.jpg'); O=[]
# window camera looks 35 deg right of the car, 3 up, rolled -4
for q,p in(('nhdEPkt4FVU_maxres3',(1600,1.5,33,2,-3,560,1.32)),('nhdEPkt4FVU_maxres1',(722,-1,33,2,-3,560,1.32)),('zpdY9j-MTD4_maxres1',(1035,2,30,-3,-4,560,1.32)),('zpdY9j-MTD4_maxres2',(1640,1.5,30,-3,-4,560,1.32)),('nhdEPkt4FVU_maxres2',(560,0,33,2,-3,560,1.32)),('xbBPRNTsHUA_maxres3',(1440,0,0,0,0,560,1.35))): O.append(draw(r(q),p))
cv2.imwrite(SC+'w_gfx/o1.jpg',np.vstack([np.hstack(O[i:i+3]) for i in(0,3)]))
