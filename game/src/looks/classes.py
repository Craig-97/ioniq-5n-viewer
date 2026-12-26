"""What every part of the atlas is made of, as a small picture with one point for 2 x 2 of the atlas's units.  classes.py ATLAS.json OUT.png
1 painted sheet metal 2 concrete 3 plaster and brick 4 wood 5 bare metal 6 rubber 7 roof sheet 8 sign or gloss paint 9 cloth 10 glass"""
import json,sys,numpy as np,cv2
U=json.load(open(sys.argv[1])); h=U.pop('_h')[3]; K={1:'green grey white dark greenwin doors whitewin glass shutter galvrib rooftin soffit ribin gclad gsheet gryclad fasg slate rust gwall fas_logo fas_bc fas_sw fas_plain cabin olive2 greenchk bluewall trailer trailerrear van vanfront vanrear',2:'concrete steps',3:'brick harl breeze epoxy',4:'wood timber osb bench oldwood wood2 ents',5:'steel c_silver c_galv alu chrome steelin c_white',6:'belt beltw tyres tyreside tread rubberb wheel mat c_black',7:'roofg roofl c_roof',9:'awning marquee tarp sheet turq blue c_canvas f_uk f_sal f_lion',10:'c_darkglass glassd'}
C={n:k for k,v in K.items() for n in v.split()}; a=np.zeros((h//2,512),np.uint8)
for n,(x0,y0,x1,y1) in U.items(): a[y0//2:(y1+1)//2,x0//2:(x1+1)//2]=C.get(n,8)
cv2.imwrite(sys.argv[2],a*16); print(a.shape,np.bincount(a.ravel()))
