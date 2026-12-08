# Construye catalogo/paintit.json: todas las piezas y series de los INDICE_<año>.csv de E:\OBRA,
# con técnica (sacada de nombres y notas), color y adjetivos (sacados de los píxeles, cuando hay imagen).
import csv, json, re, sys, colorsys, hashlib
from PIL import Image, ImageFilter, ImageStat
sys.stdout.reconfigure(encoding='utf-8')
IND = json.load(open(sys.argv[1]))  # lista de rutas a INDICE csv
cat = json.load(open('catalogo/catalogo.json'))['piezas']
img_por_id = {p['id']: p['archivo'] for p in cat}
img_por_titulo = {p['titulo'].lower(): p['archivo'] for p in cat}

TEC = [  # (palabra clave en nombre/carpeta/notas, técnica)
 (r'óleo|oleo|oil|acrílico|acrilico|painting|pintura|tela|canvas', 'pintura'),
 (r'drawing|dibujo|lápiz|lapiz|gis|carbón|charcoal|pencil', 'dibujo'),
 (r'digital|procreate|concept art|digital painting|psd|tezos|nft|mint|rarible|hic ?et ?nunc|objkt', 'digital'),
 (r'photo|foto', 'fotografía'),
 (r'video|\.avi|\.mp4|3gp', 'video'),
 (r'collage', 'collage'),
 (r'html|swf|web|net art|gif', 'web'),
 (r'instalaci|latas|masking|cinta', 'instalación'),
 (r'\b3d\b|sketchup|blender|render', '3D'),
 (r'processing|código|code|p5', 'código'),
 (r'sonido|noise|ruido|audio|canci|paint it black|música|musica', 'sonido'),
 (r'performance|acción|accion|pizarr', 'acción'),
]

def tecnicas(txt):
    t = txt.lower(); out = [n for rx, n in TEC if re.search(rx, t)]
    return sorted(set(out)) or ['desconocida']

WEB = [(r,g,b) for r in range(0,256,51) for g in range(0,256,51) for b in range(0,256,51)]
def websafe(c):
    return min(WEB, key=lambda w: sum((a-b)**2 for a,b in zip(w,c)))
def hexc(c): return '%02X%02X%02X' % tuple(c)

def mirar(ruta):
    im = Image.open(ruta); im.seek(0); im = im.convert('RGB'); im.thumbnail((200,200))
    q = im.quantize(colors=5, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette(); cnt = sorted(q.getcolors(), reverse=True)
    dom = tuple(pal[cnt[0][1]*3: cnt[0][1]*3+3])
    st = ImageStat.Stat(im); r,g,b = [x/255 for x in st.mean]
    h, l, s = colorsys.rgb_to_hls(r,g,b)
    gris = im.convert('L'); con = ImageStat.Stat(gris).stddev[0]
    bord = ImageStat.Stat(gris.filter(ImageFilter.FIND_EDGES)).mean[0]
    sats = [colorsys.rgb_to_hls(*[v/255 for v in px])[2] for px in list(im.resize((40,40)).getdata())]
    sat = sum(sats)/len(sats)
    w, hh = Image.open(ruta).size
    calido = (r - b) > 0.04
    a = []
    a.append('dark' if l < 0.35 else 'bright' if l > 0.6 else 'grey-ish')
    a.append('warm' if calido else 'cold')
    a.append('loud' if sat > 0.45 else 'quiet' if sat < 0.2 else 'humming')
    a.append('nervous' if bord > 30 else 'calm' if bord < 12 else 'breathing')
    a.append('crowded' if con > 70 else 'empty' if con < 35 else 'half-full')
    a.append('vertical' if hh > w*1.15 else 'horizontal' if w > hh*1.15 else 'square-ish')
    # los absurdos, también salen de los píxeles
    if calido and sat > 0.45: a.append('hungry')
    if l < 0.35 and con < 50: a.append('sleepy')
    if not calido and sat > 0.4: a.append('electric')
    if l > 0.6 and sat < 0.2: a.append('smells like paper')
    if bord > 30 and con > 70: a.append('too much coffee')
    if l < 0.35 and calido: a.append('after midnight')
    if ruta.endswith('.gif'): a.append('moving')
    return hexc(websafe(dom)), a

piezas = []
for ruta in IND:
    for r in csv.DictReader(open(ruta, encoding='utf-8-sig')):
        if r['tipo'] not in ('pieza', 'serie'): continue
        num = r['numero'].strip(); nom = r['nombre_actual'].strip()
        if not nom: continue
        m = re.search(r'E:\\OBRA\\(\d{4})', r['carpeta_nueva'])
        anio = int(m.group(1)) if m else ((2000 + int(num[:2])) if re.match(r'^\d{6}', num) else None)
        txt = ' '.join([nom, r['nombres_anteriores'], r['carpeta_original'], r['notas'], r['tipo']])
        img = img_por_id.get(num) or img_por_titulo.get(nom.lower())
        p = {'id': num, 'titulo': nom, 'anio': anio, 'tipo': r['tipo'], 'tecnica': tecnicas(txt), 'imagen': img}
        if img:
            p['color'], p['adjetivos'] = mirar(img)
        else:
            p['color'], p['adjetivos'] = None, ['invisible']
        piezas.append(p)
# las imágenes del catálogo que no están en ningún índice también entran
ya = {p['imagen'] for p in piezas if p['imagen']}
for c in cat:
    if c['archivo'] not in ya:
        col, adj = mirar(c['archivo'])
        piezas.append({'id': c['id'], 'titulo': c['titulo'], 'anio': c['anio'], 'tipo': 'pieza', 'tecnica': ['desconocida'], 'imagen': c['archivo'], 'color': col, 'adjetivos': adj})
piezas.sort(key=lambda p: (p['anio'] or 0, p['id']))
json.dump({'nota': 'Generado por tools/construir_paintit.py desde los INDICE de E:\\OBRA. Color y adjetivos salen de los píxeles; "invisible" = sin imagen todavía.', 'piezas': piezas}, open('catalogo/paintit.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
from collections import Counter
print(len(piezas), 'piezas;', sum(1 for p in piezas if p['imagen']), 'con imagen')
print(Counter(p['anio'] for p in piezas))
print(Counter(t for p in piezas for t in p['tecnica']))
print(Counter(a for p in piezas for a in p['adjetivos']))
print(Counter(p['color'] for p in piezas if p['color']))
