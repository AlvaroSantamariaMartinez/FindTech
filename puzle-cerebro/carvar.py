from partes import *; import time
K=C.CDLL('./corte.so'); K.cortar.restype=C.c_double; H=1.
def ejes(d):
    a=np.eye(3)[np.abs(d).argmin()]; e=np.cross(d,a); e/=np.linalg.norm(e); return e,np.cross(d,e)
E1=np.array([ejes(d)[0] for d in D],np.float32); E2=np.array([ejes(d)[1] for d in D],np.float32)
def marcos(lab,p,idx=None):
    b=borde(lab,p)[:,::-1]+.5; al=np.argwhere(lab[::4,::4,::4]>0)[:,::-1]*4.
    idx=range(len(D)) if idx is None else idx; O=[];N=[]
    for i in idx:
        q=np.c_[b@E1[i],b@E2[i]]; t=al@D[i]; m=np.r_[q.min(0)-3,t.min()-8]; M=np.r_[q.max(0)+3,t.max()+8]
        O.append(m[0]*E1[i]+m[1]*E2[i]+m[2]*D[i]); N.append(np.ceil((M-m)/H).astype(int)+1)
    return np.ascontiguousarray(O,np.float32),np.ascontiguousarray(N,np.int32)
def costes(lab,w,p):
    O,N=marcos(lab,p); c=np.zeros(len(D)); K.todos(ptr(lab),ptr(w),*map(C.c_long,lab.shape),p,ptr(O),ptr(E1),ptr(E2),ptr(D),ptr(N),C.c_long(len(D)),C.c_float(H),ptr(c)); return c
def corte(lab,w,p,i,mediana=5,sigma=1.):
    O,N=marcos(lab,p,[i]); T=np.zeros((N[0,0],N[0,1]),np.float32)
    K.cortar(ptr(lab),ptr(w),*map(C.c_long,lab.shape),p,ptr(O),ptr(E1[i:i+1].copy()),ptr(E2[i:i+1].copy()),ptr(D[i:i+1].copy()),*map(C.c_long,N[0]),C.c_float(H),ptr(T))
    nt=float(N[0,2]); T=nd.median_filter(T,mediana,mode='constant',cval=nt)
    pie=T<nt-.5; pie=nd.binary_opening(pie)
    # altura suave dentro de la huella
    g=nd.gaussian_filter(np.where(pie,T,0),sigma); n=nd.gaussian_filter(pie.astype(np.float32),sigma); T=np.where(pie,g/np.maximum(n,1e-6),1e4)
    return dict(p=p,i=i,o=O[0],T=T.astype(np.float32),pie=pie)
def aplicar(q,c,f=1):
    """mascara: puntos de q (indices z,y,x de la rejilla 1/f) por encima del corte"""
    x=((q[:,::-1]+.5)/f-c['o']).astype(np.float32); i=c['i']; u=x@E1[i]/H; v=x@E2[i]/H; t=x@D[i]/H
    a,b=np.rint(u).astype(int),np.rint(v).astype(int); s=c['T'].shape; ok=(a>=0)&(b>=0)&(a<s[0])&(b<s[1]); r=np.zeros(len(q),bool)
    r[ok]=(t[ok]>=c['T'][a[ok],b[ok]]-.5)&~(c['no'][a[ok],b[ok]] if 'no' in c else False); return r
def pix(q,c,f=1):
    x=((q[:,::-1]+.5)/f-c['o']).astype(np.float32); i=c['i']; return np.rint(x@E1[i]/H).astype(int),np.rint(x@E2[i]/H).astype(int)
def sacar(q,c,f,ap,mota=8.):
    """(mascara de lo que se lleva la pieza, en un trozo; mascara de motas que se borran). Un trozo suelto solo estorba si
    queda por encima del trozo principal en su mismo rayo: entonces la pieza cede ese rayo. Los demas se quedan donde estan."""
    s=c['pie'].shape; c['no']=np.zeros(s,bool); borrar=np.zeros(len(q),bool)
    for vuelta in range(15):
        m=ap(q,c,f)&~borrar; i=np.flatnonzero(m)
        if not len(i): return m,borrar
        k=q[i]; o=k.min(0); M=np.zeros(k.max(0)-o+1,np.uint8); M[tuple((k-o).T)]=1; l,n=nd.label(M)
        if n==1: return m,borrar
        L_=l[tuple((k-o).T)]; tam=np.bincount(L_)/f**3; g=tam[1:].argmax()+1; pr=L_==g
        u,v=pix(k,c,f); u=np.clip(u,0,s[0]-1); v=np.clip(v,0,s[1]-1); r=u*s[1]+v; t=((k[:,::-1]+.5)/f)@D[c['i']]
        tm=np.full(s[0]*s[1],np.inf); np.minimum.at(tm,r[pr],t[pr]); enc=~pr&(t>tm[r]-1)
        com=np.zeros(n+1,bool); com[np.unique(L_[enc])]=True; chica=com&(tam<=mota); gr=com&~chica
        borrar[i[chica[L_]]]=True
        if not gr.any(): m[i[~pr]]=False; return m,borrar
        w=enc&gr[L_]; c['no'][u[w],v[w]]=True
    m[i[~pr]]=False; print('sin cerrar',c['p'],int((~pr).sum()/f**3)); return m,borrar
def carvar(lab,w,piezas,base,log=False,filtro=None):
    lab=lab.copy(); final=np.zeros_like(lab); quedan=[p for p in piezas if (lab==p).any()]; ca={p:costes(lab,w,p) for p in quedan}; cortes=[]
    while quedan:
        if filtro:
            p=quedan[0]; ca[p]=np.where(filtro[p](D),ca[p],1e9)
        else: p=min(quedan,key=lambda p:ca[p].min())
        i=int(ca[p].argmin()); c=corte(lab,w,p,i); q=np.argwhere(lab>0); m,bo=sacar(q,c,1,aplicar); k=q[m]; lab[tuple(q[bo].T)]=0
        if not len(k): print('SIN VOXELES',p); quedan.remove(p); continue
        k=tuple(k.T); c.update(coste=float(ca[p].min()),vol=len(k[0])); final[k]=p; lab[k]=0; quedan.remove(p); cortes.append(c)
        # una pieza que queda en trozos: los pequenos, a la vecina
        una_pieza(lab); quedan=[r for r in quedan if (lab==r).any()]
        for r in quedan: ca[r]=costes(lab,w,r)
        if log: print(p,np.round(D[i],2),'coste',round(c['coste']),'vol',c['vol'],'quedan',len(quedan),flush=True)
    m=(final==0)&(lab>0); final[m]=lab[m]; return cortes,final
def pesos(a,b):
    """visible 30, corteza escondida 2, interior de las piezas .3, nucleo .5"""
    B=np.pad(a>0,12); fuera=~(nd.distance_transform_edt(nd.distance_transform_edt(~B)<=6)>6)  # aire tras cerrar surcos de < 12 mm
    vis=(nd.distance_transform_edt(~fuera)<=1.8)[12:-12,12:-12,12:-12]&(a>0)
    w=np.full(a.shape,.3,np.float32); w[(a<69)&(a>0)]=2; w[(b>=69)]=.5; w[vis]=30; return w,vis
