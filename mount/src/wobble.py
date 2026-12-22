"""First wobble frequency of the boom, beam model.  y = fore and aft, z = up; torsion couples y with the camera's height above the arm."""
import numpy as np
E=2000*.9; G=E/2/1.38   # ASA print, solid, MPa
def tube(b,h): return .2*b*h**3 if b>h else .2*h*b**3
def U():  # channel: floor 47.2x7.8, walls 6.35x20.2
    A=[(47.2*7.8,3.9,47.2*7.8**3/12),(2*6.35*20.2,17.9,2*6.35*20.2**3/12)]; S=sum(a for a,_,_ in A); c=sum(a*y for a,y,_ in A)/S
    Iz=sum(i+a*(y-c)**2 for a,y,i in A); Iy=7.8*47.2**3/12+2*(20.2*6.35**3/12+6.35*20.2*20.4**2); J=(47.2*7.8**3+2*20.2*6.35**3)/3; return Iz,Iy,J
bar=(34*20**3/12,20*34**3/12,.2*34*20**3*1.05); hub=(50*28**3/12,28*50**3/12,.2*50*28**3)
def seg(x,ext):
    if x<34: return hub
    b=x>35+ext; a=x<135; u=U(); r=[0,0,0]
    for i in range(3): r[i]=(u[i] if a else 0)+(bar[i] if b else 0)
    return r
def freq(ext,m=.271,hz=78,ycg=-24):
    L=175+ext; xs=np.arange(14,L,1.)+.5; I=np.array([seg(x,ext) for x in xs]); a=L-xs
    cyy=(a*a/(E*I[:,0])).sum()+hz*hz*(1/(G*I[:,2])).sum()   # mm/N fore-aft at the camera
    czz=(a*a/(E*I[:,1])).sum()+ycg**2*(1/(G*I[:,2])).sum()
    czz+=0; mb=.115*.35+.145*.1; M=m+mb
    f=lambda c:np.sqrt(1/(c*1e-3)/M)/2/np.pi; return cyy,czz,f(cyy),f(czz)
for e in (0,25,60): c=freq(e); print(f'ext {e}: fore-aft {1/c[0]:.0f} N/mm {c[2]:.0f} Hz, up-down {1/c[1]:.0f} N/mm {c[3]:.0f} Hz')
