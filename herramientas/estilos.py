"""La máquina aprende estilos y corrientes a partir de ejemplos (20/12/2026).

- herramientas/ojo_rasgos.json        : medidas visuales de cada obra (ojo.py)
- herramientas/estilos_ejemplos.json  : por valor, obras que SÍ son y que NO son (las decide Eluart)
Para cada valor se entrena un modelo (regresión logística) que pesa las medidas.
Las obras sin ejemplo cuentan como «no» débil. Salida:
- legibilidad: qué tanto puede leer la máquina ese valor (obras «sí» que reencuentra al esconderlas)
- candidatas: obras sin decidir, de más a menos probables → hoja de revisión
Uso:  python3 herramientas/estilos.py            (informe)
      python3 herramientas/estilos.py sembrar    (crea ejemplos desde las etiquetas actuales)
"""
import sys, json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

CATS = ('estilo', 'corriente')
EJ = 'herramientas/estilos_ejemplos.json'

def cargar():
    o = json.load(open('obra.json'))
    R = json.load(open('herramientas/ojo_rasgos.json'))
    ids = [w['id'] for w in o if w['id'] in R['obras']]
    X = StandardScaler().fit_transform(np.array([R['obras'][i] for i in ids]))
    return o, R['rasgos'], ids, X

def sembrar(o):
    E = {}
    for c in CATS:
        for w in o:
            for v in w.get(c, []):
                E.setdefault(c, {}).setdefault(v, {'si': [], 'no': []})['si'].append(w['id'])
    json.dump(E, open(EJ, 'w'), ensure_ascii=False, indent=1)
    return E

def modelo(X, si, no):
    y = np.zeros(len(X)); y[si] = 1
    peso = np.ones(len(X)); peso[no] = 4.0; peso[si] = len(X) / max(1, len(si)) / 2
    m = LogisticRegression(C=0.3, max_iter=2000).fit(X, y, sample_weight=peso)
    return m

def legibilidad(X, si, no):
    """Esconde cada «sí» y mira si vuelve al 5 % más probable del catálogo."""
    if len(si) < 3: return None
    top = max(3, int(len(X) * 0.05)); hits = 0
    for k in si:
        resto = [s for s in si if s != k]
        p = modelo(X, resto, no).predict_proba(X)[:, 1]
        hits += (p > p[k]).sum() < top
    return hits / len(si)

def informe(n=12):
    o, rasgos, ids, X = cargar(); E = json.load(open(EJ)); T = {w['id']: w for w in o}
    pos = {i: k for k, i in enumerate(ids)}; out = {}
    for c in CATS:
        for v, ej in E.get(c, {}).items():
            si = [pos[i] for i in ej['si'] if i in pos]; no = [pos[i] for i in ej['no'] if i in pos]
            if len(si) < 2: continue
            m = modelo(X, si, no); p = m.predict_proba(X)[:, 1]
            decid = set(si) | set(no)
            cand = [(ids[k], round(float(p[k]), 3)) for k in np.argsort(-p) if k not in decid][:n]
            coef = sorted(zip(rasgos, m.coef_[0]), key=lambda x: -abs(x[1]))[:4]
            out[f'{c}:{v}'] = dict(si=len(si), no=len(no), legibilidad=legibilidad(X, si, no),
                                   rasgos=[(r, round(float(b), 2)) for r, b in coef], candidatas=cand)
    json.dump(out, open('herramientas/estilos_informe.json', 'w'), ensure_ascii=False, indent=1)
    for k, r in sorted(out.items(), key=lambda x: -(x[1]['legibilidad'] or -1)):
        L = '—' if r['legibilidad'] is None else f"{r['legibilidad']:.0%}"
        print(f"{k:32} sí={r['si']:3} no={r['no']:2} legible={L:>4}  {', '.join(f'{a}{b:+}' for a, b in r['rasgos'])}")
    return out

if __name__ == '__main__':
    if sys.argv[1:] == ['sembrar']:
        o = json.load(open('obra.json')); sembrar(o)
    informe()
