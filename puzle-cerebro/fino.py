from carvar import *; import pickle,json
F=2; t0=time.time(); a2=np.load('a2.npy') ; LADO=sys.argv[1]
def aplicar_s(q,c,f=F):
    x=((q[:,::-1]+.5)/F-c['o']).astype(np.float32); i=c['i']; u=x@E1[i]/H; v=x@E2[i]/H; t=x@D[i]/H
    pf=c['pie'].astype(np.float32); pie=nd.map_coordinates(nd.gaussian_filter(pf,.7),[u,v],order=1,cval=0)>.5
    a,b=np.rint(u).astype(int),np.rint(v).astype(int); no=c.get('no')
    if no is not None: ok=(a>=0)&(b>=0)&(a<pf.shape[0])&(b<pf.shape[1]); pie&=ok; pie[ok]&=~no[a[ok],b[ok]]
    T=np.where(c['pie'],c['T'],0); m=nd.gaussian_filter(pf,1.); Te=np.where(c['pie'],T,nd.gaussian_filter(T,1.)/np.maximum(m,1e-3))
    pie[pie]=t[pie]>=nd.map_coordinates(Te,[u[pie],v[pie]],order=1,mode='nearest')-.5; return pie
def fuera_no(q,c,no):
    u,v=pix(q,c,F); ok=(u>=0)&(v>=0)&(u<no.shape[0])&(v<no.shape[1]); r=np.zeros(len(q),bool); r[ok]=no[u[ok],v[ok]]; return r
def pasada(viva,cortes,final,resto):
    q=np.argwhere(viva); bt=0
    for c in cortes: no0=c.get('no'); m,bo=sacar(q,c,F,lambda q,c,f:aplicar_s(q,c)&~(fuera_no(q,c,no0) if no0 is not None else False)); final[tuple(q[m].T)]=c['p']; q=q[~m&~bo]; bt+=bo.sum()/8
    final[tuple(q.T)]=resto; print('motas borradas mm3',bt)
if LADO=='g':
    g=np.zeros_like(a2); pasada(a2>0,pickle.load(open('g.pkl','rb'))[0],g,2); print('g',np.bincount(g.ravel())/8000); np.save('g2.npy',g)
elif LADO in '01':
    n=int(LADO); g=np.load('g2.npy')==n+1; k=nd.find_objects(g.astype(np.uint8))[0]; f=np.zeros_like(a2); cs=pickle.load(open(f'c{n}.pkl','rb'))[0]; pasada(g,cs,f,(NI,ND)[n]); np.save(f'f{n}.npy',f)
    pickle.dump(cs,open(f'cf{n}.pkl','wb'))
else:
    g=np.load('g2.npy'); final=np.load('f0.npy')+np.load('f1.npy')
    for k,n in ((3,CI),(4,CD),(5,TR)): final[g==k]=n
    np.save('final_sin_unir.npy',final); tr=[]
    for n in range(1,74):
        l,k=nd.label(final==n); t=np.sort(np.bincount(l.ravel())[1:])[:-1]
        if len(t): tr.append((n,len(t),float(t.sum()/8)))
    print('trozos sueltos (pieza, cuantos, mm3)',tr)
print('s',round(time.time()-t0))
