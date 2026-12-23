import os, json, cv2, numpy as np
from PIL import Image, ImageSequence
os.chdir('/home/claude/eluart.github.io')
o=json.load(open('obra.json'))
V=[x for x in o if any(i.lower().endswith(('.mp4','.webm','.mov','.gif')) for i in x['imagenes'])]
def frames(p,n=6):
    if p.lower().endswith('.gif'):
        im=Image.open(p); k=getattr(im,'n_frames',1)
        if k<2: return None
        out=[]
        for t in np.linspace(0,k-1,n).astype(int): im.seek(t); out.append(np.array(im.convert('RGB')))
        return out
    c=cv2.VideoCapture(p); k=int(c.get(cv2.CAP_PROP_FRAME_COUNT)); out=[]
    for t in np.linspace(0,max(k-2,0),n).astype(int):
        c.set(cv2.CAP_PROP_POS_FRAMES,t); ok,f=c.read()
        if ok: out.append(cv2.cvtColor(f,cv2.COLOR_BGR2RGB))
    return out
rows=[];ids=[]
for x in V:
    p=[i for i in x['imagenes'] if i.lower().endswith(('.mp4','.webm','.mov','.gif'))][0]
    fr=frames(os.path.join(x['carpeta'],p))
    if not fr: continue
    cells=[]
    for f in fr:
        h,w=f.shape[:2]; s=150/max(h,w); t=cv2.resize(f,(max(1,int(w*s)),max(1,int(h*s))))
        c=np.full((150,150,3),242,np.uint8); c[:t.shape[0],:t.shape[1]]=t; cells.append(np.pad(c,((2,2),(2,2),(0,0)),constant_values=255))
    while len(cells)<6: cells.append(np.full_like(cells[0],255))
    lab=np.full((16,len(cells)*154,3),255,np.uint8); cv2.putText(lab,f'{len(ids)} {x["titulo"][:60]}  {x.get("corriente")}',(2,12),cv2.FONT_HERSHEY_SIMPLEX,.4,(200,0,0),1)
    rows.append(np.vstack([lab,np.hstack(cells)])); ids.append(x['id'])
json.dump(ids,open('/tmp/px/vids.json','w'))
os.makedirs('/tmp/px/vs',exist_ok=True)
for i in range(0,len(rows),10):
    cv2.imwrite(f'/tmp/px/vs/{i//10:02d}.jpg',cv2.cvtColor(np.vstack(rows[i:i+10]),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,80])
print(len(ids))
