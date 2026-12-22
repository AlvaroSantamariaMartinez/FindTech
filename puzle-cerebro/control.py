from choque_stl import *
o=lista()[::4]
print('volumen de manifold vs stl',[(round(pieza(p)[0].volume()/1000,2),str(pieza(p)[0].status())) for p,_,_ in o[:3]])
for nom,fd in (('hacia dentro',lambda d:[-x for x in d]),('de lado',lambda d:ejes(np.array(d))[0].tolist())):
    r=[prueba(([p],ab,fd(d))) for p,ab,d in o]; print(nom,'chocan',sum(x[1][0]>1 for x in r),'de',len(r),'mediana mm3',np.median([x[1][0] for x in r]).round(1))
