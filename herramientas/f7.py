"""Campo de fútbol 7 de césped natural en la primera fase: si cabe, coste completo y efecto en la viabilidad.
Geometría del plano (u, v en metros). Precios unitarios del campo de fútbol 11 (campo.py), escalados por superficie. € sin IVA."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelo as M, campo as CA, viable as V

# ---- encaje en la parcela norte ----
F7_MIN = (50, 30)                 # medidas mínimas de un campo de fútbol 7 (hasta 65 × 45)
BANDA = 2                         # banda de seguridad alrededor
NECESARIO = F7_MIN[1] + 2 * BANDA # 34 m de ancho como mínimo
LIBRE_SUR = 14.5                  # entre la linde sur (v = 0) y la grada del campo 1 (v = 14,5)
LIBRE_SIN_GRADA = 20              # si la grada se lleva al fondo este
# ---- dos soluciones ----
CALENT = dict(nombre="Zona de calentamiento de césped natural, 60 × 12 m, en la banda sur de la parcela norte", rect=[100, 160, 1.5, 13.5], m2=60 * 12, torres=0, redes=0, peon=0)
F7 = dict(nombre="Campo de fútbol 7 de 50 × 30 m en la parcela sur, entre la franja de la línea eléctrica y el futuro campo 2", rect=[104, 134, -54, -4], m2=54 * 34, torres=2, redes=2 * 34, peon=0.2)
ESCALA_PEQUENA = 1.10             # sobrecoste por obra pequeña
TARIFA_F7 = 350                   # €/h, tarifa de folleto de Marbella Football Center
CAPACIDAD = 700                   # horas al año de un césped natural

def coste(o):
    k = o["m2"] / CA.M2
    filas = [(p[0].split(":")[0], f"{o['m2']:,} m²".replace(",", "."), *(round(p[i] * k * ESCALA_PEQUENA) for i in (2, 3, 4))) for p in CA.PARTIDAS]
    filas.append(("Movimiento de tierras de la plataforma", f"{o['m2']:,} m²".replace(",", "."), *(round(x * k) for x in (70000, 120000, 220000))))
    if o["torres"]: filas.append(("Iluminación: dos torres LED móviles", "2", 25000, 40000, 60000))
    if o["redes"]: filas.append(("Redes parabalones de 6 m en los dos fondos", f"{o['redes']} m", *(o["redes"] * x for x in (80, 100, 150))))
    filas.append(("Agua adicional: ampliación de riego y bombeo desde el depósito", "", *((6000, 10000, 16000) if o["torres"] else (2000, 3000, 5000))))
    obra = tuple(sum(f[i] for f in filas) for i in (2, 3, 4))
    port = (3400, 4000, 5000) if o["torres"] else (0, 0, 0)     # juego de porterías móviles de fútbol 7, redes y banderines
    if o["torres"]: filas.append(("Porterías móviles de fútbol 7 de aluminio, redes y banderines", "1 juego", *port))
    inv = tuple(obra[i] * (1 + M.PCT["honorarios"][i] + (M.PCT["icio"][i] + M.PCT["prestacion"][i]) / 1.19 + M.PCT["contingencia"][i]) + port[i] * (1 + M.PCT["contingencia"][i]) for i in range(3))
    mat = sum(p[1] for p in M.MANT1[2:8]) * k                  # abonos, fitosanitarios, arena, resiembra, renovación y agua, por superficie
    agua_m3 = 8400 * k
    peon = 28900 * o["peon"]
    repo = 150000 * k / 10 + (40000 / 10 if o["torres"] else 0)
    anual = mat + peon + repo
    return dict(filas=filas, obra=obra, inversion=inv, materiales=mat, agua_m3=agua_m3, peon=peon, repo=repo, anual=anual)

def tablas():
    e = lambda x: f"{x:,.0f}".replace(",", ".").replace("-", "−") + " €"; n = lambda x: f"{x:,.0f}".replace(",", "."); f = coste(F7); T = {}
    T["f7_coste"] = (["Partida", "Medición", "Bajo", "Base", "Alto"], [[x[0], x[1], e(x[2]), e(x[3]), e(x[4])] for x in f["filas"][:-1]] +
                     [["**Obra del fútbol 7, sumada a la fase 1**", ""] + ["**" + e(x) + "**" for x in f["obra"]]])
    T["f7_anual"] = (["Coste anual del fútbol 7", "Importe"], [["Abonos, arena, resiembra, renovación y agua", e(f["materiales"])], ["Agua regenerada adicional", n(f["agua_m3"]) + " m³"],
        ["Jardinería: una quinta parte de un peón", e(f["peon"])], ["Reserva de reposición", e(f["repo"])], ["**Total al año, sumado a los gastos del centro**", "**" + e(f["anual"]) + "**"]])
    return T

if __name__ == "__main__":
    T = tablas()
    with open(os.path.join(M.RAIZ, "presentacion", "f7_tablas.js"), "w", encoding="utf8") as fh:
        fh.write("window.F7_T = " + json.dumps({k: V.html(v) for k, v in T.items()}, ensure_ascii=False) + ";\n")
    print(coste(F7)["obra"], coste(F7)["anual"])
