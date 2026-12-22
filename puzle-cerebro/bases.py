from despejar import *; import json
def columnas(f,p,abajo,d,h=.5):
    """rejilla (u,v,t) de paso h mm en los ejes de montaje de la pieza; f a 0,5 mm. sup = donde empieza la pieza sobre 'abajo'"""
    e1,e2=ejes(np.asarray(d,float)); b=(borde(f,p)[:,::-1]+.5)/2; q=np.c_[b@e1,b@e2,b@d]; m=q.min(0)-[1,1,7]; n=np.ceil((q.max(0)+1-m)/h).astype(int)
    g=np.indices(n).reshape(3,-1).T*h+m; x=((g@np.array([e1,e2,d]))*2).astype(int)[:,::-1]; ok=((x>=0)&(x<f.shape)).all(1)
    L_=np.zeros(len(g),np.uint8); L_[ok]=f[tuple(x[ok].T)]; L_=L_.reshape(n); P_=L_==p; A=np.isin(L_,abajo)
    # transicion abajo -> pieza en cada columna (se toleran 2 mm de hueco)
    t0=np.where(P_.any(2),P_.argmax(2),-1); T=np.full(t0.shape,np.nan); ab=np.zeros(t0.shape); ar=np.zeros(t0.shape)
    for i,j in np.argwhere(t0>0):
        k=t0[i,j]; bajo=A[i,j,:k][::-1]
        if not bajo[:3].any(): continue
        s=int(bajo.argmax()); r=bajo[s:]; ab[i,j]=(r.argmin() if not r.all() else len(r))*h; r=P_[i,j,k:]; ar[i,j]=(r.argmin() if not r.all() else len(r))*h; T[i,j]=k*h
    return dict(e1=e1,e2=e2,d=np.asarray(d,float),m=m,T=T,ab=ab,ar=ar,h=h)
def sitio(c,nucleo,hondo,ocupado=None):
    """mejor posicion de una base plana con esa huella (mascara): la que menos relieve tiene y cabe por los dos lados"""
    T=c['T']; ok=np.isfinite(T)&((~ocupado) if ocupado is not None else True); k=nucleo
    if any(a<b for a,b in zip(T.shape,k.shape)): return None
    lleno=nd.binary_erosion(ok,k); 
    if not lleno.any(): return None
    TT=np.where(np.isfinite(T),T,0); a=nd.maximum_filter(TT,footprint=k); b=nd.minimum_filter(TT,footprint=k); r=a-b; medio=(a+b)/2
    arriba=nd.minimum_filter(np.where(ok,TT+c['ar'],-99),footprint=k)-medio; abajo=medio-nd.maximum_filter(np.where(ok,TT-c['ab'],1e3),footprint=k)
    q=lleno&(arriba>=hondo+1.2)&(abajo>=hondo+.8)&(r<=RMAX)
    if not q.any(): return None
    i=np.argmin(np.where(q,r,1e3)); i=np.unravel_index(i,q.shape); return dict(ij=[int(x) for x in i],t=float(medio[i]),relieve=float(r[i]))
def disco(r,h=.5): n=int(np.ceil(r/h)); g=np.mgrid[-n:n+1,-n:n+1]*h; return (g**2).sum(0)<=r*r
def rect(a,b,ang,h=.5):
    n=int(np.ceil(np.hypot(a,b)/2/h)); g=np.mgrid[-n:n+1,-n:n+1]*h; c,s=np.cos(ang),np.sin(ang); x=g[0]*c+g[1]*s; y=-g[0]*s+g[1]*c; return (abs(x)<=a/2)&(abs(y)<=b/2)
RMAX=4.
IMANES=((5.,2.),(3.,2.))
def buscar(c,esc=1.,cuantos=1,texto=True,p=0):
    oc=np.zeros(c['T'].shape,bool); im=[]; tx=None
    def marca(k,ij):
        n=k.shape[0]//2; g=np.argwhere(k)-n+ij; oc[tuple(g.T)]=True
    for _ in range(cuantos):
        for D_,H_ in IMANES:
            k=disco((D_/2+1.1)/esc); s=sitio(c,k,(H_+.1)/esc,oc)
            if s: s.update(D=D_,H=H_); im.append(s); marca(k,s['ij']); break
    if texto:
        w=3.4*len(str(p))+.6
        for alto in (5.,4.):
            best=None
            for ang in np.arange(8)*np.pi/8:
                k=rect(w*alto/5/esc,(alto+.8)/esc,ang); s=sitio(c,k,.8/esc,oc)
                if s and (best is None or s['relieve']<best['relieve']): best={**s,'ang':float(ang),'alto':alto}; bk=k
            if best: tx=best; marca(bk,best['ij']); break
    return im,tx
def mejor(f,p,ab,d,esc,cuantos):
    cn=columnas(f,p,ab[:1],d); im,tx=buscar(cn,esc,cuantos,True,p)
    if im and tx: return cn,im,tx,ab[:1]
    ct=columnas(f,p,ab,d); i2,t2=buscar(ct,esc,cuantos,True,p); return (ct,i2,t2,ab) if (bool(i2),bool(t2))>(bool(im),bool(tx)) else (cn,im,tx,ab[:1])
def aplanar(f,c,s,k,p,abajo):
    """dentro de la huella, corte plano a la altura s['t']: encima, pieza; debajo, nucleo"""
    n=k.shape[0]//2; h=c['h']; u=(np.argwhere(k)-n+s['ij'])
    v=np.argwhere(np.ones([int(12)]*3)) # no usado
    e=np.array([c['e1'],c['e2'],c['d']]); cen=(np.array([s['ij'][0]*h,s['ij'][1]*h,s['t']])+c['m'])@e*2; R=int(2*(n*h+6)); 
    lo=np.maximum(cen[::-1].astype(int)-R,0); hi=np.minimum(cen[::-1].astype(int)+R,f.shape); g=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(lo,hi)],indexing='ij'),-1).reshape(-1,3)
    q=((g[:,::-1]+.5)/2)@e.T-c['m']; a=np.rint(q[:,0]/h).astype(int)-s['ij'][0]+n; b=np.rint(q[:,1]/h).astype(int)-s['ij'][1]+n; ok=(a>=0)&(b>=0)&(a<k.shape[0])&(b<k.shape[1]); ok[ok]=k[a[ok],b[ok]]
    ok&=abs(q[:,2]-s['t'])<=s['relieve']/2+1.5; g=g[ok]; t=q[ok,2]; la=f[tuple(g.T)]; en=(la==p)|np.isin(la,abajo)|(la==0)
    m=en&(t>=s['t']); f[tuple(g[m].T)]=p; m=en&(t<s['t'])&((la==p)|(la==0)); bj=la[np.isin(la,abajo)]; quien=int(np.bincount(bj).argmax()) if len(bj) else abajo[0]; f[tuple(g[m].T)]=quien; s['en']=quien
def lista():
    o=[]
    for n,N in ((0,NI),(1,ND)):
        cs=pickle.load(open(f'cf{n}.pkl','rb')); od=[c['p'] for c in cs]
        for j,c in enumerate(cs): o.append((c['p'],[N]+od[j+1:],D[c['i']].tolist()))
    return o
if __name__=='__main__':
    f=np.load('final3.npy'); sal={}; pocas=[]
    if len(sys.argv)>1:
        for e in (1.,.75,.6,.5):
            r=[mejor(f,p,ab,d,e,1)[1:3] for p,ab,d in lista()]; print('escala',e,'con iman 5x2',sum(bool(i) and i[0]['D']==5 for i,_ in r),'3x2',sum(bool(i) and i[0]['D']==3 for i,_ in r),'sin iman',sum(not i for i,_ in r),'con numero',sum(t is not None for _,t in r),flush=True)
        sys.exit()
    for p,ab,d in lista():
        v=(f==p).sum()/8000; c,im,tx,ab=mejor(f,p,ab,d,1.,2 if v>14 else 1)
        for s in im: aplanar(f,c,s,disco(s['D']/2+1.1),p,ab)
        if tx: aplanar(f,c,tx,rect((3.4*len(str(p))+.6)*tx['alto']/5,tx['alto']+.8,tx['ang']),p,ab)
        if not im or not tx: pocas.append((p,P.REGIONES[p-1]['clave'],round(v,1),len(im),tx is not None,int(np.isfinite(c['T']).sum()*.25)))
        sal[p]=dict(d=d,abajo=ab,im=im,tx=tx,m=c['m'].tolist(),e1=c['e1'].tolist(),e2=c['e2'].tolist())
    DG={c['p']:D[c['i']].tolist() for c in pickle.load(open('g.pkl','rb'))[0]}
    for cl,p,ab,d,k in (('mitades',NI,[ND],DG[1],4),('tronco-der',TR,[ND],DG[5],2),('tronco-izq',TR,[NI],DG[5],2),('cbd-tronco',CD,[TR],DG[4],2),('cbi-tronco',CI,[TR],DG[3],2),('cbi-cbd',CI,[CD],DG[3],1)):
        RMAX=9.; c=columnas(f,p,ab,d); im,_=buscar(c,1.,k,False); RMAX=4.
        for s in im: aplanar(f,c,s,disco(s['D']/2+1.1),p,ab)
        print(cl,'contacto mm2',int(np.isfinite(c['T']).sum()*.25),'imanes',[i['D'] for i in im]); sal[cl]=dict(p=p,d=d,abajo=ab,im=im,tx=None,m=c['m'].tolist(),e1=c['e1'].tolist(),e2=c['e2'].tolist())
    print('sin iman o sin numero (.., contacto mm2):',*pocas,sep='\n'); print('sobre el nucleo',sum(s['abajo']==[NI] or s['abajo']==[ND] for s in sal.values())); print('imanes',sum(len(s['im']) for s in sal.values()),[sum(i['D']==k for s in sal.values() for i in s['im']) for k in (5,3)],'relieve mediano',np.median([i['relieve'] for s in sal.values() for i in s['im']]))
    json.dump(sal,open('bases.json','w')); np.save('final4.npy',f); print('islas',islas(f))
