from partes import *
f=np.load('final5.npy'); s=encogido(f,1.); R=range(1,69); ent=not (f==ND).any(); tot=[]
for N,r in (((NI,R),) if ent else ((NI,R[:34]),(ND,R[34:]))):
    B={p:barrer(f,s,p)[0]>0 for p in r}; todo=np.zeros(256,bool); todo[list(r)+[N]]=True
    # minimo de piezas que hay que quitar antes (por su mejor direccion, solo las directas)
    for p in r: tot.append((int((B[p]&todo)[:, :69].sum(1)[~B[p][:,N]].min()) if (~B[p][:,N]).any() else 99,p))
print('NUCLEO ENTERO' if ent else 'MITADES','salen directamente',sum(a==0 for a,_ in tot),'max que estorban',max(tot),'media',np.mean([a for a,_ in tot]).round(1))
