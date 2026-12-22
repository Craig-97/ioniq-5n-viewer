p='/home/user/ioniq5n-seat/web/src/knockhill/'
def edit(f,R):
    s=open(f).read()
    for a,b in R: assert s.count(a)==1,(f[-20:],s.count(a),a[:80]); s=s.replace(a,b)
    open(f,'w').write(s)
edit(p+'signs.py',[("a=o*np.array([.165,.170,.178])*(1+.10*g)","a=o*np.array([.118,.122,.130])*(1+.10*g)"),("d=np.clip((Y-.7+.1*g)*2.4,0,1)*.45; a=a*(1-d[...,None])+np.array([.42,.39,.33])","a+=(np.clip(b/(b.std()+1e-6)-1.1,0,2)*.055)[...,None]; d=np.clip((Y-.78+.1*g)*2.4,0,1)*.30; a=a*(1-d[...,None])+np.array([.36,.34,.29])"),("for i in range(74):","for i in range(110):"),("w_=q.uniform(.0025,.011)","w_=q.uniform(.0014,.006)"),("return a,b,.62","return a,b*1.25,.46"),
 ("a=o*np.array([.60,.605,.59])","a=o*np.array([.50,.51,.50])"),("a=o*np.array([.52,.37,.225])","a=o*np.array([.455,.375,.285])"),("dk=np.clip(cub(q,h,w,5,12)-.5,0,1)*.55","dk=np.clip(cub(q,h,w,5,12)-.2,0,1)*.35")])
edit(p+'props.py',[("            if a<=k<e: return c,","            if a<=k<e and (c!='wood' or j==int(np.argmin(np.abs(mid_-(a+e)/2)))): return c,"),
 ("(133.8,136.,'wood'),(136.,141.4,'tarp'),(141.4,144.9,'wood'),(144.9,153.5,'tarp')","(132.8,137.,'wood'),(141.4,144.9,'wood'),(133.8,153.5,'tarp')"),
 ("    for i in range(n_): t0,t1=L_*i/n_,L_*(i+1)/n_; SP.quad([Q(t0,D,g+.6),Q(t1,D,g+.6),Q(t1,D,K),Q(t0,D,K)],'grey',ao=(.45,.6)); SP.quad(","    for i in range(n_*2):                                                                              # cut small enough for the stored light to reach in\n        t0,t1=L_*i/n_/2,L_*(i+1)/n_/2; lv=np.array([0,.12,.4,.7,.93,1.])\n        for v0,v1 in zip(lv[:-1],lv[1:]): SP.quad([Q(t0,D,g+.6+(K-g-.6)*v0),Q(t1,D,g+.6+(K-g-.6)*v0),Q(t1,D,g+.6+(K-g-.6)*v1),Q(t0,D,g+.6+(K-g-.6)*v1)],'white',v=(v0,v1))\n    for i in range(n_): t0,t1=L_*i/n_,L_*(i+1)/n_; SP.quad("),
 ("SP.quad([Q(L_,-.1,F),Q(0,-.1,F),Q(0,D,K-.05),Q(L_,D,K-.05)],'c_charcoal',ao=(.55,.35))","[SP.quad([Q(L_*(i+1)/6,D*j/4,F+(K-F)*j/4-.05),Q(L_*i/6,D*j/4,F+(K-F)*j/4-.05),Q(L_*i/6,D*(j+1)/4,F+(K-F)*(j+1)/4-.05),Q(L_*(i+1)/6,D*(j+1)/4,F+(K-F)*(j+1)/4-.05)],'c_silver') for i in range(6) for j in range(4)]"),
 ("SP.quad([q[1],q[0],q[3],q[2]] if sg>0 else q,'grey',ao=(.45,.5))","SP.quad([q[1],q[0],q[3],q[2]] if sg>0 else q,'white',ao=(.45,.5))"),
 (",(1655,1690,36,44)","")])
edit(p+'layout.py',[("(1094,1172,1.1,1.15,5)","(1094,1172,1.1,2.6,5)"),("(1674,1700,1.2,1.9,3)","(1667,1700,1.2,.9,3),(1672,1700,1.2,1.4,3),(1677,1700,1.2,2.,3)")])
edit(p+'place.py',[("if hh>16: continue","if hh>16: continue\n        if P_x(fx.ravel()[j]): hh*=1.32                                                                   # grown since the survey of 2020: they stand over the stand's roof in the dashcam still"),(".min()<2.5",".min()<2.2")])
s=open(p+'place.py').read(); s=s.replace("    fx,fz=np.meshgrid(np.arange(-430,-300,1.)","    P_x=lambda x:-402<x<-368\n    fx,fz=np.meshgrid(np.arange(-430,-300,1.)"); 
s=s.replace("    out.append([-364.5,28.6,","""    # gorse on the bank behind the infield wall before the hairpin: low canopy in the survey, a closed thicket in the stills
    fx,fz=np.meshgrid(np.arange(-235,-60,1.5),np.arange(20,190,1.5)); fh=height(fx,fz,'dsm')-height(fx,fz); s_,l_,d_=frenet(np.c_[fx.ravel(),fz.ravel()]); ok_=(s_>1300)&(s_<1520)&(l_<-17.5)&(l_>-60); print('gorse canopy share',np.mean(fh.ravel()[ok_]>.7).round(3))
    for j in np.argsort(-fh.ravel()):
        hh=float(fh.ravel()[j])
        if hh<.75: break
        if hh>6 or not ok_[j]: continue
        P_=np.array([fx.ravel()[j],fz.ravel()[j]])+rf.uniform(-.6,.6,2)
        if np.hypot(*(have-P_).T).min()<1.9: continue
        have=np.vstack([have,P_]); out.append([P_[0],P_[1],max(1.1,hh*.75),max(2.4,hh*1.6),5.,rf.uniform(.8,1.1)])
    out.append([-364.5,28.6,""",1); open(p+'place.py','w').write(s)
edit(p+'gi.py',[("np.exp(-np.clip(r,0,99)/(.35+1.5*use))*(.35+1.1*use)","np.exp(-np.clip(r,0,99)/(.28+.75*use))*(.30+.85*use)")])
edit('/tmp/claude-0/s/702872811153/scratchpad/w_kh/site/surface.js',[("rub=clamp(m.g*(.95+st*1.2),0.,.80)","rub=clamp(m.g*(.70+st*1.0),0.,.66)"),("vec3 a=vec3(.0660,.0664,.0672)","vec3 a=vec3(.0730,.0734,.0740)"),("a*=1.-jo*(.55+1.2*g2)","a*=1.-jo*(.26+.8*g2)"),
 ("smoothstep(1.58-w,1.58+w,q+g2*.05)","smoothstep(1.86-w,1.86+w,q+g2*.06)"),("smoothstep(1.80-w,1.80+w,q+g2*.05)","smoothstep(2.70-w,2.70+w,q+g2*.06)")])
