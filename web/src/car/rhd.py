import final_chk_lib as L
def load(f,rhd): return [(n,m,V*[-1,1,1],F[:,::-1]) if rhd and n=='wipers' else (n,m,V,F) for n,m,V,F in L.load(f)]
