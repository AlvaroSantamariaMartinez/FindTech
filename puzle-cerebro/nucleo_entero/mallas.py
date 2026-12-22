"""STL del prototipo: cada pieza de la misma rejilla de 0,5 mm; cara de fuera, la de la imagen; caras de contacto, encogidas c mm"""
from bases import *; import trimesh; from trimesh import Trimesh; from skimage import measure; from mranalyzer import malla as MM
from concurrent.futures import ProcessPoolExecutor
CARA=.15   # mm que se quitan a cada cara de contacto (0,3 entre dos piezas)
HI=.1      # holgura del iman: radio y fondo
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}
def digitos(n,alto):
    """cajas (x,y,ancho,alto) de siete segmentos, trazo de 0,8 mm, centradas"""
    e=alto/5; a=1.7*e; w=.8; paso=3.4*e; s=str(n); o=[]
    for k,ch in enumerate(s):
        x0=(k-(len(s)-1)/2)*paso; A=alto/2-w/2; X=a/2-w/2*0
        G={'a':(0,A,a+w,w),'g':(0,0,a+w,w),'d':(0,-A,a+w,w),'b':(X,A/2,w,A+w),'c':(X,-A/2,w,A+w),'f':(-X,A/2,w,A+w),'e':(-X,-A/2,w,A+w)}
        o+=[(x0+G[q][0],G[q][1],G[q][2],G[q][3]) for q in SEG[ch]]
    return o
def marco(b,s):
    """de (u,v,t) centrado en la base plana a mm (x,y,z)"""
    M=np.eye(4); E=np.array([b['e1'],b['e2'],b['d']]).T; M[:3,:3]=E; M[:3,3]=E@(np.array([s['ij'][0]*.5,s['ij'][1]*.5,s['t']])+b['m']); return M
def suma(ms): return ms[0] if len(ms)==1 else trimesh.boolean.union(ms,engine='manifold')
def herramientas(p,B):
    """lo que se resta a la pieza p: sus alojamientos y numeros, y los de las que se apoyan en ella"""
    o=[]
    for cl,b in B.items():
        q=b.get('p') or int(cl)
        for s in b['im']+([b['tx']] if b['tx'] else []):
            if p not in (q,s['en']): continue
            arr=p==q; M=marco(b,s); c0=CARA*(1 if arr else -1)
            if 'D' in s:
                f=s['H']+HI; m=trimesh.creation.cylinder(s['D']/2+HI,f+1,sections=40); m.apply_translation([0,0,(c0+(f-1)/2) if arr else (c0-(f-1)/2)])
            else:
                g=.6; cs=[]
                for x,y,w,h in digitos(q,s['alto']):
                    k=trimesh.creation.box([w,h,g+1]); k.apply_translation([-x if arr else x,y,(c0+(g-1)/2) if arr else (c0-(g-1)/2)]); cs.append(k)
                m=suma(cs); m.apply_transform(trimesh.transformations.rotation_matrix(s['ang'],[0,0,1]))
            m.apply_transform(M); o.append(m)
    return o
def hacer(a):
    p,caja,sub,ext,hs,n=a   # sub: etiquetas en la caja; ext: campo de la superficie exterior
    e=nd.distance_transform_edt(sub==p)-nd.distance_transform_edt(sub!=p); e=np.where(e>0,e-.5,e+.5)   # + dentro, en voxeles
    otros=(sub!=p)&(sub>0); do=nd.distance_transform_edt(~otros)-.5; de=nd.distance_transform_edt(sub!=p)
    # contacto: distancia a las otras piezas; el campo de la pieza se encoge solo ahi
    e=nd.gaussian_filter(e.astype(np.float32),.6); cerca=np.clip(2.5-do,0,1); campo=np.minimum(e-cerca*CARA*2,np.where(do>6,99,np.maximum(ext,e-cerca*CARA*2)) if 0 else 99)
    v,c,_,_=measure.marching_cubes(np.pad(campo,1,constant_values=-3),0.); v=(v[:,::-1]-1+.5+np.array(caja)[::-1])/2
    m=Trimesh(v,c,process=True); 
    if m.volume<0: m.invert()
    cs=m.split(only_watertight=False); m=max(cs,key=lambda x:abs(x.volume)) if len(cs)>1 else m
    m=MM.decimar(m,n); est0=m.is_watertight; v0=m.volume; mal=''
    if hs:
        try: m=trimesh.boolean.difference([m]+hs,engine='manifold'); cs=m.split(only_watertight=True); m=max(cs,key=lambda x:x.volume)
        except Exception as x: mal=repr(x)
    m.export(f'stl/{nombre(p)}.stl'); return p,m.is_watertight,round(m.volume/1000,2),len(m.faces),m.extents.round(1).tolist(),mal
def nombre(p):
    return f"{p:02d}_{P.REGIONES[p-1]['clave']}" if p<69 else {69:'nucleo',70:'nucleo_der',71:'cerebelo_izq',72:'cerebelo_der',73:'tronco'}[p]
if __name__=='__main__':
    import os,shutil; shutil.rmtree('stl',ignore_errors=True); os.makedirs('stl'); f=np.load('final5.npy'); B=json.load(open('bases.json')); tr=[]
    for p,c in enumerate(nd.find_objects(f),1):
        if c is None: continue
        c=tuple(slice(max(s.start-8,0),min(s.stop+8,n)) for s,n in zip(c,f.shape)); tr.append((p,[s.start for s in c],f[c].copy(),None,herramientas(p,B),(300000 if p==69 else 150000) if p>68 else 40000))
    with ProcessPoolExecutor(4) as ex: r=list(ex.map(hacer,sorted(tr,key=lambda x:-x[2].size)))
    json.dump(r,open('mallas.json','w'),default=float); print('estancas',sum(x[1] for x in r),'de',len(r),'errores',[x for x in r if x[5] or not x[1]],'caras',sum(x[3] for x in r))
    for x in r[:5]: print(nombre(x[0]),x[1:5])
    print('mayor medida',max(max(x[4]) for x in r),'cm3 total',sum(x[2] for x in r))
