"""final cameras of the kept-out photos: marks over the whole length; hubs where the finished wheel has its cap. Then the errors, and what other choices of marks give."""
import json,numpy as np,hold,hold1,fit
hold.X['wf']=[931,2,6]; hold.X['wr']=[931,3002,6]
R=dict(hold1.R); R.update(json.load(open('hold_marks.json')))
R['O10'].pop('lampR',None); R['O10'].update({'orTf':(959.8,693.3),'orBf':(970.5,715.2),'-dIt':(830.9,664.9),'-dIb':(831,682.4),'-blT':(849.6,750),'blT':(1072.3,746.3),'-faT':(772.6,698.6),'-dOt':(696.5,659.7)})
R['B315'].update({'orTf':(926.4,673.4),'orBf':(936.5,694.5),'HcC':(913.1,628.6),'-dIt':(813.5,656.5),'-dIb':(813.7,670.3),'-dOt':(692.8,650.1),'blT':(1020.2,708.7),'-faT':(764.1,693.3)})
if __name__=='__main__':
    o={}
    for k in R:
        for nm,skip in (('all',()),('no wheels',('wf','wr'))):
            M={n:v for n,v in R[k].items() if n.lstrip('-') not in skip}; c,e=hold.solve(k,M,hold.ST[k],kpr=.01,cp=25)
            if nm=='all': o[k]=c.tolist()
            v=np.array(list(e.values())); mm=np.linalg.norm(c[3:6]-[0,1500,300])/c[6]; print(k,nm,len(M),'marks cam',c[3:7].round(0),'cx,cy %.0f %.0f'%(c[8]-750,c[7]),'| med %.2f p90 %.2f max %.2f px, 1 px = %.1f mm'%(np.median(v),np.percentile(v,90),v.max(),mm)); print('   ',{n:round(float(a),1) for n,a in e.items() if a>1.2})
    json.dump(o,open('hold2.json','w'))
