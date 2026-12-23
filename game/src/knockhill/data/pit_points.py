"""Survey points round the pit lane.  pit_points.py P4.laz P5.laz   (tile NT0694 of phases 4 and 5) -> $KH/pit_points.npy"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import laspy; from layout import *
R=[]
for p,f in zip((4,5),sys.argv[1:]):
    l=laspy.read(f); x,y=np.asarray(l.x),np.asarray(l.y); m=(x>306100)&(x<306800)&(y>694040)&(y<694330); X,Z=from_osgb(x[m],y[m]); R.append(np.c_[X,Z,np.asarray(l.z)[m]-Y0,np.asarray(l.intensity)[m],np.asarray(l.classification)[m],np.asarray(l.return_number)[m],np.asarray(l.number_of_returns)[m],np.asarray(l.point_source_id)[m],np.full(m.sum(),p)]); print(p,m.sum())
np.save(KH+'pit_points.npy',np.concatenate(R).astype('f4'))
