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

def calcular():
    c, f = coste(CALENT), coste(F7)
    v = V.calcular(); act = M.calcular()
    capV, capA = v["capital"]["viable"], v["capital"]["actual"]
    r = dict(calent=c, f7=f, libre=LIBRE_SUR, libre2=LIBRE_SIN_GRADA, necesario=NECESARIO,
             horas_gastos=f["anual"] / TARIFA_F7, horas_retorno=(f["anual"] + 0.08 * f["inversion"][1]) / TARIFA_F7, techo=CAPACIDAD * TARIFA_F7,
             viable=dict(inv=capV + c["inversion"][1], fijo=v["fijo"][0] + c["anual"], antes=capV, fijo_antes=v["fijo"][0]),
             actual=dict(inv=capA + f["inversion"][1], coste=act["coste_anual"] + f["anual"], antes=capA, coste_antes=act["coste_anual"]),
             viable_f7=dict(suelo=v["fase2"]["suelo"], inv=capV + v["fase2"]["suelo"] + f["inversion"][1]))
    return r

def tablas(r):
    e = lambda x: f"{x:,.0f}".replace(",", ".").replace("-", "−") + " €"; n = lambda x: f"{x:,.0f}".replace(",", ".")
    T = {}
    for k, o in (("f7_coste", r["f7"]), ("f7_calent", r["calent"])):
        T[k] = (["Partida", "Medición", "Bajo", "Base", "Alto"], [[x[0], x[1], e(x[2]), e(x[3]), e(x[4])] for x in o["filas"]] +
                [["**Con honorarios, tributos y contingencia**", ""] + ["**" + e(x) + "**" for x in o["inversion"]]])
    f, c = r["f7"], r["calent"]
    T["f7_anual"] = (["Coste anual", "Fútbol 7 de 50 × 30 m", "Zona de calentamiento"], [
        ["Abonos, arena, resiembra, renovación y agua", e(f["materiales"]), e(c["materiales"])],
        ["Agua regenerada adicional", n(f["agua_m3"]) + " m³", n(c["agua_m3"]) + " m³"],
        ["Jardinería: parte de un peón", e(f["peon"]), "La asume el equipo del campo 1"],
        ["Reserva de reposición", e(f["repo"]), e(c["repo"])],
        ["**Total al año**", "**" + e(f["anual"]) + "**", "**" + e(c["anual"]) + "**"]])
    T["f7_efecto"] = (["", "Versión viable, una parcela", "Versión actual, dos parcelas"], [
        ["Qué cabe en la primera fase", "Zona de calentamiento de 60 × 12 m", "Fútbol 7 de 50 × 30 m en la parcela sur"],
        ["Inversión añadida", e(c["inversion"][1]), e(f["inversion"][1])],
        ["Inversión de la fase 1", e(r["viable"]["antes"]) + " → " + e(r["viable"]["inv"]), e(r["actual"]["antes"]) + " → " + e(r["actual"]["inv"])],
        ["Coste anual añadido", e(c["anual"]), e(f["anual"])],
        ["Ingreso por alquiler", "Ninguno: no es un campo alquilable", "350 € la hora, tarifa de Marbella Football Center"],
        ["Horas al año para cubrir su coste", "", n(r["horas_gastos"]) + " h"],
        ["Horas al año para cubrirlo y dar el 8 %", "", n(r["horas_retorno"]) + " h"],
        ["Techo de ingreso: 700 horas", "", e(r["techo"])]])
    return T

if __name__ == "__main__":
    r = calcular(); T = tablas(r); e = lambda x: f"{x:,.0f}".replace(",", ".")
    with open(os.path.join(M.RAIZ, "presentacion", "f7_tablas.js"), "w", encoding="utf8") as fh:
        fh.write("window.F7_T = " + json.dumps({k: V.html(v) for k, v in T.items()}, ensure_ascii=False) + ";\n")
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf8") as fh: fh.write("\n\n".join(f"<<{k}>>\n" + V.md(v) for k, v in T.items()))
    for k in ("calent", "f7"): print(k, [e(x) for x in r[k]["obra"]], [e(x) for x in r[k]["inversion"]], {a: e(r[k][a]) for a in ("materiales", "agua_m3", "peon", "repo", "anual")})
    print("horas", e(r["horas_gastos"]), e(r["horas_retorno"]), "viable", {a: e(b) for a, b in r["viable"].items()}, "actual", {a: e(b) for a, b in r["actual"].items()}, "viable+sur", {a: e(b) for a, b in r["viable_f7"].items()})
