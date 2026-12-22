// Small position-based cloth solver (XPBD, one pass per small step). Called from cloth.py once per frame.
// gcc -O3 -march=native -ffast-math -shared -fPIC -o cloth.so cloth.c -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef double R;
static inline R dot(const R*a,const R*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
typedef struct { int nv; R*x,*v,*w; int ne; const int*e; const R*l,*ce; int nb; const int*b; const R*b0; const R*cb; } M;
// contact lists: for each cloth point up to K near points of a solid (index -1 = none); p0,p1,n0,n1: the solid's points and normals at the start and the end of the frame
static inline int solid(R*x,const R*xp,const int*ix,int K,const R*p0,const R*p1,const R*n0,const R*n1,R t,R dtf,R thick,R mu,R depth,R stiff,R sig2){
  R sw=0,sd=0,N[3]={0,0,0},U[3]={0,0,0};
  for(int k=0;k<K;k++){int i=ix[k];if(i<0)break;const R*a=p0+3*i,*b=p1+3*i,*m=n0+3*i,*q=n1+3*i;R p[3],n[3],d[3];for(int c=0;c<3;c++){p[c]=a[c]+(b[c]-a[c])*t;n[c]=m[c]+(q[c]-m[c])*t;d[c]=x[c]-p[c];}
    R r2=dot(d,d),w=exp(-r2/sig2)+1e-9;sw+=w;sd+=w*dot(d,n);for(int c=0;c<3;c++){N[c]+=w*n[c];U[c]+=w*(b[c]-a[c])*dtf;}}
  if(sw<=0)return 0; sd/=sw; if(sd>=thick||sd<-depth)return 0; R l=sqrt(dot(N,N))+1e-12;for(int c=0;c<3;c++){N[c]/=l;U[c]/=sw;}
  R push=(thick-sd)*stiff;if(push>.004)push=.004;for(int c=0;c<3;c++)x[c]+=N[c]*push;
  R d[3],dn;for(int c=0;c<3;c++)d[c]=x[c]-xp[c]-U[c];dn=dot(d,N);for(int c=0;c<3;c++)d[c]-=dn*N[c];R dl=sqrt(dot(d,d));if(dl>1e-12){R f=mu*push/dl;if(f>1)f=1;for(int c=0;c<3;c++)x[c]-=d[c]*f;}
  return 1;}
void frame(int nv,R*x,R*v,const R*im,int ne,const int*e,const R*l,const R*ce,int nb,const int*bi,const R*b0,const R*cb,
  int K,const int*ip,const int*is,const R*p0,const R*p1,const R*n0,const R*n1, int Ks,const int*ik,const R*q0,const R*q1,const R*m0,const R*m1,
  int np,const int*pi,const R*pw,const R*t0,const R*t1, int nself,const int*sp,R sdist, R dt,int sub,R grav,R damp,R tb,R ts,R mub,R mus,R sigb,R sigs){
  R h=dt/sub,ih2=1/(h*h);R*xp=malloc(sizeof(R)*3*nv);R kd=exp(-damp*h);
  for(int s=0;s<sub;s++){R t=(s+1.)/sub;
    for(int i=0;i<nv;i++)if(im[i]>0){R*V=v+3*i;V[1]-=grav*h;R sp2=dot(V,V);if(sp2>9.){R f=3./sqrt(sp2);V[0]*=f;V[1]*=f;V[2]*=f;}for(int c=0;c<3;c++){V[c]*=kd;xp[3*i+c]=x[3*i+c];x[3*i+c]+=V[c]*h;}}else for(int c=0;c<3;c++)xp[3*i+c]=x[3*i+c];
    for(int k=0;k<np;k++){int i=pi[k];for(int c=0;c<3;c++){R g=t0[3*k+c]+(t1[3*k+c]-t0[3*k+c])*t;x[3*i+c]+=(g-x[3*i+c])*pw[k];}}
    // stretch and shear springs; order turns round each step so that errors do not drift one way
    for(int q=0;q<ne;q++){int k=(s&1)?ne-1-q:q;int a=e[2*k],b=e[2*k+1];R wa=im[a],wb=im[b],w=wa+wb;if(w<=0)continue;R d[3];for(int c=0;c<3;c++)d[c]=x[3*a+c]-x[3*b+c];R L=sqrt(dot(d,d))+1e-12,C=L-l[k];R al=ce[k]*ih2;if(al<0){if(C<0)continue;al=-al;}else if(C<0)al*=3.;R la=-C/(w+al)/L;for(int c=0;c<3;c++){x[3*a+c]+=wa*la*d[c];x[3*b+c]-=wb*la*d[c];}}
    // bending: a point against the middle of two opposite neighbours; keeps the sewn curve
    for(int q=0;q<nb;q++){int k=(s&1)?nb-1-q:q;int o=bi[3*k],a=bi[3*k+1],b=bi[3*k+2];R wo=im[o],wa=im[a],wb=im[b],w=wo+.25*(wa+wb);if(w<=0)continue;R d[3];for(int c=0;c<3;c++)d[c]=x[3*o+c]-.5*(x[3*a+c]+x[3*b+c]);R L=sqrt(dot(d,d));if(L<1e-9)continue;R C=L-b0[k];if(C<0)continue;R la=-C/(w+cb[k]*ih2)/L;for(int c=0;c<3;c++){R g=la*d[c];x[3*o+c]+=wo*g;x[3*a+c]-=.5*wa*g;x[3*b+c]-=.5*wb*g;}}
    // cloth on cloth
    if(s%2==1)for(int k=0;k<nself;k++){int a=sp[2*k],b=sp[2*k+1];R d[3];for(int c=0;c<3;c++)d[c]=x[3*a+c]-x[3*b+c];R L=sqrt(dot(d,d));if(L>=sdist||L<1e-9)continue;R w=im[a]+im[b];if(w<=0)continue;R f=(sdist-L)/L/w*.5;for(int c=0;c<3;c++){x[3*a+c]+=im[a]*f*d[c];x[3*b+c]-=im[b]*f*d[c];}}
    for(int i=0;i<nv;i++){if(im[i]<=0)continue;R*X=x+3*i,*Q=xp+3*i;
      if(Ks)solid(X,Q,ik+Ks*i,Ks,q0,q1,m0,m1,t,1./sub,ts,mus,.03,.6,sigs);
      solid(X,Q,is+K*i,K,p0,p1,n0,n1,t,1./sub,tb,mub,.02,.35,sigb);
      solid(X,Q,ip+K*i,K,p0,p1,n0,n1,t,1./sub,tb,mub,.09,1.,sigb);}
    for(int i=0;i<nv;i++)if(im[i]>0)for(int c=0;c<3;c++)v[3*i+c]=(x[3*i+c]-xp[3*i+c])/h;
  }
  free(xp);}
