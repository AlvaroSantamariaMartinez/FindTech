"""Pasa el resultado de `grupos.py e` (núcleo entero) a los nombres que esperan los demás guiones."""
import pickle, numpy as np
c,f=pickle.load(open('../entero.pkl','rb')); g=pickle.load(open('../g.pkl','rb'))
pickle.dump((c,f),open('c0.pkl','wb')); pickle.dump([],open('cf1.pkl','wb'))
pickle.dump(([x for x in g[0] if x['p']!=1],g[1]),open('g.pkl','wb'))
x=np.load('../g2.npy'); x[x==2]=1; np.save('g2.npy',x); np.save('f1.npy',np.zeros_like(x))
