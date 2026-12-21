"""Cualidad por regla de la máquina (20/12/2026). Cada valor se mide en los píxeles.

  bright    saturación alta (≥ percentil 70) y luz ≥ 0.45
  dark      luz promedio baja (≤ percentil 20)
  pale      luz alta (≥ p75) y saturación baja (≤ p35)
  muted     saturación baja (≤ p35), luz media (ni dark ni pale)
  glossy    reflejos: puntos muy blancos más claros que su entorno (≥ p90 y > 0.2 %)
  matte     (reemplazado el 21/12/2026 por dry, lectura visual en dry_vision.json) sin reflejos (≤ p30) y saturación ≤ p60
  rough     textura fina irregular alta (≥ p75), sin trama regular y sin estática de color
  smooth    textura fina baja (≤ p25)
  pixelated bordes duros sin antialias: ≥ 97 % de los píxeles en 8 colores exactos, con bordes (≥ 2 %)
Los percentiles son del catálogo completo: la regla se ajusta sola si el catálogo crece.
Uso: python3 herramientas/cualidad.py   (necesita ojo_rasgos.json; reescribe «cualidad» en obra.json)
"""
import os, sys, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__)); import ojo

def nativos(a):
    h, w = a.shape[:2]; s = min(h, w, 600); y0, x0 = (h - s) // 2, (w - s) // 2
    c = a[y0:y0 + s, x0:x0 + s]
    hsv = cv2.cvtColor(c, cv2.COLOR_RGB2HSV); V = hsv[..., 2]
    top = cv2.morphologyEx(V, cv2.MORPH_TOPHAT, np.ones((15, 15), np.uint8))
    entorno = cv2.blur(V, (41, 41))                      # un reflejo brilla sobre algo más oscuro, no sobre papel
    brillo = float(((top > 60) & (V > 235) & (hsv[..., 1] < 50) & (entorno < 170)).mean())
    # pixelado = bordes duros sin antialias: casi todos los píxeles son de unos pocos colores exactos,
    # y aun así hay bordes (no es un plano). Un borde suavizado crea colores intermedios.
    q = c.reshape(-1, 3); _, cnt = np.unique(q, axis=0, return_counts=True); cnt = np.sort(cnt)[::-1]
    g = cv2.cvtColor(c, cv2.COLOR_RGB2GRAY)
    borde = (cv2.Canny(g, 60, 120) > 0).mean()
    pix = 1 if (cnt[:8].sum() / len(q) >= 0.97 and borde >= 0.02) else 0
    return brillo, pix

def _uno(w):
    try:
        a = ojo.cuadros(os.path.join(w['carpeta'], w['imagenes'][0]), 1)[0]
        return w['id'], nativos(a)
    except Exception: return w['id'], None

if __name__ == '__main__':
    from multiprocessing import Pool
    o = json.load(open('obra.json')); R = json.load(open('herramientas/ojo_rasgos.json'))
    idx = {r: i for i, r in enumerate(R['rasgos'])}
    with Pool(os.cpu_count()) as p: N = {k: v for k, v in p.map(_uno, o) if v}
    ids = [w['id'] for w in o if w['id'] in R['obras'] and w['id'] in N]
    f = lambda r: np.array([R['obras'][i][idx[r]] for i in ids])
    sat, luz, tex, trama, ruido = f('saturacion'), f('luz'), f('textura'), f('trama_2d'), f('ruido_color')
    bri = np.array([N[i][0] for i in ids]); pix = np.array([N[i][1] for i in ids])
    P = np.percentile
    reglas = {
        'bright': (sat >= P(sat, 70)) & (luz >= 0.45),
        'dark': luz <= P(luz, 20),
        'pale': (luz >= P(luz, 75)) & (sat <= P(sat, 35)),
        'muted': (sat <= P(sat, 35)) & (luz > P(luz, 20)) & ~((luz >= P(luz, 75)) & (sat <= P(sat, 35))),
        'glossy': (bri >= P(bri, 90)) & (bri > 0.002),
        'matte': (bri <= P(bri, 30)) & (sat <= P(sat, 60)),
        'rough': (tex >= P(tex, 75)) & (trama < np.log1p(40)) & (ruido < P(ruido, 90)),
        'smooth': tex <= P(tex, 25),
        'pixelated': pix >= 1,
    }
    antes = {w['id']: list(w.get('cualidad', [])) for w in o}
    json.dump(antes, open('herramientas/cualidad_a_mano_2026-12-20.json', 'w'), ensure_ascii=False)
    pos = {i: k for k, i in enumerate(ids)}
    for w in o:
        if w['id'] in pos:
            k = pos[w['id']]; w['cualidad'] = [v for v, m in reglas.items() if m[k]]
    json.dump(o, open('obra.json', 'w'), ensure_ascii=False, indent=1)
    for v, m in reglas.items(): print(f'{v:9} {int(m.sum()):3}')
