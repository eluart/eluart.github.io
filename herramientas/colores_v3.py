# Color v3 (25/12/2026): el color tiene que DOMINAR la imagen, como la cualidad.
# REGLA APLICADA: si ≥ 6 % de la superficie tiene color, entran las familias cromáticas con ≥ 30 % del peso de color
# (saturación × luz), máximo 2; si no, blanco/gris/negro con ≥ 25 % de superficie, máximo 2. Antes: 15 % y hasta 3.
# Sin excepciones a mano (27/12/2026). Se mide la obra, no lo que tiene detrás: en Totems (170506) se midieron solo las seis piezas.
# (La función de abajo fue una prueba por superficie ponderada; dejaba todo gris y se descartó.)
# Se mide la superficie de cada familia (incluidos blanco, gris y negro). Lo cromático pesa
# un poco más según su saturación (hasta x1.5), para que un rojo vivo no pierda ante un gris sucio,
# pero ya no gana una mancha chica. Entra toda familia con ≥ 25 % de la superficie ponderada, máximo 2;
# si ninguna llega, entra la mayor. Videos y GIF: 12 cuadros repartidos en su duración.
import os, sys, json, cv2, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from colores import familia, NEUTROS
def cuadros(p, n=12):
    if p.lower().endswith(('.mp4', '.mov', '.webm')):
        c = cv2.VideoCapture(p); k = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); out = []
        for t in np.linspace(0, max(k - 2, 0), n).astype(int):
            c.set(cv2.CAP_PROP_POS_FRAMES, t); ok, f = c.read()
            if ok: out.append(Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))
        return out
    im = Image.open(p); k = getattr(im, 'n_frames', 1); out = []
    for t in np.linspace(0, k - 1, min(n, k)).astype(int): im.seek(t); out.append(im.convert('RGB'))
    return out
def colores(p, umbral=0.25, maximo=2):
    sup = {}; n = 0
    for f in cuadros(p):
        for px in f.resize((100, 100)).getdata():
            k, w = familia(*px); sup[k] = sup.get(k, 0) + (1 if k in NEUTROS else 1 + 0.5 * w); n += 1
    tot = sum(sup.values()); share = {k: v / tot for k, v in sup.items()}
    orden = sorted(share.items(), key=lambda x: -x[1])
    el = [k for k, v in orden if v >= umbral][:maximo] or [orden[0][0]]
    return el, {k: round(v * 100) for k, v in orden}
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
    o = json.load(open('obra.json')); res = {}
    for x in o:
        im = next((i for i in x['imagenes'] if i.lower().endswith(('.mp4', '.mov', '.webm', '.gif'))), x['imagenes'][0])
        try: res[x['id']] = colores(os.path.join(x['carpeta'], im))
        except Exception as e: print('error', x['id'], e)
    json.dump(res, open('/tmp/px/col3.json', 'w'))
