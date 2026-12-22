from mallas import *; import pyvista as pv; pv.OFF_SCREEN=True
from PIL import Image,ImageDraw,ImageFont
O={p:np.array(d) for p,_,d in lista()}; col={p:P.REGIONES[p-1]['color'] for p in range(1,69)}|{69:'#f3e6d2',70:'#dbe6f3',71:'#c98a5c',72:'#5c9bc9',73:'#b08a6a'}
M={p:pv.read(f'stl/{nombre(p)}.stl').compute_normals(split_vertices=True,feature_angle=40) for p in range(1,74)}
c=np.mean([M[69].center,M[70].center],0)
def foto(fn,des,ps,cam,w=1500,h=1100,zoom=1.25):
    pl=pv.Plotter(off_screen=True,window_size=(w,h)); pl.set_background('white')
    for p in ps: pl.add_mesh(M[p].translate(des(p),inplace=False),color=col[p],smooth_shading=True,specular=.15,ambient=.18)
    pl.camera_position=[tuple(np.array(cam)*500),(0,0,0),(0,0,1)]; pl.camera.focal_point=c; pl.camera.position=c+np.array(cam)*500; pl.reset_camera(); pl.enable_anti_aliasing('ssaa'); pl.camera.zoom(zoom); pl.screenshot(fn); pl.close()
T=range(1,74); cero=lambda p:(0,0,0)
def exp(p):
    x=np.zeros(3); 
    if p<69: x=x+O[p]*38
    if p<35 or p==69: x=x+[-62,0,0]
    if 34<p<69 or p==70: x=x+[62,0,0]
    if p==71: x=x+[-32,-45,-62]
    if p==72: x=x+[32,-45,-62]
    if p==73: x=x+[0,0,-48]
    return tuple(x)
foto('m1.png',cero,T,(-1,.55,.35)); foto('m2.png',cero,T,(.75,-.95,.3)); foto('m3.png',cero,T,(0,.15,1.)) 
foto('m4.png',cero,[69]+list(range(1,35)),(1,.15,.1))
foto('e1.png',exp,T,(-.35,1,.45),2400,1500,1.3); foto('e2.png',exp,T,(-.5,-1,.35),2400,1500,1.3)
foto('n1.png',cero,[69,70,71,72,73],(-1,.55,.35)); foto('n2.png',cero,[69],(-1,.25,.35)); 
B=json.load(open('bases.json'))
def cerca(fn,p,arr):
    b=B[str(p)]; q=marco(b,b['tx']); a=b['tx']['ang']; pl=pv.Plotter(off_screen=True,window_size=(900,700)); pl.set_background('white'); k=p if arr else b['tx']['en']
    pl.add_mesh(M[k],color=col[k],ambient=.15); z=q[:3,2]*(-1 if arr else 1); up=q[:3,:3]@np.array([-np.sin(a),np.cos(a),0]); pl.camera_position=[tuple(q[:3,3]+z*60),tuple(q[:3,3]),tuple(up)]; pl.enable_parallel_projection(); pl.camera.parallel_scale=9; pl.camera.clipping_range=(40,140); pl.screenshot(fn); pl.close()
cerca('p1.png',28,True); cerca('p2.png',28,False)
def cab(im,txt):
    from PIL import ImageOps
    b=ImageOps.invert(im).getbbox(); im=im.crop(b); q=Image.new('RGB',(im.width+80,im.height+120),'white'); q.paste(im,(40,90)); im=q
    d=ImageDraw.Draw(im); d.text((24,18),txt,fill='black',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',34)); return im
def hoja(fs,n,fn):
    ims=[cab(Image.open(f).convert('RGB'),t) for f,t in fs]; w=max(x.width for x in ims); h=max(x.height for x in ims); s=Image.new('RGB',(w*n,h*((len(ims)+n-1)//n)),'white')
    for i,x in enumerate(ims): s.paste(x,((i%n)*w,(i//n)*h))
    s.thumbnail((2400,2400)); s.save(fn,quality=88)
hoja([('m1.png','Montado, por la izquierda'),('m2.png','Montado, por detrás'),('m4.png','Mitad izquierda, cara de dentro'),('n1.png','Núcleo, cerebelo y tronco')],2,'montaje.jpg'); hoja([('e1.png','Despiezado, por delante'),('e2.png','Despiezado, por detrás')],1,'despiece.jpg'); hoja([('n2.png','Mitad izquierda del núcleo: bases con número e imán'),('p1.png','Pieza 28, por dentro'),('p2.png','Su sitio en el núcleo')],3,'bases.jpg')
