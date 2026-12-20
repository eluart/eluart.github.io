# Detector de glitch (20/12/2026): ruido de color de píxel a píxel (estática RGB).
# Puntaje = energía de croma en alta frecuencia × (croma / luz). Umbral 15 → estilo glitcheado.
# El criterio a mano anterior quedó en glitch_a_mano_2026-12-20.json.
import numpy as np, cv2
def croma(a):
    lab = cv2.cvtColor(a, cv2.COLOR_RGB2LAB).astype(np.float32)
    L, A, B = lab[...,0], lab[...,1], lab[...,2]
    hp = lambda c: np.abs(c - cv2.blur(c, (3,3)))
    ch = (hp(A) + hp(B)).mean(); lu = hp(L).mean() + 1
    sat = np.hypot(A-128, B-128).mean()
    return float(ch / lu), float(ch), float(sat)
def rayas2(g):
    # filas/columnas copiadas que NO son fondo plano
    def t(m):
        m = m.astype(np.int16); igual = np.abs(np.diff(m, axis=0)).max(axis=1) <= 2
        vivo = m[1:].std(axis=1) > 12
        x = igual & vivo; best = run = 0
        for v in x: run = run+1 if v else 0; best = max(best, run)
        return best / len(m)
    return max(t(g), t(g.T))
