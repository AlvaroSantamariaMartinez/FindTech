#include <stdint.h>
#include <stdlib.h>
#include <math.h>
/* lab: lo que queda (0 = vacio o ya quitado). Rejilla de rayos (u,v) de paso h con origen o (x,y,z), ejes e1,e2,d.
   En cada rayo, el corte t que menos cuesta: por debajo todo es de los demas y por encima todo es de p.
   T (si no es NULL): el corte de cada rayo (nt = p no se lleva nada). Devuelve el coste. */
double cortar(const uint8_t*lab,const float*w,long nz,long ny,long nx,int p,const float*o,const float*e1,const float*e2,const float*d,
              long nu,long nv,long nt,float h,float*T){
  double total=0;
  for(long iu=0;iu<nu;iu++)for(long iv=0;iv<nv;iv++){
    float x=o[0]+h*(iu*e1[0]+iv*e2[0]),y=o[1]+h*(iu*e1[1]+iv*e2[1]),z=o[2]+h*(iu*e1[2]+iv*e2[2]);
    float dx=h*d[0],dy=h*d[1],dz=h*d[2];
    /* c(m)=sum_{t<m} w[p] + sum_{t>=m} w[no p]; recorrido con acumulado relativo */
    float ac=0,mejor=0,otros=0; long mm=0; int hay=0;
    for(long t=0;t<nt;t++,x+=dx,y+=dy,z+=dz){ if(x<0||y<0||z<0||x>=nx||y>=ny||z>=nz)continue;
      long k=((long)z*ny+(long)y)*nx+(long)x; int l=lab[k]; if(!l)continue;
      if(l==p){ac+=w[k];hay=1;} else {ac-=w[k];otros+=w[k];}
      if(ac<=mejor-1e-6f){mejor=ac;mm=t+1;} }
    if(!hay){if(T)T[iu*nv+iv]=nt;continue;}
    total+=mejor+otros; if(T)T[iu*nv+iv]=mm; }
  return total*h*h*h; }
void todos(const uint8_t*lab,const float*w,long nz,long ny,long nx,int p,const float*o,const float*e1,const float*e2,const float*d,
           const int32_t*n,long nd,float h,double*c){
  #pragma omp parallel for schedule(dynamic)
  for(long i=0;i<nd;i++)c[i]=cortar(lab,w,nz,ny,nx,p,o+3*i,e1+3*i,e2+3*i,d+3*i,n[3*i],n[3*i+1],n[3*i+2],h,0); }
