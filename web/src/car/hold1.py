import json,sys,numpy as np,hold,fit
R={'U11':{'wf':(538.4,815.4),'wr':(893.7,822),'rgB':(976.1,633.9),'-rgB':(1237.7,634),'dmT':(734.2,660),'drT':(891.4,641.1),'tgSu':(1001,661.5),'antT':(1006.4,531.6),'spJ':(926.4,588.5),'dmSu':(720.4,692.1),'drSu':(884.2,669.6),'drF':(863.7,704.8),'qK':(952.3,743.4),'h1ft':(690.6,701.5),'h1rb':(712.3,705),'h2ft':(829,681.3),'h2rb':(854.1,685.4),'tsT':(1050.3,663.4),'-tsT':(1257.9,662)}}
R.update(json.load(open('hold_marks.json')) if len(sys.argv)>1 else {})
if __name__=='__main__':
    o=json.load(open('hold0.json'))
    for k in R:
        c,e=hold.solve(k,R[k],hold.ST[k],kpr=.01,cp=25); o[k]=c.tolist(); v=np.array(list(e.values())); px=1/c[6]*np.linalg.norm(c[3:6]-[0,1500,300]); print(k,c[3:7],c[7:],'| med %.2f p90 %.2f max %.2f px, 1 px = %.1f mm |'%(np.median(v),np.percentile(v,90),v.max(),px),{n:round(float(a),1) for n,a in e.items()})
    json.dump(o,open('hold1.json','w'))
