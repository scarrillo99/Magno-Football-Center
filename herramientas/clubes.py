"""Estancias de clubes con fútbol 11 y fútbol 7: capacidad, calendario de ventanas y facturación a cinco años.
Todo lo que no es dato real es supuesto de plan, marcado. No es una previsión. € sin IVA."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelo as M, viable as V, f7 as F7M, invierno as INV, escenario_equipo as ES

# ---- tarifas ----
TARIFAS = {"Marbella Football Center": dict(f11=1200, f7=350, gim=60), "La Quinta": dict(f11=1300, f7=380, gim=60)}   # folletos de sesiones individuales, por hora
REAL_F11 = 480                                  # €/h facturados por Magno en 2026 (132 h)
PRUD = dict(f11=REAL_F11, f7=round(REAL_F11 * 350 / 1200), gim=30)
# ---- una estancia tipo: supuestos ----
DIAS, NOCHES, GRUPO, JUGADORES = 7, 6, 35, 25
H_F11, H_F7 = 10, 3                             # horas de campo por estancia: 5 sesiones de 2 h en fútbol 11; calentamiento y porteros en fútbol 7
GIM_SES, SPA_SES, SPA_PRECIO = 2, 2, 30         # sesiones por jugador; spa a precio propio
VIDEO_SES, VIDEO_PRECIO = 5, 200                # sesiones grabadas con cámaras y dron
SERVICIO = 3000                                 # servicio Magno por estancia: traslados, lavandería, agua, coordinación
HOTEL_NOCHE, COM_HOTEL = 150, 0.10              # €/persona y noche en pensión completa; comisión de hotel
COCHES = 300                                    # comisión por coches del cuerpo técnico
COSTE_DIRECTO = 1500                            # limpieza, lavandería y refuerzo por estancia

def estancia(t):
    f = [("Fútbol 11", f"{H_F11} h", H_F11 * t["f11"]), ("Fútbol 7", f"{H_F7} h", H_F7 * t["f7"]),
         ("Gimnasio", f"{JUGADORES} jugadores, {GIM_SES} sesiones", JUGADORES * GIM_SES * t["gim"]),
         ("Spa nórdico y recuperación", f"{JUGADORES} jugadores, {SPA_SES} sesiones a {SPA_PRECIO} €", JUGADORES * SPA_SES * SPA_PRECIO),
         ("Vídeo y dron de los entrenamientos", f"{VIDEO_SES} sesiones a {VIDEO_PRECIO} €", VIDEO_SES * VIDEO_PRECIO),
         ("Servicio Magno: traslados, lavandería y coordinación", "1 estancia", SERVICIO),
         ("Comisión de hotel", f"{GRUPO} personas, {NOCHES} noches a {HOTEL_NOCHE} €; comisión del {COM_HOTEL * 100:.0f} %", GRUPO * NOCHES * HOTEL_NOCHE * COM_HOTEL),
         ("Comisión de coches", "", COCHES)]
    return f, sum(x[2] for x in f)

# ---- capacidad ----
CAP_H = 700                                     # horas al año por campo de césped natural
VENTANAS = [("Enero a marzo: parón de invierno y concentraciones", 13), ("Parones de selecciones de septiembre, octubre y noviembre", 3), ("Pretemporada de verano, julio y primeros de agosto", 4)]
SEMANAS_VENTANA = sum(s for _, s in VENTANAS)
# clubes a la vez: (fase, recomendado con campo en exclusiva, máximo por turnos de mañana y tarde)
A_LA_VEZ = [("Fase 1: un fútbol 11 y el fútbol 7", 1, 2), ("Fase 2: dos fútbol 11 y el fútbol 7", 2, 4)]
# ---- plan de acogida: estancias por año y por ventana (invierno, parones, verano). Fase 2 en el año 4: supuesto ----
PLAN = [(1, (2, 0, 0)), (2, (3, 1, 0)), (3, (5, 1, 1)), (4, (7, 2, 1)), (5, (9, 3, 2))]
FASE2_DESDE = 4
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
REPARTO = {1: {0: 1, 1: 1}, 3: {0: 2, 1: 2, 2: 1, 9: 1, 6: 1}, 5: {0: 3, 1: 3, 2: 3, 8: 1, 9: 1, 10: 1, 6: 2}}   # estancias por mes en los años 1, 3 y 5
ESC_INV = {1: 0, 2: 0, 3: 1, 4: 1, 5: 1}        # escenario de cantera y torneos por año: prudente los dos primeros, base después

def calcular():
    fol, tf = estancia(TARIFAS["Marbella Football Center"]); pru, tp = estancia(PRUD); lq, tl = estancia(TARIFAS["La Quinta"])
    v = V.calcular(); f7 = F7M.calcular(); act = M.calcular()
    fijo1 = v["fijo"][0] + f7["f7"]["anual"]
    extra2 = act["mant2"] - act["mant1"] + act["repo"] * 0.6
    real = v["margen_real"]
    anos = []
    for a, (inv, par, ver) in PLAN:
        n = inv + par + ver; e = ESC_INV[a]
        can, tor = INV.RES_C[e], INV.RES_T[e]
        campos = 2 if a >= FASE2_DESDE else 1
        fijo = fijo1 + (extra2 if campos == 2 else 0)
        m_pru = n * (tp - COSTE_DIRECTO); m_fol = n * (tf - COSTE_DIRECTO)
        otros = real + can["margen"] + tor["margen"]
        h11 = n * H_F11 + 132 + tor["horas_campo"]; h7 = n * H_F7 + can["horas_campo"]
        anos.append(dict(ano=a, n=n, inv=inv, par=par, ver=ver, campos=campos, fact_fol=n * tf, fact_pru=n * tp, m_fol=m_fol, m_pru=m_pru, real=real, cantera=can["margen"], torneos=tor["margen"],
                         total_pru=m_pru + otros, total_fol=m_fol + otros, fijo=fijo, cob_pru=(m_pru + otros) / fijo, cob_fol=(m_fol + otros) / fijo, h11=h11, h7=h7, cap11=CAP_H * campos,
                         falta=fijo - (m_pru + otros) * (1 - V.VARIABLE_V)))
    # ocupación por mes
    cuota = v["estacional"]["cuota"]; ind = [132 * c for c in cuota]
    sem_cantera = [4, 4, 4, 0, 0, 0, 0, 0, 0, 4, 4, 4]                 # 24 semanas de octubre a marzo
    mes = []
    for i, m in enumerate(MESES):
        fila = dict(mes=m, clubes=[REPARTO[a].get(i, 0) for a in (1, 3, 5)], ind=ind[i], cantera=sem_cantera[i] * 10, torneo=(48 if i in (10, 11) else 0))
        fila["h11_y5"] = fila["clubes"][2] * H_F11 + ind[i] + fila["torneo"]; fila["h7_y5"] = fila["clubes"][2] * H_F7 + fila["cantera"]
        mes.append(fila)
    cap = dict(semanas=SEMANAS_VENTANA, f1=(SEMANAS_VENTANA * 1, SEMANAS_VENTANA * 2), f2=(SEMANAS_VENTANA * 2, SEMANAS_VENTANA * 4), techo_h=(CAP_H - 132) // H_F11)
    return dict(fol=fol, tf=tf, pru=pru, tp=tp, tl=tl, anos=anos, mes=mes, cap=cap, fijo1=fijo1, extra2=extra2,
                inv=dict(dos=f7["actual"]["inv"], una_sur=f7["viable_f7"]["inv"], compacta=v["capital"]["viable"] + f7["f7"]["inversion"][1], viable=v["capital"]["viable"], actual=v["capital"]["actual"], f7=f7["f7"]["inversion"][1], f7_anual=f7["f7"]["anual"]))

def tablas(c):
    e = lambda x: f"{x:,.0f}".replace(",", ".").replace("-", "−") + " €"; n = lambda x: f"{x:,.0f}".replace(",", "."); pc = lambda x: f"{x * 100:.0f} %"
    T = {}
    T["cl_estancia"] = (["Una estancia de club: 7 días, 6 noches, 35 personas", "Supuesto", "A tarifa de folleto de Marbella Football Center", "Prudente: precio real facturado en 2026"],
                        [[a[0], a[1], e(a[2]), e(b[2])] for a, b in zip(c["fol"], c["pru"])] + [["**Facturación por estancia**", "", "**" + e(c["tf"]) + "**", "**" + e(c["tp"]) + "**"],
                         ["Coste directo: limpieza, lavandería y refuerzo", "", e(COSTE_DIRECTO), e(COSTE_DIRECTO)], ["**Margen por estancia**", "", "**" + e(c["tf"] - COSTE_DIRECTO) + "**", "**" + e(c["tp"] - COSTE_DIRECTO) + "**"]])
    T["cl_capacidad"] = (["Clubes a la vez en el centro", "Recomendado, con campo en exclusiva", "Máximo, por turnos de mañana y tarde", "Estancias al año en las 20 semanas de ventana"],
                         [[A_LA_VEZ[0][0], "1 club", "2 clubes", f"{c['cap']['f1'][0]} a {c['cap']['f1'][1]}"], [A_LA_VEZ[1][0], "2 clubes", "4 clubes", f"{c['cap']['f2'][0]} a {c['cap']['f2'][1]}"]])
    T["cl_anos"] = (["", "Año 1", "Año 2", "Año 3", "Año 4", "Año 5"], [
        ["Campos", *[("2 fútbol 11 y fútbol 7" if a["campos"] == 2 else "1 fútbol 11 y fútbol 7") for a in c["anos"]]],
        ["Estancias de club", *[n(a["n"]) for a in c["anos"]]],
        ["En invierno / en parones / en verano", *[f"{a['inv']} / {a['par']} / {a['ver']}" for a in c["anos"]]],
        ["Facturación de clubes a tarifa de folleto", *[e(a["fact_fol"]) for a in c["anos"]]],
        ["Facturación de clubes, prudente", *[e(a["fact_pru"]) for a in c["anos"]]],
        ["Margen de clubes, prudente", *[e(a["m_pru"]) for a in c["anos"]]],
        ["Jugadores individuales: margen real de 2026, sin crecimiento", *[e(a["real"]) for a in c["anos"]]],
        ["Cantera en grupos, invierno", *[e(a["cantera"]) for a in c["anos"]]],
        ["Torneos de invierno", *[e(a["torneos"]) for a in c["anos"]]],
        ["**Margen del centro, prudente**", *["**" + e(a["total_pru"]) + "**" for a in c["anos"]]],
        ["Margen del centro con clubes a tarifa de folleto", *[e(a["total_fol"]) for a in c["anos"]]],
        ["Gastos fijos con la plantilla del año 1", *[e(a["fijo"]) for a in c["anos"]]],
        ["Parte de los gastos fijos que cubre el centro, prudente", *[pc(a["cob_pru"]) for a in c["anos"]]],
        ["**Lo que debe aportar la agencia para no perder**", *["**" + e(a["falta"]) + "**" for a in c["anos"]]],
        ["Horas de fútbol 11 usadas, de su capacidad", *[f"{n(a['h11'])} de {n(a['cap11'])}" for a in c["anos"]]],
        ["Horas de fútbol 7 usadas, de 700", *[n(a["h7"]) for a in c["anos"]]]])
    T["cl_meses"] = (["Mes", "Qué toca", "Estancias año 1", "Año 3", "Año 5", "Jugadores individuales, horas", "Cantera, horas en fútbol 7", "Torneos, horas", "Fútbol 11 en el año 5, horas", "Fútbol 7 en el año 5, horas"],
                     [[m["mes"], Q[i], n(m["clubes"][0]) if m["clubes"][0] else "", n(m["clubes"][1]) if m["clubes"][1] else "", n(m["clubes"][2]) if m["clubes"][2] else "", n(m["ind"]), n(m["cantera"]) if m["cantera"] else "", n(m["torneo"]) if m["torneo"] else "", n(m["h11_y5"]), n(m["h7_y5"])] for i, m in enumerate(c["mes"])])
    i = c["inv"]
    T["cl_inversion"] = (["Dónde va el fútbol 7 en la primera fase", "Inversión de la fase 1", "Condición"], [
        ["Dos parcelas compradas, fútbol 7 en la parcela sur", e(i["dos"]), "Es la versión actual más 227.633 €"],
        ["Una parcela, ejerciendo ya la opción sobre la sur", e(i["una_sur"]), "Versión viable más la parcela sur y el fútbol 7"],
        ["Una parcela con distribución compacta", e(i["compacta"]), "Aparcamiento bajo la línea eléctrica, a confirmar con la distribuidora y Urbanismo; rehacer la implantación"]])
    return T

Q = ["Clubes: parón de invierno", "Clubes: parón de invierno", "Clubes y parón de selecciones", "Descanso y renovación del césped", "Jugadores individuales", "Jugadores individuales: mes más fuerte", "Jugadores individuales y pretemporadas",
     "Renovación del césped", "Parón de selecciones", "Parón de selecciones; empieza la cantera", "Parón de selecciones; torneos", "Torneos y cantera"]

if __name__ == "__main__":
    c = calcular(); T = tablas(c); e = lambda x: f"{x:,.0f}".replace(",", ".")
    with open(os.path.join(M.RAIZ, "presentacion", "clubes_tablas.js"), "w", encoding="utf8") as fh:
        fh.write("window.CLUBES_T = " + json.dumps({k: V.html(v) for k, v in T.items()}, ensure_ascii=False) + ";\n")
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf8") as fh: fh.write("\n\n".join(f"<<{k}>>\n" + V.md(v) for k, v in T.items()))
    print("estancia", e(c["tf"]), e(c["tp"]), "La Quinta", e(c["tl"]), "fijo1", e(c["fijo1"]), "extra2", e(c["extra2"]), c["cap"], {k: e(x) for k, x in c["inv"].items()})
