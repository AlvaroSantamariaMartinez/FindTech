from carvar import *; import pickle
a=np.load('a1.npy'); b=np.load('bc.npy'); w,vis=pesos(a,b); g=pickle.load(open('g.pkl','rb'))[1]
lado=int(sys.argv[1]); N,R=((NI,range(1,35)),(ND,range(35,69)))[lado]; G=g==lado+1
h=np.where(np.isin(b,list(R)+[N]),b,0).astype(np.uint8); i=nd.distance_transform_edt(h==0,return_distances=False,return_indices=True)
h=np.where(G,h[tuple(i)],0).astype(np.uint8)
t=time.time(); c,f=carvar(h,w,R,[N],log=False); pickle.dump((c,f),open(f'c{lado}.pkl','wb'))
x=G&(a<69); print('lado',lado,'piezas',len(c),'visible que cambia de la imagen %',100*(f[x&vis]!=a[x&vis]).mean(),'escondida %',100*(f[x&~vis]!=a[x&~vis]).mean(),'s',time.time()-t)
