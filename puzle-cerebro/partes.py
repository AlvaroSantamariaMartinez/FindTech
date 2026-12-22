from comun import *
def bola(r): 
    n=int(np.ceil(r)); g=np.mgrid[-n:n+1,-n:n+1,-n:n+1]; return (g**2).sum(0)<=r*r
def abrir(m,r):
    e=nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1,1:-1]>r; return nd.distance_transform_edt(~e)<=r
def base(seg,ctx):
    izq=np.isin(seg,[2,4,5,10,11,12,13,17,18,26,28]); der=np.isin(seg,[41,43,44,49,50,51,52,53,54,58,60])
    lab=ctx.copy(); lab[izq]=NI; lab[der]=ND; lab[np.isin(seg,[7,8])]=CI; lab[np.isin(seg,[46,47])]=CD; lab[np.isin(seg,[16,15])]=TR
    x=np.arange(seg.shape[2])[None,None]
    mitad=np.average(np.broadcast_to(x,seg.shape)[izq|der]); q=seg==14
    lab[q&(x<mitad)]=NI; lab[q&(x>=mitad)]=ND          # indice x creciente = izquierda o derecha: se comprueba fuera
    # huecos encerrados: del vecino mas cercano
    h=nd.binary_fill_holes(lab>0)&(lab==0)
    if h.any(): i=nd.distance_transform_edt(lab==0,return_distances=False,return_indices=True); lab[h]=lab[tuple(i)][h]
    return lab
def una_pieza(lab,n_max=90):
    """los trozos sueltos de cada pieza pasan a la vecina que mas tocan"""
    cambiados=0
    for n in range(1,lab.max()+1):
        l,k=nd.label(lab==n)
        if k<2: continue
        t=np.bincount(l.ravel()); t[0]=0
        for j in range(1,k+1):
            if j==t.argmax(): continue
            m=l==j; c=nd.find_objects(m.astype(np.uint8))[0]; c=tuple(slice(max(s.start-1,0),s.stop+1) for s in c)
            v=lab[c][nd.binary_dilation(m[c])&~m[c]]; v=v[v>0]
            lab[c][m[c]]=np.bincount(v).argmax() if len(v) else 0; cambiados+=t[j]
    return cambiados
def variante_b(lab,grosor=2.,radio=5.):
    """nucleo: sustancia blanca a mas de grosor de la corteza, abierta con una bola de radio; lo demas, a su region"""
    o=lab.copy()
    for N,rg in ((NI,range(1,35)),(ND,range(35,69))):
        d=nd.distance_transform_edt(~np.isin(lab,list(rg))); K=abrir((lab==N)&(d>grosor),radio)
        l,k=nd.label(K); K=l==np.bincount(l.ravel())[1:].argmax()+1
        ex=~np.isin(lab,list(rg)); i=nd.distance_transform_edt(ex,return_distances=False,return_indices=True)
        q=(lab==N)&~K; o[q]=lab[tuple(i)][q]
    return o
