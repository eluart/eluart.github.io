import os,sys,json,cv2,numpy as np
sys.path.insert(0,'herramientas'); import colores as C
from PIL import Image
o=json.load(open('obra.json'))
def frames(p,n=12):
    if p.lower().endswith('.gif'):
        im=Image.open(p);k=getattr(im,'n_frames',1);out=[]
        for t in np.linspace(0,k-1,min(n,k)).astype(int): im.seek(t); out.append(im.convert('RGB'))
        return out
    c=cv2.VideoCapture(p);k=int(c.get(cv2.CAP_PROP_FRAME_COUNT));out=[]
    for t in np.linspace(0,max(k-2,0),n).astype(int):
        c.set(cv2.CAP_PROP_POS_FRAMES,t);ok,f=c.read()
        if ok: out.append(Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)))
    return out
def col(fr,umbral=0.15,maximo=3,min_cromatico=0.10,umbral_neutro=0.10):
    area={};peso={};n=0
    for f in fr:
        for p in f.resize((100,100)).getdata():
            k,w=C.familia(*p);area[k]=area.get(k,0)+1;n+=1
            if k not in C.NEUTROS: peso[k]=peso.get(k,0)+w
    crom=sum(v for k,v in area.items() if k not in C.NEUTROS)/n
    if crom>=min_cromatico and peso:
        tot=sum(peso.values());sh={k:v/tot for k,v in peso.items()}
        return [k for k,v in sorted(sh.items(),key=lambda x:-x[1]) if v>=umbral][:maximo]
    sh={k:v/n for k,v in area.items()}
    return [k for k,v in sorted(sh.items(),key=lambda x:-x[1]) if v>=umbral_neutro][:maximo]
res={}
for x in o:
    v=[i for i in x['imagenes'] if i.lower().endswith(('.mp4','.mov','.webm','.gif'))]
    if not v: continue
    fr=frames(os.path.join(x['carpeta'],v[0]))
    if len(fr)<2: continue
    nuevo=col(fr)
    if set(nuevo)!=set(x.get('color') or []): res[x['id']]=(x['titulo'],x.get('color'),nuevo)
json.dump(res,open('/tmp/px/colv.json','w'),ensure_ascii=False)
for k,v in res.items(): print(k,v)
print(len(res))
