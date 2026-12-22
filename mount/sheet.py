from PIL import Image, ImageDraw; import glob
fs=sorted(glob.glob('img/*.jpg')); ok=[]
for f in fs:
    try: ok.append((f,Image.open(f).convert('RGB')))
    except Exception as e: print('bad',f)
for k in range(0,len(ok),20):
    S=Image.new('RGB',(5*400,4*420),'white'); d=ImageDraw.Draw(S)
    for j,(f,im) in enumerate(ok[k:k+20]):
        im.thumbnail((396,396)); x,y=j%5*400,j//5*420; S.paste(im,(x,y+18)); d.text((x+4,y+3),f[4:],fill='black')
    S.save(f'sheet{k//20}.jpg',quality=88)
print(len(ok))
