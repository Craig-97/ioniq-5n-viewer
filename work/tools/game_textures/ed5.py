p='/home/user/ioniq5n-seat/web/src/knockhill/'; s=open(p+'props.py').read()
def rep(a,b,c=1):
    global s; assert s.count(a)==c,(s.count(a),a[:70]); s=s.replace(a,b)
rep("SP.quad([a+v,b+v,b+u,a+u],cell,v=(.35,.65)","SP.quad([a+u,b+u,b+v,a+v],cell,v=(.35,.65)")
rep("SP.quad([Q(t0,D,g+.6),Q(t1,D,g+.6),Q(t1,D,K),Q(t0,D,K)],'dark',ao=(.45,.6))","SP.quad([Q(t0,D,g+.6),Q(t1,D,g+.6),Q(t1,D,K),Q(t0,D,K)],'grey',ao=(.45,.6))")
rep("SP.quad([q[1],q[0],q[3],q[2]] if sg>0 else q,'dark',ao=(.45,.5))","SP.quad([q[1],q[0],q[3],q[2]] if sg>0 else q,'grey',ao=(.45,.5))")
rep("hx,hz=-389.3,-50.2; y=base(hx,hz)-.2; SP.box([hx,y,hz],(2.6,2.4,2.5),1.35,'concrete',top='c_roof'); SP.box([hx,y+2.5,hz],(2.8,2.6,.12),1.35,'c_silver')","hx,hz=-383.2,-54.3; y=base(hx,hz)-.2; SP.box([hx,y,hz],(4.1,2.4,2.6),-.49,'concrete',top='c_roof'); SP.box([hx,y+2.6,hz],(4.3,2.6,.12),-.49,'c_silver')")
rep("R_=[(0.,-.2),(-6.,-.6),(-12.,-.4),(-19.,.6),(-24.,1.6)]","R_=[(-.3,-.2),(-6.,-.8),(-12.,-.8),(-18.5,.2)]")
rep("def run_(cell,a,b,h=1.02,legs=.10)","def run_(cell,a,b,h=1.02,legs=.34)")
# nothing parked right behind the stand at the hairpin
rep("    used.append((x,z,r)); return True","    if np.hypot(x+345,z+75)<48: return False\n    used.append((x,z,r)); return True")
open(p+'props.py','w').write(s)
t=open(p+'signs.py').read(); t=t.replace("[.176,.615,.622]","[.172,.600,.640]").replace("a=o*np.array([.66,.51,.355])","a=o*np.array([.74,.60,.44])"); open(p+'signs.py','w').write(t)
l=open(p+'layout.py').read(); assert '(1604,1652,1.2,1.3,4)' in l; l=l.replace('(1604,1652,1.2,1.3,4)','(1604,1652,1.2,.40,4)'); open(p+'layout.py','w').write(l)
q=open(p+'place.py').read(); a="    T=np.array(out); s,l,d=frenet(T[:,:2]);"; assert q.count(a)==1
q=q.replace(a,'''    # the row of firs behind the stand at the hairpin: in the survey one unbroken strip up to 9 m high, in the stills a dark hedge over its roof; and the lone tree behind the boards before the hairpin, 2026 stills only
    fx,fz=np.meshgrid(np.arange(-430,-300,1.),np.arange(-230,-56,1.)); fh=height(fx,fz,'dsm')-height(fx,fz); have=np.array([[o_[0],o_[1]] for o_ in out]); rf=np.random.default_rng(5)
    for j in np.argsort(-fh.ravel()):
        hh=float(fh.ravel()[j])
        if hh<3.6: break
        if hh>16: continue
        P_=np.array([fx.ravel()[j],fz.ravel()[j]])
        if np.hypot(*(have-P_).T).min()<2.5 or any(b['g'].distance(Point(*P_))<2 for b in BLD if near(b['g'],560)): continue
        have=np.vstack([have,P_]); out.append([P_[0],P_[1],hh*1.05,hh*rf.uniform(.55,.75),float(rf.choice([1.,1.,2.])),rf.uniform(.8,1.05),float(yy(P_[0],P_[1]))])
    out.append([-364.5,28.6,5.4,4.6,4.,.95,float(yy(-364.5,28.6))])
'''+a); open(p+'place.py','w').write(q)
g=open(p+'ground.py').read(); a="lush=np.array([.052,.082,.026],np.float32)"; assert g.count(a)==1; g=g.replace(a,"lush=np.array([.066,.108,.029],np.float32)"); open(p+'ground.py','w').write(g)
f=S='/tmp/claude-0/s/702872811153/scratchpad/w_kh/site/surface.js'; j=open(f).read()
def r2(a,b):
    global j; assert j.count(a)==1,(j.count(a),a); j=j.replace(a,b)
r2("rub=clamp(m.g*(1.35+st*1.5),0.,.94)","rub=clamp(m.g*(.95+st*1.2),0.,.80)"); r2("vec3 a=vec3(.0590,.0596,.0610)","vec3 a=vec3(.0660,.0664,.0672)")
r2("ln=band(d,-.06,.06,w)","ln=band(d,-.04,.04,w)*.9"); r2("nr=band(d+1.55,-.09,.09,w)*band(m-cx-.12,-.17,.17,wl)*(.55+.45*sin(m*61.+i*9.))","nr=band(d+1.55,-.07,.07,w)*band(m-cx-.12,-.15,.15,wl)*(.45+.35*sin(m*47.+i*9.))")
open(f,'w').write(j)
