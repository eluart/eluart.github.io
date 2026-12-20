"""Ánimo por máquina (20/12/2026).
calm / nervous  → máquina de píxeles: agitación = bordes + contraste + saturación + ruido de color
                  + textura − vacío + movimiento (cada uno estandarizado). calm = 25 % más bajo,
                  nervous = 25 % más alto. Lo de en medio no lleva ninguno de los dos.
happy / sad / nostalgic / bored → máquina que mira (modelo de visión), con el criterio escrito en
                  animo_vision.json; el orden de las miniaturas está en animo_vision_orden.json.
Lo marcado a mano antes quedó en animo_a_mano_2026-12-20.json.
"""
import json, numpy as np
o = json.load(open('obra.json')); R = json.load(open('herramientas/ojo_rasgos.json')); idx = {r: i for i, r in enumerate(R['rasgos'])}
V = json.load(open('herramientas/animo_vision.json')); orden = json.load(open('herramientas/animo_vision_orden.json'))
vis = {orden[n]: v for v, L in V['indices'].items() for n in L}
ids = [w['id'] for w in o if w['id'] in R['obras']]
f = lambda r: np.array([R['obras'][i][idx[r]] for i in ids]); z = lambda x: (x - x.mean()) / (x.std() + 1e-9)
ag = z(f('bordes')) + z(f('contraste')) + z(f('saturacion')) + z(f('ruido_color')) + z(f('textura')) - z(f('vacio')) + z(f('movimiento'))
lo, hi = np.percentile(ag, 25), np.percentile(ag, 75); A = dict(zip(ids, ag))
for w in o:
    a = []
    if w['id'] in A:
        if A[w['id']] <= lo: a.append('calm')
        elif A[w['id']] >= hi: a.append('nervous')
    if w['id'] in vis: a.append(vis[w['id']])
    w['animo'] = a
json.dump(o, open('obra.json', 'w'), ensure_ascii=False, indent=1)
