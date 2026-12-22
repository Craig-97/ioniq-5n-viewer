"""letters and badges as polygons (mm, x right as read, y up) and plates standing on a surface"""
import numpy as np; from shapely.geometry import LineString,Polygon,Point,MultiPolygon,box; from shapely.ops import unary_union; from shapely import affinity as af
from kit import *
arc=lambda cx,cy,rx,ry,a,b,n=24:[(cx+rx*np.cos(t),cy+ry*np.sin(t)) for t in np.radians(np.linspace(a,b,n))]
def letter(c,h=10.,s=1.7,wide=1.):
    """plain geometric capitals: height h, stroke s"""
    k=s/2; r=h/2; S=lambda *L:unary_union([LineString(l).buffer(k,cap_style=2,join_style=2) for l in L])
    if c=='I': return S([(0,0),(0,h)])
    if c=='O': return Point(0,r).buffer(r+.02*h,32).difference(Point(0,r).buffer(r-s,32))
    if c=='Q': return letter('O',h,s).union(S([(.12*h,.33*h),(.52*h,-.09*h)]))
    if c=='N': w=.43*h; return unary_union([box(-w,0,-w+s,h),box(w-s,0,w,h),Polygon([(-w,h),(-w+s*1.15,h),(w,0),(w-s*1.15,0)])])
    if c=='5': R=.335*h; return unary_union([S(arc(-.03*h,R,R-k,R-k,-150,125)),S([(-.03*h+(R-k)*np.cos(np.radians(125)),R+(R-k)*np.sin(np.radians(125))),(-.17*h,h-k),(.27*h,h-k)]),S([(-.17*h,h-k),(-.14*h,h-k)])])
    raise KeyError(c)
def text(L,h,s): return [(af.translate(letter(c,h,s),x,0)) for c,x in L]
def nbadge(w):
    """the N of the badge: silver body, red wedge, black bar; w = overall width"""
    k=w/18.; f=lambda L:Polygon([((x-912.6)*k,(562.2-y)*k) for x,y in L]).buffer(0)
    sil=f([(903.6,565.7),(907.4,565.7),(908.3,563.5),(908.8,562.75),(909.4,562.6),(910.2,562.9),(911.4,563.9),(912.6,564.9),(913.9,565.6),(914.8,565.7),(916,565.7),(919.2,558.4),(915.5,558.4),(913.95,561.9),(913.4,562.3),(912.7,562.1),(911.4,560.9),(910.3,559.8),(909.2,559),(908,558.6),(906.8,558.6)])
    return dict(sil=sil,red=f([(912.75,562.),(914.05,558.9),(915.2,558.9),(913.7,562.1),(913.2,562.25)]),bar=f([(916.25,565.7),(918.35,565.7),(921.35,558.9),(919.25,558.9)]))
def hbadge(w=147.,ht=74.):
    E=lambda a,b:Polygon(arc(0,0,a,b,0,358,90)); a,b=w/2,ht/2; ring=E(a,b).difference(E(a*.893,b*.79)); X_=lambda x,y:((x-758)/39*a,(534.5-y)/10.5*b)
    bar=Polygon([X_(*p) for p in ((744.3,526),(741,528.8),(737.5,532),(734.5,536),(731.6,541),(735.5,541.6),(740,539.8),(746,538.2),(753,536.9),(760,536.1),(766,536.05),(768.6,536.7),(769,537.9),(767.5,540),(764.6,543.4),(771.5,543),(775.5,539),(779.5,534),(783.8,528.6),(780,527),(776,529),(768,531),(760,532.4),(753,532.9),(748.8,532.7),(747.2,531.6),(748,529.4),(751.2,525.6))]).intersection(E(a-1,b-1)); return ring.union(bar)
def polys(g): return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.05]
def plate(M,node,mat,g,c,n,up=(0,0,1),t=2.,r=.35,sink=3.,z=0.,h=None):
    """stand the polygon(s) g on point c, normal n (towards the viewer), t high"""
    n=unit(n); u=unit(np.cross(up,n)); W=np.stack([u,np.cross(n,u),n]); c=np.asarray(c,float)+n*(z+t)
    for p in polys(g):
        p=p.simplify(.02); e=np.array(p.exterior.coords)[:-1]; H=[np.array(q.coords)[:-1] for q in p.interiors]; v,f=slab(e,c,W,t+sink,min(r,t*.6),h=h,holes=H,k=1); M.add(node,mat,v,f,deg=30)
