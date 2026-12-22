import re
p='/home/user/ioniq5n-seat/web/src/knockhill/'; s=open(p+'tex_misc.py').read()
a=s.index("    # boards, 512 x 64: two 3 m barrier panels each"); b=s.index("    # belt-covered tyre walls 512 x 64"); s=s[:a]+s[b:]
a=s.index("    for i in range(8): d.rectangle((512+i*64,448"); b=s.index("    # claddings 256 x 128"); s=s[:a]+s[b:]
a=s.index("    # bridge banner 1024 x 64"); b=s.index("    # concrete 256x96"); s=s[:a]+s[b:]
a=s.index("    for i,(t) in enumerate(('3','2','1'))"); b=s.index("    sw={'orange'"); s=s[:a]+s[b:]
s=s.replace("(912,976)); UV['lamps']=(912,976,1024,1024)\n","(912,976)); UV['lamps']=(912,976,1024,1024)\n    import signs; UV.update(signs.draw(A))\n")
s=s.replace("(bare tyres 512 x 64, blue/white painted)","(bare tyres 512 x 64)")
open(p+'tex_misc.py','w').write(s)
s=open(p+'atlas2.py').read()
a=s.index("# --- painted blue and white faces"); b=s.index("# --- cladding: height from the drawn ribs")
s=s[:a]+'''# --- printed boards: vinyl, slightly wavy, dirt thrown up from below where they stand low, rain streaks
import signs
for name in signs.SIGN:
    r=cell(name); hh,ww=A[r].shape[:2]; low=name in('strath','john','red0','red1','ents','marker'); y=((np.arange(hh)+.5)/hh)[:,None]; wav=cub(hh,ww,3,max(6,ww//70))*(1.5 if low else .8)+cub(hh,ww,6,60)*.3; g=cub(hh,ww,6,60); fine=cub(hh,ww,30,300); a=A[r]**2.2; m=(np.clip((y-.70+.14*g+.05*fine)*2.,0,1)**1.6*.26 if low else np.clip(y-.8,0,1)*.4)+np.clip(g*.04+fine*.025,0,.16); st=np.clip(cub(hh,ww,2,150)*.07*(1-y*.5),0,.2)
    a=a*(1-m[...,None])*(1-st[...,None])+np.array([.125,.105,.075])*m[...,None]; A[r]=np.clip(a,0,1)**(1/2.2); put(name,relief(wav,.10),.55)
# --- coverings: painted wall, sheets over the tyres, wood
for name,kk in(('turq',.10),('blue',.16),('tarp',.17),('sheet',.14),('wood',.16),('timber',.20),('cream',.30)):
    a,hh,gl=signs.cover(name,2); r=cell(name); m=1.2*(np.random.default_rng(3).standard_normal(a.shape[:2])*.008); A[r]=np.clip(a+m[...,None],0,1); put(name,relief(cv2.GaussianBlur(hh.astype('f4'),(0,0),.8),kk),gl)
'''+s[b:]
s=s.replace("A[500:1300,:1100],N[500:1300,:1100]],1)","A[1500:,:1100],N[1500:,:1100]],1)"); open(p+'atlas2.py','w').write(s)
