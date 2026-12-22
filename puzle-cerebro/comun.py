import sys,ctypes as C,numpy as np
sys.path.insert(0,'/home/user/mranalyzer')
from scipy import ndimage as nd
from mranalyzer import parcelacion as P
L=C.CDLL('./barrido.so'); L.traspasar.restype=C.c_long
def ptr(a): return a.ctypes.data_as(C.c_void_p) if a is not None else None
NI,ND,CI,CD,TR,NU=69,70,71,72,73,69   # medio nucleo izq y der, cerebelo izq y der, tronco
def dirs(n=200):
    i=np.arange(n)+.5; z=1-2*i/n; t=np.pi*(1+5**.5)*i; r=np.sqrt(1-z*z)
    return np.ascontiguousarray(np.c_[r*np.cos(t),r*np.sin(t),z],np.float32)
D=dirs()
def borde(lab,p):
    c=nd.find_objects((lab==p).astype(np.uint8))[0]; m=np.pad(lab[c]==p,1); m&=~nd.binary_erosion(m); return np.argwhere(m[1:-1,1:-1,1:-1])+[s.start for s in c]
def barrer(lab,solido,p,ds=D,contar=False,peso=None):
    v=np.ascontiguousarray(borde(lab,p),np.int32); b=np.zeros((len(ds),256),np.int32); c=np.zeros(len(ds))
    L.barrer(ptr(lab),ptr(solido),ptr(peso),*map(C.c_long,lab.shape),ptr(v),C.c_long(len(v)),p,ptr(ds),C.c_long(len(ds)),int(contar),ptr(b),ptr(c)); return b,c
def traspasar(lab,sigue,p,d):
    v=np.ascontiguousarray(np.argwhere(lab==p),np.int32); d=np.ascontiguousarray(d,np.float32)
    return L.traspasar(ptr(lab),ptr(sigue),*map(C.c_long,lab.shape),ptr(v),C.c_long(len(v)),p,ptr(d))
def encogido(lab,vox):
    """voxeles de cada pieza a mas de tol (en voxeles) de su borde: obstaculo menos la tolerancia"""
    if vox<=0: return np.ones(lab.shape,np.uint8)
    s=np.zeros(lab.shape,np.uint8)
    for n,c in enumerate(nd.find_objects(lab),1):
        if c is None: continue
        s[c]|=(nd.distance_transform_edt(np.pad(lab[c]==n,1))[1:-1,1:-1,1:-1]>vox)
    return s
def choques(lab,tol,piezas):
    s=encogido(lab,tol); return {p:barrer(lab,s,p)[0]>0 for p in piezas}
def orden_desmontaje(B,base,piezas):
    """voraz y exacto: quitar una pieza nunca estorba a otra. base: nunca se quita. (orden, atascadas, libres del nucleo)"""
    quedan=set(piezas); orden=[]
    while True:
        m=np.zeros(256,bool); m[list(quedan|set(base))]=True
        sal=[p for p in sorted(quedan) if (~(B[p]&m).any(1)).any()]
        if not sal: break
        orden+=sal; quedan-=set(sal)
    return orden,sorted(quedan),[p for p in piezas if (~B[p][:,list(base)].any(1)).any()]
def cargar():
    z=np.load('etiquetas.npz'); seg,reg=z['seg'],z['reg']; c=nd.find_objects((seg>0).astype(np.uint8))[0]
    c=tuple(slice(max(s.start-4,0),s.stop+4) for s in c); return seg[c],P.mapa(reg)[c]
def suave_sub(lab,f=2,sigma=.7):
    """el reparto a 1/f mm: cada voxel fino, la etiqueta con mas peso tras difuminar (una sola particion)"""
    out=np.zeros([n*f for n in lab.shape],np.uint8); mejor=np.zeros(out.shape,np.float32)
    # fondo incluido: compite como una etiqueta mas
    for n in range(0,lab.max()+1):
        m=lab==n
        if not m.any(): continue
        c=nd.find_objects(m.astype(np.uint8))[0] if n else tuple(slice(0,s) for s in lab.shape)
        c=tuple(slice(max(s.start-3,0),min(s.stop+3,t)) for s,t in zip(c,lab.shape))
        g=nd.zoom(nd.gaussian_filter(m[c].astype(np.float32),sigma,mode='nearest'),f,order=1,grid_mode=True,mode='nearest')
        k=tuple(slice(s.start*f,s.stop*f) for s in c); g=g+(1e-6 if n else 0)
        q=g>mejor[k]; out[k][q]=n; mejor[k][q]=g[q]
    return out
