# Detector de Lichtensteinian (20/12/2026): red de puntos Ben-Day en dos direcciones + contorno negro fino.
# Regla: trama2(a) > 0 (picos de FFT ≥ 40× la mediana, mismo radio, 40–90° entre sí) y contorno(a) ≥ 0.03.
import numpy as np, cv2
def trama2(a, K=40):
    """Ben-Day estricto: red 2D de puntos = dos picos fuertes de igual radio en direcciones
    no paralelas (40°–140° entre sí), período 3–16 px. Rayas o ladrillos dan una sola dirección."""
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32)
    h, w = g.shape; s = min(h, w, 768); y0, x0 = (h - s) // 2, (w - s) // 2
    g = g[y0:y0+s, x0:x0+s]; g = (g - g.mean()) * np.outer(np.hanning(s), np.hanning(s))
    F = np.abs(np.fft.fftshift(np.fft.fft2(g))); c = s // 2
    yy, xx = np.mgrid[:s, :s]; r = np.hypot(yy - c, xx - c)
    ok = (r > s / 16) & (r < s / 3) & (yy <= c)               # medio plano: cada pico aparece dos veces
    base = np.median(F[ok]) + 1e-6
    loc = (F == cv2.dilate(F, np.ones((7, 7), np.float32))) & ok & (F > K * base)
    py, px = np.nonzero(loc)
    if len(py) < 2: return 0.0
    v = F[py, px] / base; o = np.argsort(-v)[:12]
    P = [(r[py[i], px[i]], np.degrees(np.arctan2(c - py[i], px[i] - c)) % 180, v[i]) for i in o]
    mejor = 0.0
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            r1, a1, v1 = P[i]; r2, a2, v2 = P[j]
            da = abs(a1 - a2); da = min(da, 180 - da)
            if 40 <= da <= 90 and 0.85 <= r1 / r2 <= 1.18: mejor = max(mejor, min(v1, v2))
    return float(mejor)

def contorno(a):
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    g = cv2.medianBlur(g, 5)                     # borra la trama, deja las líneas
    negro = (g < 60).astype(np.uint8)
    fino = cv2.morphologyEx(negro, cv2.MORPH_TOPHAT, np.ones((9, 9), np.uint8))  # líneas, no manchas
    return float(fino.mean())
