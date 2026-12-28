"""Facturación completa del centro y de Magno, año 1 a 5, mes a mes: facturación, margen que queda y gastos.
Parte de la facturación real de 2026 (factura a factura). Todo lo demás es supuesto visible y editable. No es una previsión. € sin IVA."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelo as M, viable as V, f7 as F7M, invierno as INV, escenario_equipo as ES, clubes as CL

MESES = ES.MESES; ANOS = (1, 2, 3, 4, 5)
R26 = ES.CONCEPTO[2026]                         # dato real
_t = [a + b for a, b in zip(ES.REAL[2025], ES.REAL[2026])]; ESTAC = [x / sum(_t) for x in _t]   # reparto mensual real 2025 + 2026
# ---- supuestos ----
G = 0.10                                        # crecimiento anual de las líneas de jugadores individuales (dato: la facturación subió un 37 % de 2025 a 2026)
JUGADORES = 70                                  # "más de 70 clientes cada verano": dato de Samuel
GIM_SES, GIM_PRECIO = 5, 30                     # sesiones de gimnasio o spa por jugador; mitad de la tarifa de folleto de 60 €
SALUD_SES, SALUD_PRECIO = 4, 60                 # sesiones de fisioterapia, readaptación o análisis por jugador; precio a confirmar
COCHE_PARTE, COCHE_COM = 0.20, 300              # jugadores que alquilan coche a través de Magno y comisión por alquiler
ABONADOS = {1: 10, 2: 20, 3: 30, 4: 40, 5: 50}  # abonados al servicio a distancia al cierre de cada año; hoy, ninguno
CUOTA, COSTE_AB = V.CUOTA, V.AUTONOMO_ABONADO
CLUBES = {1: {0: 1, 1: 1}, 2: {0: 1, 1: 1, 2: 1, 9: 1}, 3: {0: 2, 1: 2, 2: 1, 9: 1, 6: 1}, 4: {0: 3, 1: 2, 2: 2, 9: 1, 10: 1, 6: 1}, 5: {0: 3, 1: 3, 2: 3, 8: 1, 9: 1, 10: 1, 6: 2}}   # estancias por mes
ESC_INV = CL.ESC_INV                            # cantera y torneos: prudente los años 1 y 2, base después
VILLA_G = 0.20                                  # crecimiento anual de la comisión de villas, con un comercial dedicado
VENTA = 125000                                  # comisión por compraventa: 5 % de 2,5 M€. Magno no ha cerrado ninguna
EVENTO, EVENTO_MARGEN = 56000, 0.60
P = CL.PRUD; _, EST = CL.estancia(P)            # estancia de club al precio prudente
H_MES_MAX = 90                                  # horas de uso al mes que admite un campo en un mes punta (unas 3 h al día); 700 al año

def reparte(total, meses=None): return [total * e for e in ESTAC] if meses is None else [total / len(meses) if i in meses else 0 for i in range(12)]

def ano(a, g=G, clubes_extra=0, ab_extra=0, f11=None):
    k = (1 + g) ** (a - 1); jug = JUGADORES * k; e = ESC_INV[a]; can, tor = INV.RES_C[e], INV.RES_T[e]
    pf11 = f11 or P["f11"]; hind = 132 * k
    cl = [CLUBES[a].get(i, 0) for i in range(12)]
    if clubes_extra: cl[1 if clubes_extra > 0 else 0] += clubes_extra
    est = EST + CL.H_F11 * (pf11 - P["f11"])
    ab0 = ABONADOS.get(a - 1, 0) + (ab_extra if a > 1 else 0); ab1 = ABONADOS[a] + ab_extra
    abm = [ab0 + (ab1 - ab0) * (i + 1) / 12 for i in range(12)]
    INVIERNO = (0, 1, 2, 9, 10, 11)
    # (línea, grupo, facturación mensual, margen sobre facturación o lista de margen mensual, horas F11 mensuales, horas F7 mensuales)
    L = [("Jugadores individuales: horas de campo", "Centro", reparte(hind * pf11), 1.0, reparte(hind), None),
         ("Jugadores individuales: entrenador", "Centro", reparte(R26["Entrenador"] * k), 0.30, None, None),
         ("Gimnasio y spa de jugadores individuales", "Centro", reparte(jug * GIM_SES * GIM_PRECIO), 0.90, None, None),
         ("Fisioterapia, readaptación y análisis", "Centro", reparte(jug * SALUD_SES * SALUD_PRECIO), 0.90, None, None),
         ("Clubes: estancias completas", "Centro", [n * est for n in cl], [n * (est - CL.COSTE_DIRECTO) for n in cl], [n * CL.H_F11 for n in cl], [n * CL.H_F7 for n in cl]),
         ("Servicio a distancia anual", "Centro", [n * CUOTA for n in abm], (CUOTA - COSTE_AB) / CUOTA, None, None),
         ("Cantera en grupos", "Centro", reparte(can["ingreso"], INVIERNO), reparte(can["margen"], INVIERNO), None, reparte(can["horas_campo"], INVIERNO)),
         ("Torneos de invierno", "Centro", reparte(tor["ingreso"], (10, 11)), reparte(tor["margen"], (10, 11)), reparte(tor["horas_campo"], (10, 11)), None),
         ("Servicio Magno, concierge y chef", "Magno", reparte((R26["Servicio Magno"] + R26["Chef"]) * k), 1.0, None, None),
         ("Villas y hoteles: comisiones", "Magno", reparte(R26["Villa/hotel"] * (1 + VILLA_G) ** (a - 1)), 1.0, None, None),
         ("Coches: comisiones", "Magno", reparte(jug * COCHE_PARTE * COCHE_COM), 1.0, None, None),
         ("Compraventa de propiedades", "Magno", [0] * 12, 1.0, None, None),
         ("Eventos", "Magno", [0] * 12, EVENTO_MARGEN, None, None)]
    out = []
    for n, gr, f, m, h11, h7 in L:
        mm = [x * m for x in f] if isinstance(m, float) else m
        out.append(dict(nombre=n, grupo=gr, fact=f, margen=mm, h11=h11 or [0] * 12, h7=h7 or [0] * 12))
    fact = [sum(l["fact"][i] for l in out) for i in range(12)]; mar = [sum(l["margen"][i] for l in out) for i in range(12)]
    return dict(lineas=out, fact=fact, margen=mar, F=sum(fact), Mg=sum(mar), h11=[sum(l["h11"][i] for l in out) for i in range(12)], h7=[sum(l["h7"][i] for l in out) for i in range(12)],
                clubes=sum(cl), abonados=ab1, jug=jug)

def calcular():
    v = V.calcular(); f7 = F7M.calcular()
    fijo_hitos = [v["fijo"][min(a, 3) - 1] + f7["f7"]["anual"] for a in ANOS]; fijo_cont = [v["fijo"][0] + f7["f7"]["anual"]] * 5
    A = [ano(a) for a in ANOS]
    var = V.VARIABLE_V
    res = lambda y, fj: y["Mg"] * (1 - var) - fj
    R = [dict(F=y["F"], Mg=y["Mg"], var=y["Mg"] * var, fijo_c=fc, fijo_h=fh, res_c=res(y, fc), res_h=res(y, fh)) for y, fc, fh in zip(A, fijo_cont, fijo_hitos)]
    # caja mes a mes con plantilla contenida
    caja = []; acum = 0
    for y, fc in zip(A, fijo_cont):
        for i in range(12): acum += y["margen"][i] * (1 - var) - fc / 12; caja.append(acum)
    def sens(a):
        b = res(A[a - 1], fijo_cont[a - 1]); d = lambda **k: res(ano(a, **k), fijo_cont[a - 1]) - b
        return [("Un club más", d(clubes_extra=1)), ("Un club menos", d(clubes_extra=-1)), ("Diez abonados más al servicio a distancia", d(ab_extra=10)),
                ("Jugadores individuales sin crecimiento", d(g=0)), ("Jugadores individuales creciendo un 20 % al año", d(g=0.20)),
                ("Campo de fútbol 11 a tarifa de folleto, 1.200 € la hora", d(f11=1200)),
                ("Una compraventa de propiedad", VENTA * (1 - var)), ("Un evento", EVENTO * EVENTO_MARGEN * (1 - var)), ("Cada 100.000 € más de alquiler de villas intermediado", 15000 * (1 - var))]
    return dict(A=A, R=R, caja=caja, sens={a: sens(a) for a in (1, 3, 5)}, fijo_c=fijo_cont, fijo_h=fijo_hitos, var=var,
                capital=dict(viable=v["capital"]["viable"], compacta=v["capital"]["viable"] + f7["f7"]["inversion"][1], sur=f7["viable_f7"]["inv"], dos=f7["actual"]["inv"]))

def tablas(c):
    e = lambda x: f"{x:,.0f}".replace(",", ".").replace("-", "−") + " €"; n = lambda x: f"{x:,.0f}".replace(",", "."); pc = lambda x: f"{x * 100:.0f} %"
    A, R = c["A"], c["R"]; cab = [""] + [f"Año {a}" for a in ANOS]; T = {}
    def por_linea(k):
        f = []
        for gr in ("Centro", "Magno"):
            idx = [i for i, l in enumerate(A[0]["lineas"]) if l["grupo"] == gr]
            f += [[A[0]["lineas"][i]["nombre"]] + [e(sum(y["lineas"][i][k])) for y in A] for i in idx]
            f.append([f"**{'Centro' if gr == 'Centro' else 'Agencia Magno'}**"] + ["**" + e(sum(sum(y["lineas"][i][k]) for i in idx)) + "**" for y in A])
        f.append(["**Total**"] + ["**" + e(sum(y[k if k == 'fact' else 'margen'])) + "**" for y in A]); return f
    T["fa_fact"] = (["Facturación"] + cab[1:], por_linea("fact"))
    T["fa_margen"] = (["Margen que queda"] + cab[1:], por_linea("margen"))
    T["fa_resumen"] = (cab, [
        ["Jugadores individuales", *[n(y["jug"]) for y in A]], ["Estancias de club", *[n(y["clubes"]) for y in A]], ["Abonados al servicio a distancia al cierre", *[n(y["abonados"]) for y in A]],
        ["**Facturación**", *["**" + e(r["F"]) + "**" for r in R]], ["**Margen que queda**", *["**" + e(r["Mg"]) + "**" for r in R]],
        ["Variable del equipo, 15 % del margen", *[e(-r["var"]) for r in R]],
        ["Gastos fijos con la plantilla del año 1", *[e(-r["fijo_c"]) for r in R]], ["**Resultado con la plantilla del año 1**", *["**" + e(r["res_c"]) + "**" for r in R]],
        ["Gastos fijos contratando según el plan por hitos", *[e(-r["fijo_h"]) for r in R]], ["Resultado contratando según el plan", *[e(r["res_h"]) for r in R]],
        ["Parte de los gastos fijos que cubre el margen", *[pc(r["Mg"] * (1 - c["var"]) / r["fijo_c"]) for r in R]]])
    for k, t in (("fact", "fa_mes_fact"), ("margen", "fa_mes_margen")):
        T[t] = (["Mes"] + cab[1:], [[MESES[i]] + [e(y[k][i]) for y in A] for i in range(12)] + [["**Año**"] + ["**" + e(sum(y[k])) + "**" for y in A],
                ["Gasto fijo de cada mes, plantilla del año 1"] + [e(f / 12) for f in c["fijo_c"]]])
    L1 = A[0]["lineas"]; corto = ["Campo", "Entrenador", "Gimnasio y spa", "Fisio y análisis", "Clubes", "A distancia", "Cantera", "Torneos", "Concierge", "Villas", "Coches"]
    for a in (1, 5):
        y = A[a - 1]
        T[f"fa_detalle{a}"] = (["Mes"] + corto + ["Total"], [[MESES[i]] + [n(l["fact"][i]) for l in y["lineas"][:11]] + ["**" + n(y["fact"][i]) + "**"] for i in range(12)] +
                               [["**Año**"] + ["**" + n(sum(l["fact"])) + "**" for l in y["lineas"][:11]] + ["**" + n(y["F"]) + "**"]])
    T["fa_capacidad"] = (cab, [["Fútbol 11: horas usadas en el año, de 700", *[n(sum(y["h11"])) for y in A]], ["Fútbol 11: ocupación", *[pc(sum(y["h11"]) / 700) for y in A]],
        ["Fútbol 11: mes más cargado", *[f"{MESES[y['h11'].index(max(y['h11']))]}, {n(max(y['h11']))} h de {H_MES_MAX}" for y in A]],
        ["Fútbol 7: horas usadas en el año, de 700", *[n(sum(y["h7"])) for y in A]], ["Fútbol 7: mes más cargado", *[f"{MESES[y['h7'].index(max(y['h7']))]}, {n(max(y['h7']))} h de {H_MES_MAX}" for y in A]],
        ["Semanas de ventana con club, de 20", *[n(y["clubes"]) for y in A]]])
    T["fa_sens"] = (["Si cambia una cosa, el resultado del año cambia en", "Año 1", "Año 3", "Año 5"], [[s[0], *[("+" if c["sens"][a][i][1] > 0 else "") + e(c["sens"][a][i][1]) for a in (1, 3, 5)]] for i, s in enumerate(c["sens"][1])])
    k = (1 + G); r = ES.CONCEPTO[2026]
    T["fa_supuestos"] = (["Línea", "Dato real de 2026", "Año 1", "Cómo crece", "Margen"], [
        ["Horas de campo de jugadores individuales", "63.360 €: 132 h a 480 €", "Igual que 2026", "10 % al año", "100 %: el campo es propio"],
        ["Entrenador", e(r["Entrenador"]), "Igual que 2026", "10 % al año", "30 %, supuesto"],
        ["Gimnasio y spa", e(r["Gimnasio"]), f"{JUGADORES} jugadores, {GIM_SES} sesiones a {GIM_PRECIO} €", "10 % al año", "90 %"],
        ["Fisioterapia, readaptación y análisis", "Ninguno: servicio nuevo", f"{JUGADORES} jugadores, {SALUD_SES} sesiones a {SALUD_PRECIO} €", "10 % al año", "90 %; el personal está en gastos fijos"],
        ["Clubes", "Ninguno: no hay estancias firmadas", f"2 estancias a {n(EST)} €", "2, 4, 7, 10 y 14 estancias", f"{n(EST - CL.COSTE_DIRECTO)} € por estancia"],
        ["Servicio a distancia", "Ninguno: servicio nuevo", "De 0 a 10 abonados a 500 € al mes", "10 abonados más cada año", "70 %: 150 € al mes a nutricionista y psicólogo"],
        ["Cantera en grupos", "Ninguno", "30 jugadores, 30 € por sesión, 24 semanas", "75 jugadores desde el año 3", "Tras pagar al entrenador a 40 € la hora"],
        ["Torneos de invierno", "Ninguno", "2 torneos locales", "4 locales y 2 con visitantes desde el año 3", "Tras árbitros, trofeos y sanitarios"],
        ["Servicio Magno, concierge y chef", e(r["Servicio Magno"] + r["Chef"]), "Igual que 2026", "10 % al año", "Contado entero: techo"],
        ["Villas y hoteles", e(r["Villa/hotel"]), "Igual que 2026", "20 % al año, con comercial dedicado", "Contado entero: techo"],
        ["Coches", "Ninguno", f"{pc(COCHE_PARTE)} de los jugadores, {COCHE_COM} € por alquiler", "10 % al año", "100 %"],
        ["Compraventa de propiedades", "Ninguno", "Fuera del plan", "Solo en sensibilidad: 125.000 € por venta", "100 %"],
        ["Eventos", "Ninguno separado", "Fuera del plan", "Solo en sensibilidad: 56.000 € por evento", "60 %"]])
    return T

if __name__ == "__main__":
    c = calcular(); T = tablas(c); e = lambda x: f"{x:,.0f}".replace(",", ".")
    with open(os.path.join(M.RAIZ, "presentacion", "facturacion_tablas.js"), "w", encoding="utf8") as fh:
        fh.write("window.FACT_T = " + json.dumps({k: V.html(v) for k, v in T.items()}, ensure_ascii=False) + ";\n")
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf8") as fh: fh.write("\n\n".join(f"<<{k}>>\n" + V.md(v) for k, v in T.items()))
    print("caja min", e(min(c["caja"])), "mes", c["caja"].index(min(c["caja"])) + 1, "caja fin años", [e(c["caja"][11 + 12 * i]) for i in range(5)], "capital", {k: e(x) for k, x in c["capital"].items()})
    print("estac", [round(x * 100) for x in ESTAC])
