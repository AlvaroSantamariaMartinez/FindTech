from mallas import *; import itertools
f=np.load('final5.npy'); B=json.load(open('bases.json')); O=lista(); n=74
A=np.zeros((n,n))
for ax in range(3):
    a=np.moveaxis(f,ax,0); x,y=a[:-1].ravel(),a[1:].ravel(); k=(x!=y)&(x>0)&(y>0); np.add.at(A,(x[k],y[k]),.25/1.5)
A=A+A.T; np.save('contacto.npy',A)
hc=nd.distance_transform_edt(f>0)/2  # profundidad
S=np.zeros((n,n)) # contacto a >4 mm de la superficie, cortical profundo
for ax in range(3):
    a=np.moveaxis(f,ax,0); h=np.moveaxis(hc,ax,0)[:-1].ravel(); x,y=a[:-1].ravel(),a[1:].ravel(); k=(x!=y)&(x>0)&(y>0)&(h>5); np.add.at(S,(x[k],y[k]),.25/1.5)
S+=S.T
fino={}
for p in range(1,69):
    c=nd.find_objects((f==p).astype(np.uint8))[0]; m=np.pad(f[c]==p,3); r=nd.distance_transform_edt(m)>1.2; ab=nd.distance_transform_edt(~r)<=1.2; fino[p]=(m&~ab).sum()/m.sum()*100
I={}
for p,ab,d in O:
    b=B[str(p)]; I[p]=dict(im=[(s['D'],s['en']) for s in b['im']],tx=b['tx'] and b['tx']['en'],d=np.round(d,2),ab=set(ab),vol=(f==p).sum()/8000,fino=fino[p]); print(p,P.REGIONES[p-1]['clave'][4:],I[p]['im'],'tx',I[p]['tx'],'d',list(I[p]['d']),'v%.1f fino%.1f nucleo%.0f'%(I[p]['vol'],fino[p],A[p,69]))
R=[]
for lado in (range(1,35),range(35,69)):
  for q in itertools.combinations(lado,4):
    s=set(q)|{69}
    if not all(I[p]['im'] and all(e in s for _,e in I[p]['im']) for p in q): continue
    ad=[(a,b) for a,b in itertools.combinations(q,2) if A[a,b]>80]
    if len(ad)<3: continue
    con={q[0]}
    for _ in q: con|={b for a in con for x in ad if a in x for b in x}
    if len(con)<4: continue
    if len({D_ for p in q for D_,_ in I[p]['im']})<2: continue
    if len({5.,3.}&{D_ for p in q for D_,e in I[p]['im']})<2: continue
    R.append((round(sum(A[a,b] for a,b in ad)),len(ad),round(min(float(I[p]['d'][2]) for p in q),2),round(sum(I[p]['vol'] for p in q)),round(max(I[p]['fino'] for p in q),1),sum(e!=69 for p in q for _,e in I[p]['im']),sum(I[p]['tx'] in s for p in q),q))
R.sort(reverse=True); print(len(R),'contacto, parejas, z minima, cm3, fino, imanes en vecina, numeros con sitio'); print('--cuelgan')
for r in [r for r in R if r[2]<-.5][:30]: print(r,[P.REGIONES[p-1]['clave'][7:] for p in r[-1]])
