# Color mecánico v2: privilegia el color saturado.
# 1) Cada píxel se clasifica en una de las 13 familias.
# 2) Los píxeles con color pesan según su saturación × luz (lo vivo pesa más que lo sucio).
# 3) Si la imagen tiene color (≥ 10 % de píxeles cromáticos), solo se eligen familias cromáticas:
#    las que juntan ≥ 15 % del peso de color, máximo 3.
# 4) Si la imagen es prácticamente acromática, se eligen white / gray / black por superficie (≥ 10 %).
import colorsys
from PIL import Image, ImageSequence
NEUTROS={'white','gray','black'}
def familia(r,g,b):
    h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255); h*=360
    if v<0.2: return 'black',0
    if s<0.15: return ('white' if v>0.85 else ('black' if v<0.3 else 'gray')),0
    w=s*v
    if (h<40 or h>=330) and s<0.45 and v>0.7: return 'blush',w
    if h>=345 or h<12: return ('pink' if (s<0.5 and v>0.7) else 'red'),w
    if h<40: return 'orange',w
    if h<62: return 'yellow',w
    if h<85: return 'lemon-lime',w
    if h<160: return 'green',w
    if h<200: return 'cyan',w
    if h<255: return 'blue',w
    if h<310: return 'magenta',w
    return 'pink',w
def colores(path, umbral=0.15, maximo=3, min_cromatico=0.10, umbral_neutro=0.10):
    im=Image.open(path)
    frames=[f.convert('RGB') for f in ImageSequence.Iterator(im)][:20]
    area={}; peso={}; n=0
    for f in frames:
        for p in f.resize((100,100)).getdata():
            k,w=familia(*p); area[k]=area.get(k,0)+1; n+=1
            if k not in NEUTROS: peso[k]=peso.get(k,0)+w
    crom=sum(v for k,v in area.items() if k not in NEUTROS)/n
    if crom>=min_cromatico and peso:
        tot=sum(peso.values()); share={k:v/tot for k,v in peso.items()}
        el=[k for k,v in sorted(share.items(),key=lambda x:-x[1]) if v>=umbral][:maximo]
    else:
        share={k:v/n for k,v in area.items()}
        el=[k for k,v in sorted(share.items(),key=lambda x:-x[1]) if v>=umbral_neutro][:maximo]
    return el, {k:round(v*100) for k,v in sorted(share.items(),key=lambda x:-x[1])}
