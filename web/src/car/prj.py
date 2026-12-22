import fit,json,numpy as np
C=json.load(open('fit.json'))['C']
def pr(k,P): P=np.atleast_2d(np.array(P,float)); return fit.cam(np.repeat(np.array(C[k.lstrip('-')])[None],len(P),0),P*[-1 if k[0]=='-' else 1,1,1])
