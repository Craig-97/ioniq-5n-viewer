// texel -> triangle and barycentric weights, for baking. gcc -O3 -shared -fPIC -o raster.so raster.c
#include <math.h>
void raster(int nt,const double*uv,int w,int h,int*id,float*bc){   // uv: nt*3*2 in texels (x right, y down)
  for(int i=0;i<w*h;i++)id[i]=-1;
  for(int t=0;t<nt;t++){const double*p=uv+6*t;double ax=p[0],ay=p[1],bx=p[2],by=p[3],cx=p[4],cy=p[5],D=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay);if(fabs(D)<1e-12)continue;
    int x0=floor(fmin(ax,fmin(bx,cx))-.5),x1=ceil(fmax(ax,fmax(bx,cx))+.5),y0=floor(fmin(ay,fmin(by,cy))-.5),y1=ceil(fmax(ay,fmax(by,cy))+.5);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>w-1)x1=w-1;if(y1>h-1)y1=h-1;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){double px=x+.5,py=y+.5,b=((px-ax)*(cy-ay)-(cx-ax)*(py-ay))/D,c=((bx-ax)*(py-ay)-(px-ax)*(by-ay))/D,a=1-b-c;if(a<-1e-6||b<-1e-6||c<-1e-6)continue;int i=y*w+x;id[i]=t;bc[3*i]=a;bc[3*i+1]=b;bc[3*i+2]=c;}}
}
