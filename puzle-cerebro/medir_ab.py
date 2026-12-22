from partes import *; import time,json
seg,ctx=cargar(); lab=base(seg,ctx); print('forma',lab.shape,'x NI,ND',np.argwhere(lab==NI)[:,2].mean(),np.argwhere(lab==ND)[:,2].mean())
print('sueltos',una_pieza(lab)); np.save('a1.npy',lab); b=variante_b(lab); print('sueltos b',una_pieza(b)); np.save('b1.npy',b)
print('nucleo a,b cm3',[(x==n).sum()/1000 for x in (lab,b) for n in (NI,ND)])
R=list(range(1,69)); t=time.time()
import pickle
nom,l=(('a',lab),('b',b))[int(sys.argv[1])]; E=int(sys.argv[2]); f=suave_sub(l) if E==2 else l; np.save(nom+'2.npy',f) if E==2 else 0
for mm in map(float,sys.argv[3:]):
    B=choques(f,mm*E,R); pickle.dump(B,open(f'B_{nom}_{E}_{mm}.pkl','wb'))
    o,q,s=orden_desmontaje(B,[NI,ND],R); x=[orden_desmontaje(B,[N],r) for N,r in ((NI,R[:34]),(ND,R[34:]))]
    print(nom,'rejilla',1/E,'tol mm',mm,'| entero: entran',len(o),'libres del nucleo',len(s),'| mitades: entran',len(x[0][0])+len(x[1][0]),'libres',len(x[0][2])+len(x[1][2]),round(time.time()-t),'s',flush=True)
