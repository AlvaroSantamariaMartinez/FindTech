from mallas import *
f=np.load('final5.npy'); r=json.load(open('mallas.json')); o={p:d for p,_,d in lista()}
v=np.array([x[2] for x in r if x[0]<69]); print('cm3 min/med/max',v.min(),np.median(v),v.max(),'<2',(v<2).sum())
# grosor: lo que se pierde al abrir con paredes de 0,8 y 1,2 mm
for e in (1.,.75,.5):
    q=[]
    for p in range(1,69):
        c=nd.find_objects((f==p).astype(np.uint8))[0]; m=np.pad(f[c]==p,3); R=.6/e*2; ed=nd.distance_transform_edt(m); a=nd.distance_transform_edt(~(ed>R))<=R; q.append(100*(m&~a).sum()/m.sum())
    print('escala',e,'% de volumen mas fino que 1,2 mm: mediana',np.median(q).round(1),'max',max(q).round(1))
# apoyo: superficie en voladizo >45 grados segun cual cara va abajo, y si el exterior toca soporte
res=[]
for p in range(1,69):
    m=trimesh.load(f'stl/{nombre(p)}.stl'); n=m.face_normals; A=m.area_faces; d=np.array(o[p]); w={}
    for k,s in (('contacto abajo',d),('contacto arriba',-d)):
        h=m.triangles_center@s; c=n@s; q=(c<-.707)&(h>h.min()+1); w[k]=A[q].sum()/100
    ex=np.abs(trimesh.proximity.signed_distance) if 0 else None; res.append(list(w.values()))
print('soportes cm2 por pieza (mediana) contacto abajo/arriba',np.median(res,0).round(1),'suma',np.sum(res,0).round())
# cara mas pesada: que empuje pide colgar
print('peso max g (PLA macizo 1,24)',v.max()*1.24)
# sujecion por forma: giro de 10 grados alrededor de su eje
import choque_stl as Q
l=lista(); ch=[]
for p,ab,d in l:
    mq,bq=Q.pieza(p); b=trimesh.load(f'stl/{nombre(p)}.stl'); cen=b.centroid; mx=0
    for g in (-10,10):
        T=trimesh.transformations.rotation_matrix(np.radians(g),d,cen); mm=mq.transform(T[:3]); s=0
        for a in ab:
            mr,br=Q.pieza(a)
            if (br[0]>bq[1]+5).any() or (br[1]<bq[0]-5).any(): continue
            s+=(mm^mr).volume()
        mx=max(mx,s) if g<0 else min(mx,s)
    ch.append(mx)
print('giro 10 grados: choque mm3 mediana',np.median(ch).round(),'piezas que giran sin chocar (<5 mm3)',[nombre(a[0]) for a,c in zip(l,ch) if c<5])
