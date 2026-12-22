import pickle,numpy as np,trimesh,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
O={k:trimesh.Trimesh(v.astype(float),f,process=False) for k,(v,f) in pickle.load(open('seatS.pkl','rb')).items()}
C=dict(trim_front='r',trim_rear='b',centre_block='m',rear_shell='g'); names=[n for n in O if not n.startswith(('st_','cushion','valance','height','rail','lever','icon','bracket','base','buckle','recline','felt','cross','airbag','N_'))]
T='/tmp/claude-0/s/702872811153/scratchpad/m/'
def seg(m,n,o): return trimesh.intersections.mesh_plane(m,n,o)
def plot(a,n,o,ax,extra={}):
    for k in names:
        s=seg(O[k],n,o)
        if len(s): a.add_collection(LineCollection(s[:,:,ax],colors=C.get(k,'k' if 'insert' not in k else '#c80'),lw=1.4))
    for k,(m,c) in extra.items():
        s=seg(m,n,o)
        if len(s): a.add_collection(LineCollection(s[:,:,ax],colors=c,lw=1.6))
if __name__=='__main__':
    fig,ax=plt.subplots(2,4,figsize=(26,15))
    for a,x in zip(ax.ravel(),[70,80,95,110,125,140,155,164]):
        plot(a,[1,0,0],[x+.01,0,0],[1,2]); a.set_title(f'x={x}'); a.set_aspect('equal'); a.set_xlim(-75,95); a.set_ylim(-60,75); a.grid(alpha=.4); a.set_xticks(range(-70,100,10)); a.set_yticks(range(-60,80,10))
    plt.tight_layout(); plt.savefig(T+'sec.png',dpi=60)
    fig,ax=plt.subplots(2,3,figsize=(27,20))
    for a,z in zip(ax.ravel(),[-60,10,35,60,110,180]):
        plot(a,[0,0,1],[0,0,z+.01],[0,1]); a.set_title(f'z={z}'); a.set_aspect('equal'); a.set_xlim(-10,290); a.set_ylim(-120,130); a.grid(alpha=.4); a.set_xticks(range(0,300,20)); a.set_yticks(range(-120,140,20))
    plt.tight_layout(); plt.savefig(T+'secz.png',dpi=55)
