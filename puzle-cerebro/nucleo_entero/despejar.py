from carvar import *; import pickle
L.despejar.restype=C.c_long
def despeja(f,sigue,p,d):
    v=np.ascontiguousarray(borde(f,p),np.int32); d=np.ascontiguousarray(d,np.float32); return L.despejar(ptr(f),ptr(sigue),*map(C.c_long,f.shape),ptr(v),C.c_long(len(v)),p,ptr(d))
def islas(f,minimo=24):
    b=0
    for n in range(1,74):
        if not (f==n).any(): continue
        c=nd.find_objects((f==n).astype(np.uint8))[0]; l,k=nd.label(f[c]==n)
        if k>1: t=np.bincount(l.ravel()); t[0]=0; m=(l>0)&(l!=t.argmax()); b+=m.sum(); f[c][m]=0
    return b/8
if __name__=='__main__':
    f=np.load(sys.argv[1]); f0=f.copy(); tot=0; res={}
    for n,N in ((0,NI),(1,ND)):
        cs=pickle.load(open(f'cf{n}.pkl','rb')); sig=np.zeros(256,np.uint8); sig[[c['p'] for c in cs]+[N]]=1
        for c in cs: sig[c['p']]=0; res[c['p']]=despeja(f,sig,c['p'],D[c['i']])/8
    # las piezas grandes: mitad izquierda, cerebelo y tronco
    g={1:list(range(1,69))+[NI],3:[CI],4:[CD],5:[TR]}; T_=np.zeros(256,np.uint8)
    for k,v in g.items(): T_[v]=k
    gg=T_[f]; sig=np.zeros(256,np.uint8); sig[1:6]=1
    for c in pickle.load(open('g.pkl','rb'))[0]: sig[c['p']]=0; res['g%d'%c['p']]=despeja(gg,sig,c['p'],D[c['i']])/8
    f[gg==0]=0; i=islas(f); q=(f0>0)&(f==0); w,vis=pesos(np.load('a1.npy'),np.load('bc.npy')); V=np.kron(vis,np.ones((2,2,2),bool))
    print('quitado cm3',q.sum()/8000,'% del total',100*q.sum()/(f0>0).sum(),'en cara visible %',100*(q&V).sum()/(V&(f0>0)).sum(),'islas mm3',i); print(sorted(res.items(),key=lambda x:-x[1])[:10])
    a2=np.load('a2.npy'); x=(a2>0)&(a2<69)&(f>0); print('visible que cambia de region %',100*((f!=a2)&x&V).sum()/(x&V).sum(),'escondida',100*((f!=a2)&x&~V).sum()/(x&~V).sum()); np.save(sys.argv[2],f)
