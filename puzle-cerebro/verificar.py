from partes import *; import pickle,time
f=np.load(sys.argv[1]); t=time.time(); R=list(range(1,69)); print({n:round(float((f==n).sum()/8000),1) for n in (69,70,71,72,73)}, 'menor',min((f==n).sum()/8000 for n in R))
for mm in map(float,sys.argv[2:]):
    s=encogido(f,mm*2); e=0;out=[];falta=[]
    for N,r in ((NI,R[:34]),(ND,R[34:])):
        B={p:barrer(f,s,p)[0]>0 for p in r}; o,q,_=orden_desmontaje(B,[N],r); e+=len(o); falta+=q
    print('tol',mm,'entran',e,'faltan',[P.REGIONES[p-1]['clave'] for p in falta],round(time.time()-t),flush=True)
