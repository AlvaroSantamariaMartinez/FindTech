#define PASO 0.9f
#include <stdint.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
/* lab[z,y,x] uint8 (0 vacio). Para la pieza p y cada direccion: que piezas (no quitadas) quedan en su camino recto
   hasta salir de la caja. solido: voxel que cuenta como choque (obstaculo encogido la tolerancia).
   bloq[ndir][256]: vóxeles distintos golpeados por pieza (si contar) o 0/1. peso por clase en coste[ndir]. */
void barrer(const uint8_t*lab,const uint8_t*solido,const float*peso,long nz,long ny,long nx,const int32_t*vox,long nv,int p,
            const float*dirs,long nd,int contar,int32_t*bloq,double*coste){
  long N=nz*ny*nx;
  #pragma omp parallel
  { int32_t*sello=contar?calloc(N,4):NULL;
    #pragma omp for schedule(dynamic)
    for(long d=0;d<nd;d++){ float dx=dirs[3*d],dy=dirs[3*d+1],dz=dirs[3*d+2]; int32_t*b=bloq+256*d; double c=0;
      for(long i=0;i<nv;i++){ float x=vox[3*i+2]+.5f,y=vox[3*i+1]+.5f,z=vox[3*i]+.5f; long ant=-1;
        for(;;){ x+=dx*PASO;y+=dy*PASO;z+=dz*PASO; if(x<0||y<0||z<0||x>=nx||y>=ny||z>=nz)break;
          long k=((long)z*ny+(long)y)*nx+(long)x; if(k==ant)continue; ant=k; int l=lab[k]; if(!l||l==p||!solido[k])continue;
          if(contar){ if(sello[k]==d+1)continue; sello[k]=d+1; b[l]++; if(peso)c+=peso[k]; } else b[l]=1; } }
      if(coste)coste[d]=c; }
    free(sello); } }
/* Lo mismo, pero traspasa a p lo que estorba (solo piezas con quitable[l]). Devuelve cuantos. */
long traspasar(uint8_t*lab,const uint8_t*sigue,long nz,long ny,long nx,const int32_t*vox,long nv,int p,const float*d){
  long n=0; for(long i=0;i<nv;i++){ float x=vox[3*i+2]+.5f,y=vox[3*i+1]+.5f,z=vox[3*i]+.5f;
    for(;;){ x+=d[0]*.5f;y+=d[1]*.5f;z+=d[2]*.5f; if(x<0||y<0||z<0||x>=nx||y>=ny||z>=nz)break;
      long k=((long)z*ny+(long)y)*nx+(long)x; int l=lab[k]; if(l&&l!=p&&sigue[l]){lab[k]=p;n++;} } } return n; }
/* borra (0) lo que queda puesto en el camino de p */
long despejar(uint8_t*lab,const uint8_t*sigue,long nz,long ny,long nx,const int32_t*vox,long nv,int p,const float*d){
  long n=0; for(long i=0;i<nv;i++){ float x=vox[3*i+2]+.5f,y=vox[3*i+1]+.5f,z=vox[3*i]+.5f;
    for(;;){ x+=d[0]*PASO;y+=d[1]*PASO;z+=d[2]*PASO; if(x<0||y<0||z<0||x>=nx||y>=ny||z>=nz)break;
      long k=((long)z*ny+(long)y)*nx+(long)x; int l=lab[k]; if(l&&l!=p&&sigue[l]){lab[k]=0;n++;} } } return n; }
