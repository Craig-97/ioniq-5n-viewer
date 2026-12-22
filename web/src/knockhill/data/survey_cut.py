"""Cuts the circuit out of the public laser survey of Scotland.  survey_cut.py LAZ_DIR [get] [pts] [grid] [wide]   writes refs/lidar (or $LIDAR)
get: download the point tiles into LAZ_DIR/p4 and /p5 (about 410 MB), pts: points of the cut-out, grid: 50 cm bare ground and surface, wide: 4 m bare ground of the 10 km square.  Needs laspy, lazrs, rasterio.
Phase 4 was flown on 21 May 2018, phase 5 on 29 and 31 July 2020 (GPS times of the points)"""
import sys,os,urllib.request,numpy as np
B='https://srsp-open-data.s3.eu-west-2.amazonaws.com/lidar/'; O=os.environ.get('LIDAR',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../refs/lidar/')); D=sys.argv[1]
X0,X1,Y0,Y1=305400,307600,693100,694900; T=('NT0593','NT0594','NT0693','NT0694','NT0793','NT0794')
if 'get' in sys.argv:
    for p in(4,5):
        os.makedirs(f'{D}/p{p}',exist_ok=True)
        for t in T:
            if not os.path.exists(f'{D}/p{p}/{t}.laz'): urllib.request.urlretrieve(f'{B}phase-{p}/laz/27700/gridded/{t}_4PPM_LAS_PHASE{p}.laz',f'{D}/p{p}/{t}.laz')
if 'pts' in sys.argv:
    import laspy
    for p in(4,5):
        R=[]
        for t in T:
            l=laspy.read(f'{D}/p{p}/{t}.laz'); x,y=np.asarray(l.x),np.asarray(l.y); m=(x>=X0)&(x<X1)&(y>=Y0)&(y<Y1); g=lambda a,ty=None:np.asarray(getattr(l,a))[m].astype(ty) if ty else np.asarray(getattr(l,a))[m]
            R.append(dict(E=x[m],N=y[m],H=g('z',np.float32),I=g('intensity'),c=g('classification',np.uint8),rn=g('return_number',np.uint8),nr=g('number_of_returns',np.uint8),src=g('point_source_id'),a=g('scan_angle_rank',np.int8)))
        np.savez_compressed(f'{O}points_p{p}.npz',**{k:np.concatenate([r[k] for r in R]) for k in R[0]})
if 'grid' in sys.argv or 'wide' in sys.argv: import rasterio
if 'grid' in sys.argv:
    from rasterio.windows import from_bounds
    for p in(5,4):
        for k in('dtm','dsm'):
            A=np.full((int((Y1-Y0)*2),int((X1-X0)*2)),np.nan,np.float32)
            for q in('NW','NE','SW','SE'):
                with rasterio.open(f'/vsicurl/{B}phase-{p}/{k}/27700/gridded/NT09{q}_50CM_{k.upper()}_PHASE{p}.tif') as d:
                    b=d.bounds; e0,e1,n0,n1=max(X0,b.left),min(X1,b.right),max(Y0,b.bottom),min(Y1,b.top)
                    if e1<=e0 or n1<=n0: continue
                    a=d.read(1,window=from_bounds(e0,n0,e1,n1,d.transform).round_offsets().round_lengths()).astype(np.float32); a[(a==d.nodata)|(a<-1000)|(a>3000)]=np.nan; r=int(round((Y1-n1)*2)); c=int(round((e0-X0)*2)); v=A[r:r+a.shape[0],c:c+a.shape[1]]; v[:]=np.where(np.isnan(a),v,a)
            np.savez_compressed(f'{O}{k}_{p}.npz',H=A,org=np.array([X0,Y1,.5]))
if 'wide' in sys.argv:
    A=np.full((2500,2500),np.nan,np.float32)
    for q,(r,c) in dict(NW=(0,0),NE=(0,1),SW=(1,0),SE=(1,1)).items():
        with rasterio.open(f'/vsicurl/{B}phase-5/dtm/27700/gridded/NT09{q}_50CM_DTM_PHASE5.tif',overview_level=2) as d: a=d.read(1).astype(np.float32); a[a<-1000]=np.nan; A[r*1250:r*1250+1250,c*1250:c*1250+1250]=a
    np.savez_compressed(O+'wide_5.npz',H=A,org=np.array([300000,700000,4.]))
