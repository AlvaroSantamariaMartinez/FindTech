from carvar import *; import pickle
f=np.load('final_sin_unir.npy'); a2=np.load('a2.npy'); st=np.ones((3,3,3)); dado=bor=0; mayor=[]
for n,N in ((0,NI),(1,ND)):
    cs=pickle.load(open(f'cf{n}.pkl','rb')); pos={c['p']:j for j,c in enumerate(cs)}; di={c['p']:D[c['i']] for c in cs}; pos[N]=99
    P_=np.full(256,-1); 
    for p,j in pos.items(): P_[p]=j
    l,k=nd.label(f==N); t=np.bincount(l.ravel()); t[0]=0; g=t.argmax(); cj=nd.find_objects(l)
    for j in np.argsort(-t)[1:]:
        if j==0 or t[j]==0: continue
        v=np.argwhere(l[cj[j-1]]==j)+[s.start for s in cj[j-1]]; c=tuple(slice(max(s.start-1,0),s.stop+1) for s in cj[j-1])
        ve=f[c][nd.binary_dilation(l[c]==j,st)&(l[c]!=j)]; ca=np.bincount(ve,minlength=256); ca[0]=ca[N]=0; ok=False
        for p in np.argsort(-ca):
            if ca[p]==0 or p not in di: break
            pts=(v[:,None,:]+.5+np.arange(.5,400,.7)[None,:,None]*di[p][::-1]).reshape(-1,3).astype(int)
            q=((pts>=0)&(pts<f.shape)).all(1); la=f[tuple(pts[q].T)]; prop=l[tuple(pts[q].T)]==j
            if not ((P_[la]>pos[p])&~prop).any(): f[tuple(v.T)]=p; dado+=t[j]/8; ok=True; break
        if not ok: f[tuple(v.T)]=0; bor+=t[j]/8; mayor.append(t[j]/8)
np.save('final2.npy',f); print('dados a vecinas mm3',dado,'borrados mm3',bor,'mayores',sorted(mayor)[-6:])
a=np.load('a1.npy'); w,vis=pesos(a,np.load('bc.npy')); V=np.kron(vis,np.ones((2,2,2),bool)) ; x=(a2>0)&(a2<69)
print('total borrado mm3',((a2>0)&(f==0)).sum()/8,'de ello en la cara visible %',100*((f==0)&V&(a2>0)).sum()/(V&(a2>0)).sum())
print('corteza visible que cambia %',100*((f!=a2)&x&V).sum()/(x&V).sum(),'escondida %',100*((f!=a2)&x&~V).sum()/(x&~V).sum())
vol=[(f==n).sum()/8000 for n in range(1,69)]; print('piezas <2 cm3',[(P.REGIONES[i]['clave'],round(v,2)) for i,v in enumerate(vol) if v<2],'mediana',np.median(vol),'max',max(vol))
c0=[(a2==n).sum()/8000 for n in range(1,69)]; print('corteza sola min/mediana',min(c0),np.median(c0))
