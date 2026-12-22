import json,numpy as np,fit; from scipy.optimize import least_squares
np.set_printoptions(precision=1,suppress=True,linewidth=200)
D=json.load(open('fit_b1.json')); M=json.load(open('marks_b1.json'))['G5']; X=D['X']; C0=np.array(D['C']['G5'])
mk=[(n,np.array(X[n.lstrip('-')])*[-1 if n[0]=='-' else 1,1,1],np.array(p)) for n,p in M.items() if n.lstrip('-') in X]
P=np.array([a for _,a,_ in mk]); Q=np.array([b for *_,b in mk]); S=np.array([-1,1,1])
# strip: outermost point of the upper edge at both sides (rows); rf1 top; mirror
E=[('strip upper',(872,2950,645.),(507.6,484.),(995.9,482.4)),('arch line top',(931,3000,519.),(486.4,522.),(1018,520.5)),('mK',(1049,866,817.),(515,455.),(987.9,451.)),('mL',(1093,893,729.),(505,475.3),(997.7,471.3))]
Pe=np.array([q for n,p,a,b in E for q in (p,np.array(p)*S)]); Qe=np.array([q for n,p,a,b in E for q in (a,b)])
def run(name,wu,wv,use,fix=None):
    def f(c):
        e=fit.cam(np.repeat(c[None],len(P),0),P)-Q; r=[e[:,0]*wu,e[:,1]*wv]; e2=(fit.cam(np.repeat(c[None],len(Pe),0),Pe)-Qe)
        for i in range(len(E)):
            if i in use: r+= [e2[2*i:2*i+2,0]*wu*2,e2[2*i:2*i+2,1]*wv*2]
        r.append([(c[7]-502)/40,(c[8]-750)/25,c[9]/1e-5]); 
        if fix: r.append([(c[4]-fix)/10])
        return np.concatenate(r)
    s=least_squares(f,C0,x_scale=np.r_[1e-3,1e-3,1e-3,10,100,10,30,5,5,.01],loss='soft_l1'); c=s.x; e=fit.cam(np.repeat(c[None],len(P),0),P)-Q; e2=fit.cam(np.repeat(c[None],len(Pe),0),Pe)-Qe
    print(name,'cam',c[3:7],'cost %.1f'%s.cost,'med |u| %.2f |v| %.2f'%tuple(np.median(abs(e),0)),{E[i][0]:(round((e2[2*i+1,0]-e2[2*i,0])/2,1),round(e2[2*i:2*i+2,1].mean(),1)) for i in range(4)})
print('(half width error, height error; model minus photo)')
run('v only, marks          ',.02,1,()); run('v only + strip         ',.02,1,(0,1)); run('v only + strip + mirror',.02,1,(0,1,2,3))
run('u only                 ',1,.02,()); run('u only + strip         ',1,.02,(0,1)); run('both + strip           ',1,1,(0,1))
for d in (12500,14000,16000,20000): run('both+strip, D=%d'%d,1,1,(0,1),d)
