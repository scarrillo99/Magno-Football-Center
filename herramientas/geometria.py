"""Geometría del recinto: genera presentacion/datos.js y presentacion/plano.svg.

Todo se expresa en metros en el sistema de la parcela:
  u = a lo largo de la linde que separa las dos parcelas, de oeste a este
  v = perpendicular, positivo hacia el norte
La escala sale de la superficie catastral de las dos parcelas (39.571 m²)
medida sobre la foto aérea (presentacion/aerea.jpg, 740 x 620 px).
"""
import json, math, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = lambda pts: [(x / 2, y / 2) for x, y in pts]
# vértices de las parcelas en píxeles de la foto aérea (tomados del plano parcelario)
N = G([(980, 85), (1125, 450), (285, 808), (250, 780), (135, 705), (165, 580), (235, 460), (290, 390), (400, 300), (500, 245), (700, 170)])
S = G([(1125, 450), (1285, 852), (540, 1165), (430, 1010), (350, 912), (285, 808)])


def area(p):
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2


PPM = math.sqrt((area(N) + area(S)) / (19785 + 19786))  # píxeles por metro
W0, E0 = N[2], N[1]
L = math.dist(W0, E0)
A = ((E0[0] - W0[0]) / L, (E0[1] - W0[1]) / L)
NV = (A[1], -A[0]) if -A[0] < 0 else (-A[1], A[0])


def P(u, v):  # metros -> píxel de la foto
    return (W0[0] + (u * A[0] + v * NV[0]) * PPM, W0[1] + (u * A[1] + v * NV[1]) * PPM)


def UV(x, y):  # píxel de la foto -> metros
    dx, dy = x - W0[0], y - W0[1]
    return ((dx * A[0] + dy * A[1]) / PPM, (dx * NV[0] + dy * NV[1]) / PPM)


# ---- implantación (u0, u1, v0, v1) en metros ----
CAMPO1 = (98, 203, 20, 88)          # fase 1, parcela norte
CAMPO2 = (138, 206, -97, 8)         # fase 2, parcela sur (perpendicular)
MODULOS = [                          # fase 1: sede Magno, junto al campo 1
    ("Oficinas Magno", 82, 94, 70, 86),
    ("Vestuarios", 82, 94, 53, 68),
    ("Gimnasio", 82, 94, 26, 51),
    ("Recuperación", 68, 80, 38, 50.5),
    ("Sauna y baños", 56, 66, 38, 50.5),
    ("Salud y rendimiento", 68, 80, 14.6, 36.3),
]
MODULOS2 = [("Vestuarios 2", 118, 130, -78, -60), ("Almacén y jardinería", 126, 136, -94, -84)]   # al sur del fútbol 7, fuera de la franja
F7 = (104, 134, -54, -4)   # fútbol 7 de 50 × 30 m entre la franja de la línea y el campo 2
GRADA1 = (130, 173, 14.5, 18.5)
GRADA2 = (128.5, 132.5, -70, -27)
APARCAMIENTO = (44, 76, 58, 88)
DEPOSITO = (60.5, 26.5, 5.5)      # centro u, v y radio; fuera de la franja de 30 m de la línea eléctrica
PEAR = (-8, 40)                      # punto de entrega de agua (posición orientativa)
TORRES1 = [(95, 18), (95, 90), (206, 18), (206, 90)]
TORRES2 = [(135, -99), (209, -99), (135, 10), (209, 10)]
LINEA = [(2.4, 86), (73.5, -41), (112, -102)]   # línea de alta tensión según la foto aérea
ANCHO_FRANJA = 30                    # supuesto, a confirmar con la compañía


def franja():
    (u0, v0), (u1, v1) = LINEA[0], LINEA[-1]
    d = (u1 - u0, v1 - v0)
    dl = math.hypot(*d)
    pn = (-d[1] / dl * ANCHO_FRANJA / 2, d[0] / dl * ANCHO_FRANJA / 2)
    return [(u0 + pn[0], v0 + pn[1]), (u1 + pn[0], v1 + pn[1]), (u1 - pn[0], v1 - pn[1]), (u0 - pn[0], v0 - pn[1])]


def datos():
    centro = UV(370, 310)
    return {
        "ppm": PPM,
        "foto": {"ancho": 740 / PPM, "alto": 620 / PPM, "centro": centro, "giro": math.atan2(A[1], A[0])},
        "norte": [UV(*p) for p in N], "sur": [UV(*p) for p in S],
        "campo1": CAMPO1, "campo2": CAMPO2, "modulos": MODULOS, "modulos2": MODULOS2,
        "grada1": GRADA1, "grada2": GRADA2, "aparcamiento": APARCAMIENTO, "deposito": DEPOSITO, "pear": PEAR,
        "torres1": TORRES1, "torres2": TORRES2, "linea": LINEA, "franja": franja(),
    }


# ---------------- plano SVG sobre la foto ----------------
ANG = math.degrees(math.atan2(A[1], A[0]))
pl = lambda p: " ".join(f"{x:.1f},{y:.1f}" for x, y in p)
rect = lambda u0, u1, v0, v1: [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]


def etiqueta(u, v, t, size=9, cls="lw", giro=0):
    x, y = P(u, v)
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="middle" class="{cls}" transform="rotate({ANG + giro:.1f} {x:.1f} {y:.1f})">{t}</text>'


def campo(c, nombre, cruzado):
    u0, u1, v0, v1 = c
    s = f'<polygon points="{pl(rect(*c))}" class="pt"/>'
    if cruzado:
        m = (v0 + v1) / 2
        a, b = P(u0, m), P(u1, m)
        areas = [((u0 + u1) / 2 - 20, (u0 + u1) / 2 + 20, vv, vv + d) for vv, d in ((v0, 16.5), (v1, -16.5))]
    else:
        m = (u0 + u1) / 2
        a, b = P(m, v0), P(m, v1)
        areas = [(uu, uu + d, (v0 + v1) / 2 - 20, (v0 + v1) / 2 + 20) for uu, d in ((u0, 16.5), (u1, -16.5))]
    s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" class="ln"/>'
    s += "".join(f'<polygon points="{pl(rect(*r))}" class="ln"/>' for r in areas)
    cx, cy = P((u0 + u1) / 2, (v0 + v1) / 2)
    s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{9.15 * PPM:.1f}" class="ln"/>'
    return s + etiqueta((u0 + u1) / 2, (v0 + v1) / 2 - (0 if cruzado else 4), nombre, 10, "lw", 90 if cruzado else 0)


def plano(fase):
    s = f'<polygon points="{pl(N)}" class="pc"/><polygon points="{pl(S)}" class="pc"/>'
    s += f'<polygon points="{pl([P(*c) for c in franja()])}" class="co"/>'
    a, b = P(*LINEA[0]), P(*LINEA[-1])
    s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" class="hv"/>'
    t = P(*LINEA[1])
    s += f'<rect x="{t[0] - 4:.1f}" y="{t[1] - 4:.1f}" width="8" height="8" class="py"/>'
    m = P(84, -45)
    s += f'<text x="{m[0]:.1f}" y="{m[1] - 22:.1f}" font-size="9" text-anchor="middle" class="lw" transform="rotate({math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])):.1f} {m[0]:.1f} {m[1] - 22:.1f})">Línea de alta tensión: franja libre</text>'
    s += campo(CAMPO1, "Campo 1 · 105 × 68 m", False)
    s += "".join(f'<polygon points="{pl(rect(u0, u1, v0, v1))}" class="md"/>' for _, u0, u1, v0, v1 in MODULOS)
    s += etiqueta(76, 52, "Sede Magno", 9, "lw", 90)
    s += f'<polygon points="{pl(rect(*GRADA1))}" class="gr"/>'
    s += "".join(f'<circle cx="{P(u, v)[0]:.1f}" cy="{P(u, v)[1]:.1f}" r="4" class="tw"/>' for u, v in TORRES1)
    s += f'<polygon points="{pl(rect(*APARCAMIENTO))}" class="pk"/>' + etiqueta(60, 71.5, "Aparcamiento y flota", 8, "lb")
    d = P(DEPOSITO[0], DEPOSITO[1])
    s += f'<circle cx="{d[0]:.1f}" cy="{d[1]:.1f}" r="{DEPOSITO[2] * PPM:.1f}" class="wt"/>'
    x0, y0 = P(*PEAR)
    s += f'<rect x="{x0 - 5:.1f}" y="{y0 - 5:.1f}" width="10" height="10" class="pe"/><polyline points="{x0:.1f},{y0:.1f} {pl([P(40, 32), d])}" class="pp"/>'
    if fase == 2:
        s += campo(CAMPO2, "Campo 2 · 105 × 68 m", True)
        s += "".join(f'<polygon points="{pl(rect(u0, u1, v0, v1))}" class="md"/>' for _, u0, u1, v0, v1 in MODULOS2)
        s += "".join(f'<circle cx="{P(u, v)[0]:.1f}" cy="{P(u, v)[1]:.1f}" r="4" class="tw"/>' for u, v in TORRES2)
    else:
        s += etiqueta(150, -45, "Parcela sur · fase 2", 11, "lw")
    s += '<text x="620" y="30" font-size="11" class="lw" text-anchor="middle">Marbella Football Center</text><text x="55" y="150" font-size="11" class="lw" text-anchor="middle">AP-7</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 620" role="img" aria-label="Plano de implantación de la fase {fase} sobre la foto aérea" class="plano"><image href="aerea.jpg" width="740" height="620"/>{s}</svg>'


if __name__ == "__main__":
    d = datos()
    with open(os.path.join(RAIZ, "presentacion", "datos.js"), "w", encoding="utf8") as f:
        f.write("// Generado por herramientas/geometria.py: no editar a mano.\nwindow.MFC = " + json.dumps(d, ensure_ascii=False) + ";\n")
    for fase in (1, 2):
        with open(os.path.join(RAIZ, "presentacion", f"plano-fase{fase}.svg"), "w", encoding="utf8") as f:
            f.write(plano(fase))
    print(f"px/m {PPM:.3f} · linde {L / PPM:.1f} m · norte {area(N) / PPM ** 2:.0f} m2 · sur {area(S) / PPM ** 2:.0f} m2", file=sys.stderr)
