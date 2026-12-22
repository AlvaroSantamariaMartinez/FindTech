from mallas import *; import manifold3d as M3, functools, time
def man(m): return M3.Manifold(M3.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
@functools.lru_cache(None)
def pieza(p): 
    m=trimesh.load(f'stl/{nombre(p)}.stl'); return man(m),m.bounds
PASOS=[0,.25,.5,1,1.5,2,3,4,6,8,11,15,20,27,36,50,70]
def prueba(a):
    movil,quedan,d=a; peor=(0,None,None); d=np.array(d)
    for q in movil:
        mq,bq=pieza(q)
        for r in quedan:
            mr,br=pieza(r)
            for s in PASOS:
                x=d*s
                if (bq[0]+x>br[1]).any() or (bq[1]+x<br[0]).any(): continue
                v=(mq.translate(x.tolist())^mr).volume()
                if v>peor[0]: peor=(v,s,r)
    return movil[0],peor
if __name__=='__main__':
    t=[]; o=lista()
    for p,ab,d in o: t.append(([p],ab,d))
    G={1:list(range(1,35))+[NI],2:list(range(35,69))+[ND],3:[CI],4:[CD],5:[TR]}; g=pickle.load(open('g.pkl','rb'))[0]; viv=[3,4,5,1,2]
    for c in g: viv.remove(c['p']); t.append((G[c['p']],sum((G[k] for k in viv),[]),D[c['i']].tolist()))
    z=time.time()
    with ProcessPoolExecutor(4) as ex: r=list(ex.map(prueba,t))
    v=np.array([x[1][0] for x in r]); json.dump([[int(a),float(b[0]),b[1],b[2]] for a,b in r],open('choque.json','w'))
    print('piezas',len(r),'choque max mm3',v.max().round(2),'sin choque (<0,1)',(v<.1).sum(),'<1 mm3',(v<1).sum(),'s',round(time.time()-z)); print([(nombre(a),round(b[0],1),b[1],nombre(b[2])) for a,b in sorted(r,key=lambda x:-x[1][0])[:12] if b[2]])
