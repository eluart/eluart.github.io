"""El ojo de la máquina (20/12/2026).

Describe cada obra con las mismas medidas visuales, para que la máquina aprenda los estilos
y corrientes a partir de ejemplos (ver estilos.py). Uso:
    python3 herramientas/ojo.py        → herramientas/ojo_rasgos.json
Las medidas se toman del primer cuadro y, en GIF y video, también del cuadro más distinto.
"""
import os, sys, json, subprocess, tempfile
import numpy as np, cv2
from PIL import Image, ImageSequence

RASGOS = [
    'saturacion', 'saturacion_alta', 'primarios', 'paleta_corta', 'colores',      # color
    'luz', 'contraste', 'negros', 'blancos',                                       # luz
    'textura', 'plano', 'pincelada_dir',                                           # superficie
    'bordes', 'contorno_negro', 'lineas_rectas',                                   # dibujo
    'trama_2d', 'periodico_1d',                                                    # patrones
    'ruido_color', 'bandas',                                                       # señal
    'vacio', 'centro',                                                             # composición
    'movimiento',                                                                  # tiempo
]

def cuadros(ruta, n=6):
    ext = ruta.lower().rsplit('.', 1)[-1]
    if ext in ('mp4', 'mov', 'webm'):
        d = tempfile.mkdtemp()
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', ruta, '-vf', 'fps=1', '-frames:v', str(n), f'{d}/%02d.png'])
        return [np.array(Image.open(f'{d}/{f}').convert('RGB')) for f in sorted(os.listdir(d))]
    im = Image.open(ruta)
    return [np.array(f.convert('RGB')) for _, f in zip(range(n), ImageSequence.Iterator(im))]

def _red(F, s):
    """Picos de la FFT: (red en 2 direcciones, rayas en 1 dirección)."""
    c = s // 2; yy, xx = np.mgrid[:s, :s]; r = np.hypot(yy - c, xx - c)
    ok = (r > s / 16) & (r < s / 3) & (yy <= c)
    base = np.median(F[ok]) + 1e-6
    loc = (F == cv2.dilate(F, np.ones((7, 7), np.float32))) & ok & (F > 20 * base)
    py, px = np.nonzero(loc)
    if len(py) == 0: return 0.0, 0.0
    v = F[py, px] / base; o = np.argsort(-v)[:12]
    P = [(r[py[i], px[i]], np.degrees(np.arctan2(c - py[i], px[i] - c)) % 180, v[i]) for i in o]
    red = 0.0
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            da = abs(P[i][1] - P[j][1]); da = min(da, 180 - da)
            if 40 <= da <= 90 and 0.85 <= P[i][0] / P[j][0] <= 1.18: red = max(red, min(P[i][2], P[j][2]))
    return float(np.log1p(red)), float(np.log1p(P[0][2]))

def medir_cuadro(a):
    h, w = a.shape[:2]
    # trama a resolución nativa
    g0 = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32)
    s = min(h, w, 768); y0, x0 = (h - s) // 2, (w - s) // 2
    gc = g0[y0:y0 + s, x0:x0 + s]; gc = (gc - gc.mean()) * np.outer(np.hanning(s), np.hanning(s))
    red, rayas = _red(np.abs(np.fft.fftshift(np.fft.fft2(gc))), s)
    # el resto a 256 px
    a = cv2.resize(a, (256, 256), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); H, S, V = [hsv[..., i].astype(np.float32) for i in range(3)]
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); n = g.size
    viv = (S > 130) & (V > 120)
    prim = (viv & ((H < 8) | (H > 170) | ((H > 20) & (H < 35)) | ((H > 95) & (H < 125)))).mean()
    q = (a // 32).reshape(-1, 3); _, cnt = np.unique(q, axis=0, return_counts=True); cnt = np.sort(cnt)[::-1]
    lap = np.abs(cv2.Laplacian(g, cv2.CV_32F))
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1)
    mag = np.hypot(gx, gy) + 1e-6; ang = np.arctan2(gy, gx) * 2
    direc = float(np.hypot((mag * np.cos(ang)).sum(), (mag * np.sin(ang)).sum()) / mag.sum())
    bordes = cv2.Canny(g, 80, 160) > 0
    gm = cv2.medianBlur(g, 5)
    fino = cv2.morphologyEx((gm < 60).astype(np.uint8), cv2.MORPH_TOPHAT, np.ones((9, 9), np.uint8))
    lin = cv2.HoughLinesP(bordes.astype(np.uint8) * 255, 1, np.pi / 180, 60, minLineLength=40, maxLineGap=3)
    lab = cv2.cvtColor(a, cv2.COLOR_RGB2LAB).astype(np.float32)
    hp = lambda c: np.abs(c - cv2.blur(c, (3, 3)))
    ruido = (hp(lab[..., 1]) + hp(lab[..., 2])).mean() / (hp(lab[..., 0]).mean() + 1)
    d = np.abs(np.diff(g.astype(np.int16), axis=0)).mean(axis=1)
    bandas = float(((d > 4 * (np.median(d) + 1)) & (d > 12)).mean())
    fondo = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)
    vacio = float((np.abs(a.astype(np.int16) - fondo).max(axis=2) < 20).mean())
    peso = mag[64:192, 64:192].sum() / mag.sum()
    return [
        S.mean() / 255, (S > 150).mean(), prim, cnt[:6].sum() / n, np.log1p((cnt > n * 0.002).sum()),
        V.mean() / 255, g.std() / 128, (V < 50).mean(), ((V > 220) & (S < 30)).mean(),
        np.log1p(np.median(lap)), (lap < 2).mean(), direc,
        bordes.mean(), fino.mean(), np.log1p(0 if lin is None else len(lin)),
        red, rayas,
        np.log1p(ruido), bandas,
        vacio, peso,
    ]

def medir(ruta):
    fr = cuadros(ruta)
    base = medir_cuadro(fr[0])
    mov = 0.0
    if len(fr) > 1:
        p = [cv2.resize(f, (128, 128)).astype(np.float32) for f in fr]
        mov = float(np.mean([np.abs(p[i] - p[0]).mean() for i in range(1, len(p))]) / 255)
        otros = [medir_cuadro(f) for f in fr[1:3]]
        base = [max(v) if k in (15, 16, 17, 18) else v[0] for k, v in enumerate(zip(base, *otros))]  # patrones y señal: el cuadro más fuerte
    return [round(float(x), 5) for x in base] + [round(mov, 5)]

def _uno(w):
    try: return w['id'], medir(os.path.join(w['carpeta'], w['imagenes'][0]))
    except Exception as e: return w['id'], None

if __name__ == '__main__':
    from multiprocessing import Pool
    o = json.load(open('obra.json'))
    with Pool(os.cpu_count()) as p: R = dict(p.map(_uno, o))
    R = {k: v for k, v in R.items() if v}
    json.dump({'rasgos': RASGOS, 'obras': R}, open('herramientas/ojo_rasgos.json', 'w'))
    print(len(R), 'obras medidas,', len(RASGOS), 'rasgos')
