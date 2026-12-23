"""Recorta del reparto final (final5.npy) lo que usa prueba.py, y las bases de las 4 piezas."""
import sys
from mallas import *
Q=[4,20,24,28]; f=np.load('final5.npy'); B=json.load(open('bases.json'))
c=nd.find_objects(np.isin(f,Q).astype(np.uint8))[0]; c=tuple(slice(max(s.start-70,0),s.stop+70) for s in c)
o=[p for p,_,_ in lista()][::-1]; sal=dict(orden=[p for p in o if p in Q],origen=[s.start for s in c],bases={str(p):B[str(p)] for p in Q},claves={str(p):P.REGIONES[p-1]['clave'] for p in Q},nombres={str(p):P.REGIONES[p-1].get('nombre') for p in Q})
np.savez_compressed(sys.argv[1]+'/datos.npz',f=f[c]); json.dump(sal,open(sys.argv[1]+'/datos.json','w'),indent=1,ensure_ascii=False); print(sal['orden'],sal['nombres'],f[c].shape)
