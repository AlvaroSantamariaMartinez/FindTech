from carvar import *; import pickle
a=np.load('a1.npy'); b=np.load('bc.npy'); w,vis=pesos(a,b); g=np.zeros_like(b)
g[((b>0)&(b<35))|(b==NI)]=1; g[((b>34)&(b<69))|(b==ND)]=2; g[b==CI]=3; g[b==CD]=4; g[b==TR]=5
t=time.time(); 
if sys.argv[1]=='g':
    c,f=carvar(g,w,[3,4,5,1],[2],log=True,filtro={3:lambda D:(D[:,1]<-.3)&(D[:,2]<.1),4:lambda D:(D[:,1]<-.3)&(D[:,2]<.1),5:lambda D:D[:,2]<-.8,1:lambda D:D[:,0]<-.9}); una_pieza(f); pickle.dump((c,f),open('g.pkl','wb')); print('visible que cambia %',100*(f[vis]!=g[vis]).mean(),'escondido %',100*(f[(g>0)&~vis]!=g[(g>0)&~vis]).mean(),time.time()-t)
else:
    h=np.where(np.isin(b,[CI,CD,TR]),0,b).astype(np.uint8); c,f=carvar(h,w,range(1,69),[NI,ND],log=False); pickle.dump((c,f),open('entero.pkl','wb'))
    x=(h>0)&(a<69); print('ENTERO visible %',100*(f[x&vis]!=h[x&vis]).mean(),'escondida %',100*(f[x&~vis]!=h[x&~vis]).mean(),time.time()-t)
