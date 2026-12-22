import sys; sys.path.insert(0,'/tmp/claude-0/s/702872811153/scratchpad/w_gfx/src'); from over import *
Y=SC+'yt_frames/'; r=lambda q:cv2.imread(Y+q+'.jpg'); LS={}
def seg(nm,a,b):
    P=LN[nm]; i=(np.arange(int(a),int(b))%n); return P[i]
for nm,P,top in W['BL']:
    c=P.mean(0); i=np.argmin(np.hypot(LN['mid'][:,0]-c[0],LN['mid'][:,2]-c[2])); 
    if nm!='' or True: LS[nm+str(len(LS))]=(i,P,top)
if __name__=='__main__':
    for k,(i,P,top) in LS.items():
        if 1080<i<1160 or 1660<i<1740: print(k,i,len(P),P[0].round(1),round(top,1))
    print({k:v.shape for k,v in LN.items()},W['BA'][0][0],len(W['BA']))
