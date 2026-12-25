# Mide destellos (criterio WCAG aproximado): cambios de luminancia >= 10 % que cubren >= 25 % de la imagen.
# Un destello = un par de cambios opuestos. Intenso si hay > 3 destellos en algún segundo.
import os, json, cv2, numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
o = json.load(open('obra.json'))
def cuadros(p):
    if p.lower().endswith('.gif'):
        im = Image.open(p); fr = []; dur = []
        try:
            for i in range(getattr(im, 'n_frames', 1)):
                im.seek(i); fr.append(np.array(im.convert('L').resize((160, 160)), np.float32) / 255); dur.append(max(im.info.get('duration', 100), 20) / 1000)
        except EOFError: pass
        return fr, dur
    c = cv2.VideoCapture(p); fps = c.get(cv2.CAP_PROP_FPS) or 25; fr = []
    while len(fr) < fps * 60:
        ok, f = c.read()
        if not ok: break
        fr.append(cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (160, 160)).astype(np.float32) / 255)
    return fr, [1 / fps] * len(fr)
res = {}
for x in o:
    v = [i for i in x['imagenes'] if i.lower().endswith(('.gif', '.mp4', '.webm', '.mov'))]
    if not v: continue
    fr, dur = cuadros(os.path.join(x['carpeta'], v[0]))
    if len(fr) < 3: continue
    if v[0].lower().endswith('.gif'): fr, dur = fr * 3, dur * 3   # el GIF se repite
    t = np.cumsum(dur); cambios = []
    for i in range(1, len(fr)):
        d = fr[i] - fr[i - 1]
        sube, baja = (d > 0.1).mean(), (d < -0.1).mean()
        if sube >= 0.25: cambios.append((t[i], 1))
        elif baja >= 0.25: cambios.append((t[i], -1))
    flashes = []; ult = None
    for tt, s in cambios:
        if ult and s != ult[1]: flashes.append(tt); ult = None
        else: ult = (tt, s)
    mx = 0
    for i, a in enumerate(flashes):
        mx = max(mx, sum(1 for b in flashes[i:] if b - a < 1))
    res[x['id']] = (x['titulo'], mx)
json.dump(res, open('herramientas/destellos.json', 'w'), ensure_ascii=False, indent=1)
for k, (n, m) in sorted(res.items(), key=lambda r: -r[1][1]):
    if m > 3: print(m, k, n)
print('intensas:', sum(1 for v in res.values() if v[1] > 3), 'de', len(res))
