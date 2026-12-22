"""Takes the shapes the driver has to fit from the page's own models. Out: k/seat.npz (the seat as it stood before it was moved back by SEATZ), k/cabin.npz, k/rim.npz, all in frame D"""
from common import *
if __name__=='__main__':
    S=nodes(SITE+'/assets/seat_lo.glb'); V,F=join([(v,f) for _,v,f in S['seat']]); np.savez(K+'/seat.npz',V=V+[0,0,.07],F=F)
    C=nodes(SITE+'/assets/cabin.glb'); V,F=join([(v+(0 if n in('wheel','rim','hands','shoes') else np.array([-.3716,0,0])),f) for n in ('cabin','centre','roof','rear','mirror','wheel') for m,v,f in C[n] if not m.startswith('dec') and m!='glass']); np.savez(K+'/cabin.npz',V=V,F=F)
    V,F=join([(v,f) for m,v,f in C['rim'] if not m.startswith('dec')]); np.savez(K+'/rim.npz',V=V,F=F); print('car read')
