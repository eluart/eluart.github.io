# Color mecánico: cuenta píxeles por familia y elige hasta 3 que pasen el umbral.
import sys, json, colorsys
from PIL import Image, ImageSequence
ESP=['red','orange','yellow','lemon-lime','green','cyan','blue','magenta','pink','blush','white','gray','black']
def familia(r,g,b):
    h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255); h*=360
    if v<0.2: return 'black'
    if s<0.15: return 'white' if v>0.85 else ('black' if v<0.3 else 'gray')
    if (h<40 or h>=330) and s<0.45 and v>0.7: return 'blush'
    if h>=345 or h<12: return 'pink' if (s<0.5 and v>0.7) else 'red'
    if h<40: return 'orange'
    if h<62: return 'yellow'
    if h<85: return 'lemon-lime'
    if h<160: return 'green'
    if h<200: return 'cyan'
    if h<255: return 'blue'
    if h<310: return 'magenta'
    return 'pink'
def colores(path, umbral=0.10, maximo=3):
    im=Image.open(path)
    frames=[f.convert('RGB') for f in ImageSequence.Iterator(im)][:20]
    c={}; n=0
    for f in frames:
        for p in f.resize((100,100)).getdata():
            k=familia(*p); c[k]=c.get(k,0)+1; n+=1
    share={k:v/n for k,v in c.items()}
    elegidos=[k for k,v in sorted(share.items(),key=lambda x:-x[1]) if v>=umbral][:maximo]
    return elegidos, {k:round(v*100) for k,v in sorted(share.items(),key=lambda x:-x[1])}
if __name__=='__main__':
    d=json.load(open(sys.argv[1]))
    for o in d:
        el,sh=colores(o['carpeta']+'/'+o['imagenes'][0])
        print(f"{o['titulo'][:28]:28} actual={o['color']}  mecánico={el}  {sh}")
