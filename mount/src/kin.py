"""Kinematics of the mount in its own axes (X outboard, Y rearward along the bolt, Z up), for the +X side.  Mirrored in the viewer's JS."""
import numpy as np, trimesh
def T(p=(0,0,0),R=np.eye(3)): M=np.eye(4); M[:3,:3]=R; M[:3,3]=p; return M
def Rx(d): c,s=np.cos(np.radians(d)),np.sin(np.radians(d)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(d): c,s=np.cos(np.radians(d)),np.sin(np.radians(d)); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(d): c,s=np.cos(np.radians(d)),np.sin(np.radians(d)); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def pose(h=27,ext=25,lev=None,pan=0,tilt=7):
    lev=h if lev is None else lev
    A=T((0,9.5,0),Ry(-h)); S=A@T((175+ext,0,0)); H=S@T((0,-1.5,0),Ry(lev)); F=H@T((0,-22.5,23.3),Rz(pan)); C=F@T((0,8,22.5),Rx(tilt))
    up=lambda v:trimesh.geometry.align_vectors([0,0,1],v)
    P={'front_plate':T(),'rear_plate':T(),'front_pad':T(),'rear_pad':T(),'arm':A,'slider':S,'clamp_bar':A@T((112,0,0)),'head':H,'fork':F,'camera':C,'knob':A@T((0,11.4,0))}
    return P
lens=lambda P:(P['camera']@[18.5,-19.5,45,1])[:3]
