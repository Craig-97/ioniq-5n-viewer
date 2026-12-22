src=open('/tmp/claude-0/s/702872811153/scratchpad/w_gfx/src/t1.py').read().split("for name,f in")[0]; exec(src)
src=open('/tmp/claude-0/s/702872811153/scratchpad/w_gfx/src/t1.py').read(); exec(src[src.index('def widest'):src.index("for nm,a,b")])
# lay the widest arcs of all corners into one line, everything else least bending; time it
o=np.load('/tmp/claude-0/s/702872811153/scratchpad/w_kh/rl_n.npz')['o']; car=dict(RL.CAR,power=335e3)
def T(o): k_,d=RL.geometry(C,o[None],NL); k_=G1(k_,1.5,axis=1,mode='wrap'); return RL.lap(k_,d,*ground(o[None],np.arange(n)),car)
print('now',T(o)[1])
for nm,a,b in(('T1+left',215,440),('T3',455,560),('chicane',690,800),('Clark',1020,1130),('hairpin',1600,1760)):
    R_,w=widest(a,b,lL,lR); q=o.copy(); j=np.array(list(w)); f=np.clip(np.minimum(j-j[0],j[-1]-j)/60,0,1); f=f*f*(3-2*f); q[j]=q[j]*(1-f)+f*np.array(list(w.values())); q=G1(q,3,mode='wrap'); v,t=T(q); print(nm,round(R_),'lap with it',round(float(t[0]),2),'slowest mph there',round(v[0][a:b].min()*2.237),'at',a+int(v[0][a:b].argmin()))
