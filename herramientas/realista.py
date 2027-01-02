"""Plan realista con las cifras fijadas por Samuel el 31/12/2026: inversión, gastos fijos, uso de campos y cuenta a diez años.
Todo sin IVA. Lo que Samuel dio como rango lleva (bajo, referencia, alto); la referencia es el punto medio salvo que él diera otra."""
import json, os, sys
import modelo as M, viable as V

e = lambda x: f"{x:,.0f}".replace(",", ".").replace("-", "−") + " €"
n = lambda x: f"{x:,.0f}".replace(",", ".")
m2 = lambda x: f"{x / 1e6:.2f}".replace(".", ",") + " M€"
rg = lambda t: f"{n(t[0])} a {n(t[2])} €"

# ---------------- inversión ----------------
SUELO = 2130000                                    # una parcela de 19.785 m² a 100 €/m², 1.978.500 €, con gastos e impuestos: dato de Samuel
F11, F7 = (450000, 550000, 700000), 210000         # por campo, listo para jugar
CAMPOS = tuple(2 * x + F7 for x in F11)
MODULOS = (1200000, 1400000, 1600000)
EQUIPO = (600000, 700000, 800000)
AGUA = 180000                                      # contingencia sin presupuesto
URBAN = (300000, 375000, 450000)
HON = (0.07, 0.095, 0.12)                          # proyecto de actuación, licencias y honorarios, sobre obra
OBRA = tuple(CAMPOS[i] + MODULOS[i] + AGUA + URBAN[i] for i in range(3))        # sin equipamiento
HONOR = tuple(OBRA[i] * HON[i] for i in range(3))
INV1 = tuple(SUELO + OBRA[i] + EQUIPO[i] + HONOR[i] for i in range(3)); INV2 = tuple(x + SUELO for x in INV1)
REF_SAMUEL = 6150000

# ---------------- gastos fijos ----------------
FIJOS = [("Mantenimiento de campos: 95.000 € por fútbol 11 y 20.000 € el fútbol 7", (210000, 210000, 210000), "Jardineros, corte, abonado, resiembra, fitosanitarios, riego, productos y maquinaria. Referencias dadas por Samuel: Las Gaunas 128.000 € y Sarriena 96.500 € al año"),
         ("Personal del centro, recepción, limpieza y vigilante nocturno", (150000, 175000, 200000), ""),
         ("Comerciales y marketing para traer clubes", (80000, 100000, 120000), ""),
         ("Luz, agua, seguros, administración, gestoría y mantenimiento de módulos", (70000, 85000, 100000), "")]
FIJO = tuple(sum(f[1][i] for f in FIJOS) for i in range(3))

# ---------------- precios y costes directos ----------------
MAGNO = 0.20
P11, P7, EXTRA, GIM = 1300 * 1.2, 380 * 1.2, 50 * 1.2, 60 * 1.2     # base de La Quinta Football Center (foto de Samuel, 31/12/2026) más 20 % Magno. El F11 sustituye a los 1.200 € de base anteriores (1.440 €)
SES, C_EXT = 588, 80
PAQ = 180                                          # paquete de club con hotel y campo, por persona y noche: Samuel, 160 a 180 €; 300 € según hotel. Se toma como precio sin IVA
HOTEL_C = 95                                       # SUPUESTO, caso medio elegido por Samuel el 2/1/2027: mitad del rango estimado (75 a 110 €) para un 4 estrellas en Marbella o Nueva Andalucía
ENT = 110 * (1 + MAGNO)
PARTIDOS, H_PARTIDO = 150 / 130, 2                 # partidos en casa por equipo: cifras públicas de Marbella Football Center; horas: supuesto
# stage: días, noches, personas, jugadores, sesiones de campo de 90 min, horas F7, días de gimnasio, entrenador, fisio, vídeo, nutrición, psicología, partidos, otros
TIPOS = {"inv": dict(nombre="Stage de invierno", dias=8, noches=7, pers=42, jug=28, f11=8 * 1.5, f7=3, gim=4, ent=4, fis=10, vid=4, nut=2, psi=1, par=PARTIDOS, otros=1700),
         "ver": dict(nombre="Pretemporada de verano", dias=10, noches=9, pers=42, jug=28, f11=10 * 1.5, f7=4, gim=5, ent=5, fis=14, vid=5, nut=3, psi=2, par=PARTIDOS, otros=2200),
         "par": dict(nombre="Parón de selecciones", dias=4, noches=3, pers=30, jug=22, f11=4 * 1.5, f7=2, gim=2, ent=2, fis=6, vid=2, nut=1, psi=0, par=0.5, otros=900)}
def paquete(t, paq=None, hc=None):
    paq = PAQ if paq is None else paq; hc = HOTEL_C if hc is None else hc
    return [("Paquete de hotel y campo, por persona y noche", t["pers"] * t["noches"], paq, hc), ("Fútbol 11 y fútbol 7 de entrenamiento: incluidos en el paquete", t["f11"] + t["f7"], 0, 0),
            ("Partidos amistosos en casa: aparte, a precio de fútbol 11", t["par"] * H_PARTIDO, P11, 0),
            ("Gimnasio con spa incluido: aparte", t["jug"] * t["gim"], GIM, GIM * 0.1), ("Entrenador Magno: aparte", t["ent"], ENT, 80),
            ("Fisioterapia", t["fis"], 120, C_EXT), ("Videoanálisis", t["vid"], 190, C_EXT), ("Nutrición", t["nut"], 120, C_EXT), ("Psicología", t["psi"], 120, C_EXT),
            ("Limpieza, lavandería y refuerzo", 1, 0, t["otros"])]
fact = lambda t, *a: sum(q * p for _, q, p, _ in paquete(t, *a)); coste = lambda t, *a: sum(q * c for _, q, _, c in paquete(t, *a)); h11 = lambda t: t["f11"] + t["par"] * H_PARTIDO

# ---------------- uso de campos ----------------
DIAS_INV, DESCANSO = 90, 2
CAP_INV = tuple(2 * DIAS_INV // (d + DESCANSO) for d in (10, 8, 7))     # stages por trimestre en dos campos, con stages de 10, 8 y 7 días
# ---------------- rampa a diez años ----------------
ANOS = range(1, 11)
INV_ST = [5, 7, 9, 11, 12, 13, 14, 14, 14, 14]     # año 1: 5 clubes, cifra de Samuel; techo de 14, el mínimo de los 14 a 18 que admiten los campos
VER_ST = [0, 1, 1, 1, 2, 2, 2, 2, 2, 2]             # pretemporadas de verano
PAR_ST = [1, 1, 2, 2, 2, 3, 3, 3, 3, 3]             # parones de selecciones
BASE, BASE_MG = 110919, 91759                       # facturado por Samuel en 2026 y margen que quedaría en campo propio
EQ_F = [29532, 81213, 155043, 199341, 221490]; EQ_M = [26155, 71927, 137316, 176549, 196165]      # tres personas más, de herramientas/facturacion.py
AGENCIA = 58000                                     # lo que una agencia como Magno alquiló en 2026, según Samuel
AGENCIAS = [1, 1, 2, 2, 2, 3, 3, 3, 3, 3]
H_SUELTO = [20, 40, 60, 80, 100, 100, 100, 100, 100, 100]      # horas de fútbol 11 suelto: máximo 100 al año
SERV_F = [80605, 120908, 178482, 213028, 230300]; SERV_M = [32340, 48510, 71610, 85470, 92400]   # fisio, nutrición, psicología y vídeo a jugadores, de facturacion.py
GIM_F = [806, 2218, 4234, 5443, 6048]               # accesos sueltos de gimnasio con spa

def ano(a, *k):
    i = a - 1; j = min(i, 4); T = TIPOS
    fi = INV_ST[i] * fact(T["inv"], *k); fv = VER_ST[i] * fact(T["ver"], *k) + PAR_ST[i] * fact(T["par"], *k)
    ci = INV_ST[i] * coste(T["inv"], *k); cv = VER_ST[i] * coste(T["ver"], *k) + PAR_ST[i] * coste(T["par"], *k)
    alq = AGENCIAS[i] * AGENCIA; ses = BASE + EQ_F[j]; f11 = H_SUELTO[i] * P11; serv = SERV_F[j] + GIM_F[j]
    cd = ci + cv + (ses - BASE_MG - EQ_M[j]) + (SERV_F[j] - SERV_M[j]) + GIM_F[j] * 0.1
    F = fi + fv + alq + ses + f11 + serv
    return dict(inv=fi, ver=fv, alq=alq, ses=ses, f11=f11, serv=serv, F=F, cd=cd, Mg=F - cd, fijo=FIJO[1], b=F - cd - FIJO[1],
                h11=INV_ST[i] * h11(T["inv"]) + VER_ST[i] * h11(T["ver"]) + PAR_ST[i] * h11(T["par"]) + H_SUELTO[i], st=(INV_ST[i], VER_ST[i], PAR_ST[i]))

def calcular(*k):
    Y = [ano(a, *k) for a in ANOS]; ac = 0
    for y in Y: ac += y["b"]; y["ac"] = ac
    mad = Y[-1]; r = mad["Mg"] / mad["F"]                      # margen sobre facturación con la mezcla del año maduro
    inv = INV1[1]
    um = [("No perder", 0), ("8 % anual al inversor", inv * 0.08), ("Recuperar la inversión en 10 años", inv / 10)]
    umb = [dict(nombre=k, b=b, F=(FIJO[1] + b) / r, ano=next((a for a, y in zip(ANOS, Y) if y["b"] >= b), None)) for k, b in um]
    return dict(Y=Y, r=r, inv=inv, umb=umb, retorno=next((a for a, y in zip(ANOS, Y) if y["ac"] >= inv), None))

def tablas(c):
    PN = sum(n_ * TIPOS[k]["pers"] * TIPOS[k]["noches"] for k, n_ in zip(("inv", "ver", "par"), (INV_ST[-1], VER_ST[-1], PAR_ST[-1])))
    T = {}; Y = c["Y"]; K = list(TIPOS); P = {k: paquete(TIPOS[k]) for k in K}
    r3 = lambda t: [e(x) for x in t]
    T["re_inversion"] = (["Partida, sin IVA", "Bajo", "Referencia", "Alto", "De dónde sale"], [
        ["Suelo: una parcela de 19.785 m² a 100 €/m², con gastos e impuestos", *[e(SUELO)] * 3, "Samuel: 1.978.500 € más gastos"],
        ["Dos campos de fútbol 11 de césped natural, nivel Marbella Football Center", *r3([2 * x for x in F11]), "Samuel: 550.000 € por campo, de 450.000 a 700.000 €"],
        ["Un campo de fútbol 7 de césped natural", *[e(F7)] * 3, "Samuel"],
        ["Módulos de calidad: vestuarios, gimnasio, spa nórdico, fisioterapia, oficinas, sala de análisis y caseta del vigilante", *r3(MODULOS), "Samuel: 1,2 a 1,6 M€"],
        ["Equipamiento de gimnasio y fisioterapia, cámaras y dron", *r3(EQUIPO), "Samuel: 600.000 a 800.000 €"],
        ["Agua regenerada de ACOSOL: contingencia", *[e(AGUA)] * 3, "Estimación sin presupuesto"],
        ["Aparcamiento, perímetro, muro de árboles, accesos y urbanización", *r3(URBAN), "Samuel: 300.000 a 450.000 €"],
        ["Proyecto de actuación, licencias y honorarios: 7 %, 9,5 % y 12 % de la obra", *r3(HONOR), "Samuel: 7 a 12 % de la obra; calculado sobre campos, módulos, agua y urbanización"],
        ["**Total con una parcela**", *["**" + e(x) + "**" for x in INV1], "Suma entera de las partidas"],
        ["**Total con las dos parcelas**", *["**" + e(x) + "**" for x in INV2], "Una parcela más, 2.130.000 €"]])
    T["re_parcelas"] = (["", "Una parcela comprada y opción sobre la otra", "Dos parcelas compradas"], [
        ["Suelo", e(SUELO), e(2 * SUELO)], ["Inversión de referencia", e(INV1[1]), e(INV2[1])], ["Rango", f"{m2(INV1[0])} a {m2(INV1[2])}", f"{m2(INV2[0])} a {m2(INV2[2])}"],
        ["8 % anual al inversor", e(INV1[1] * 0.08), e(INV2[1] * 0.08)], ["Beneficio al año para recuperar en 10 años", e(INV1[1] / 10), e(INV2[1] / 10)],
        ["Suelo sobre la inversión", f"{100 * SUELO / INV1[1]:.0f} %", f"{100 * 2 * SUELO / INV2[1]:.0f} %"],
        ["Dónde van los campos", "Un fútbol 11 y los módulos en la parcela comprada; el segundo fútbol 11 y el fútbol 7, en la parcela con opción", "Igual, todo sobre suelo propio"],
        ["Lo que hay que cerrar", "La opción tiene que dar derecho a usar la segunda parcela desde el primer día: su prima o su renta no constan y no están sumadas", "Nada más"]])
    T["re_fijos"] = (["Gasto fijo al año, sin IVA", "Bajo", "Referencia", "Alto", "Nota"], [[f[0], *r3(f[1]), f[2]] for f in FIJOS] + [["**Total**", *["**" + e(x) + "**" for x in FIJO], ""]])
    T["re_uso"] = (["Uso de los campos sin reventarlos", "Cifra", "De dónde sale"], [
        ["Clubes a la vez, caso base", "2", "Un club por fútbol 11 y día; el fútbol 7, para calentar, porteros y trabajo reducido"],
        ["Tercer club", "Solo rotando", "Con desgaste y menos privacidad: fuera del caso base"],
        ["Stages en enero, febrero y marzo", f"{CAP_INV[0]} a {CAP_INV[2]}", f"90 días, dos campos, stages de 7 a 10 días y {DESCANSO} días de descanso y arreglo entre uno y otro. Samuel: 14 a 18"],
        ["Stages de invierno del plan en el año maduro", n(INV_ST[-1]), "Por debajo del máximo, para tener campo perfecto en las fechas buenas"],
        ["Verano y parones de selecciones", f"{VER_ST[-1] + PAR_ST[-1]} al año", "Samuel: 4 a 6"],
        ["Horas de fútbol 11 usadas al año, entre los dos campos", n(Y[-1]["h11"]), f"{n(Y[-1]['h11'] / 2)} por campo: lejos de las 700 que admite un césped bien mantenido"],
        ["Alquiler suelto de fútbol 11", "100 horas al año como máximo", "Solo fuera de fechas de clubes"],
        ["Sesiones individuales", "En medio fútbol 7", "No tocan el fútbol 11"]])
    fila = lambda i: [P["inv"][i][0], e(P["inv"][i][2]) if P["inv"][i][2] else "–", *[x for k in K for x in (e(P[k][i][1] * P[k][i][2]), e(P[k][i][1] * (P[k][i][2] - P[k][i][3])))]]
    T["re_stage"] = (["Sin IVA", "Precio", *[x for k in K for x in (TIPOS[k]["nombre"] + ": facturación", "Margen")]], [
        ["Días, noches y personas", "", *[x for k in K for x in (f"{TIPOS[k]['dias']} días, {TIPOS[k]['noches']} noches, {TIPOS[k]['pers']} personas", "")]], *[fila(i) for i in range(10)],
        ["**Paquete completo**", "", *[x for k in K for x in ("**" + e(fact(TIPOS[k])) + "**", "**" + e(fact(TIPOS[k]) - coste(TIPOS[k])) + "**")]],
        ["Coste de hotel supuesto, a 95 € por persona y noche", "", *[x for k in K for x in (e(TIPOS[k]["pers"] * TIPOS[k]["noches"] * HOTEL_C), "")]],
        ["Margen sobre lo facturado", "", *[x for k in K for x in ("", f"{100 * (1 - coste(TIPOS[k]) / fact(TIPOS[k])):.0f} %")]],
        ["Horas de fútbol 11", "", *[x for k in K for x in (f"{h11(TIPOS[k]):.1f}".replace(".", ",") + " h", "")]]])
    cab = ["Sin IVA"] + [f"Año {a}" for a in ANOS]; row = lambda t, k, s=1: [t] + [e(s * y[k]) for y in Y]
    T["re_diez"] = (cab, [
        ["Stages de invierno / verano / parones", *[" / ".join(str(x) for x in y["st"]) for y in Y]],
        row("Clubes de invierno", "inv"), row("Clubes de verano y parones", "ver"), row("Alquileres de mayo y junio: academias y agencias", "alq"), row("Sesiones individuales de Magno", "ses"),
        row("Alquiler suelto de fútbol 11", "f11"), row("Servicios: gimnasio y spa, fisioterapia, nutrición, psicología y videoanálisis", "serv"),
        ["**Facturación**", *["**" + e(y["F"]) + "**" for y in Y]], row("Costes directos", "cd", -1), ["**Margen**", *["**" + e(y["Mg"]) + "**" for y in Y]], row("Gastos fijos", "fijo", -1),
        ["**Beneficio antes de impuestos**", *["**" + e(y["b"]) + "**" for y in Y]], row("Beneficio acumulado", "ac"),
        ["Beneficio sobre la inversión de " + m2(c["inv"]), *[f"{100 * y['b'] / c['inv']:.1f} %".replace(".", ",").replace("-", "−") for y in Y]]])
    sam = {"No perder": 1100000, "8 % anual al inversor": 2040000, "Recuperar la inversión en 10 años": 2280000}
    T["re_umbral"] = (["Objetivo", "Beneficio al año", "Facturación necesaria, cálculo entero", "Cifra de Samuel", "Cuándo lo alcanza el plan"], [
        [u["nombre"], e(u["b"]), e(u["F"]), e(sam[u["nombre"]]), f"Año {u['ano']}" if u["ano"] else "No lo alcanza en diez años"] for u in c["umb"]] + [
        ["Inversión recuperada con el beneficio acumulado", e(c["inv"]), "", "", f"Año {c['retorno']}" if c["retorno"] else f"No en diez años: acumula {e(Y[-1]['ac'])}, el {100 * Y[-1]['ac'] / c['inv']:.0f} %. Al ritmo del año 10, en el año {10 + -(-(c['inv'] - Y[-1]['ac']) // Y[-1]['b']):.0f}"]])
    ramp = [900000, 1200000, 1500000, 1800000, 2050000]
    T["re_dif"] = (["Dónde mi cálculo entero difiere del de Samuel", "Samuel", "Cálculo entero", "Por qué"], [
        ["Inversión con una parcela", "6,15 M€; de 5,8 a 6,5 M€", f"{m2(INV1[1])}; de {m2(INV1[0])} a {m2(INV1[2])}", "La suma de las partidas en su punto medio da 6.095.000 € sin honorarios; con el 9,5 % de honorarios sube 310.175 €. El extremo alto sale de sumar todos los altos a la vez"],
        ["Inversión con dos parcelas", "7,9 a 8,6 M€", f"{m2(INV2[1])}; de {m2(INV2[0])} a {m2(INV2[2])}", "Lo mismo, más 2.130.000 €"],
        ["Facturación para no perder", "1.100.000 €", e(c["umb"][0]["F"]), f"El margen sobre lo facturado es el {100 * c['r']:.0f} %, con el hotel supuesto a 95 €"],
        ["Facturación del año 1", "900.000 €", e(Y[0]["F"]), f"Con 5 clubes de invierno a 180 € por persona y noche. Cada club de invierno factura {e(fact(TIPOS['inv']))}"],
        *[[f"Facturación del año {a}", e(ramp[a - 1]), e(Y[a - 1]["F"]), "Mismos stages; el paquete a 180 € factura menos que hotel y campo por separado"] for a in (2, 3, 4, 5)],
        ["Facturación de los años 6 a 10", "2,2 a 2,4 M€", e(Y[-1]["F"]), "Techo de 14 stages de invierno y 100 horas de alquiler suelto, para no reventar los campos"]])
    T["re_confirmar"] = (["Falta confirmar", "Qué se usa mientras tanto", "Cuánto mueve"], [
        ["Tarifa real de hotel por persona y noche: Samuel no la tiene cerrada", "95 € de coste, supuesto, dentro de un paquete de 180 €", f"Es lo que más mueve: cada 10 € son {e(10 * PN)} al año en el año maduro"],
        ["Precio del paquete: 160, 180 o 300 € según hotel, y si lleva o no el 20 % de Magno encima", "180 €, sin IVA y sin recargo", f"Cada 10 € son {e(10 * PN)} al año"],
        ["Comidas: dentro o fuera del paquete", "Fuera: ni ingreso ni coste", "Si van dentro sin subir precio, salen del margen"],
        ["Coste del psicólogo por sesión", "Sin confirmar: 80 € como marcador", "Poco"],
        ["Cuántas sesiones llevan jugador extra, a 60 €", "No sumado", "Precio confirmado; falta el número de sesiones"],
        ["Clubes al año en Marbella Football Center: 60 a 100 según Samuel", f"{INV_ST[-1] + VER_ST[-1] + PAR_ST[-1]} stages en el año maduro", f"Sería del {100 * 19 / 100:.0f} al {100 * 19 / 60:.0f} % de ese mercado: cuota alta para un centro nuevo"],
        ["Titular y tensión de la línea eléctrica", "Fuera del presupuesto", "De 8.000 € a 2 M€ según escenario: sección de riesgos"],
        ["Agua de ACOSOL: caudal, punto de entrega y coste de la acometida", "180.000 € de contingencia", "Sin agua no hay césped natural"],
        ["Derecho de uso de la segunda parcela si solo se compra una", "No sumado", "Sin él no caben el segundo fútbol 11 ni el fútbol 7"],
        ["Clubes firmados", "Ninguno hoy", "Cada stage de invierno deja " + e(fact(TIPOS["inv"]) - coste(TIPOS["inv"]))],
        ["Agencias y academias que alquilen en mayo y junio", "De 1 a 3, a 58.000 € cada una", "La única referencia es lo que Magno alquiló en 2026, según Samuel"],
        ["Lo que no está en los gastos fijos", "Sueldo de dirección, reposición del césped y de equipos, impuestos, IVA y coste de financiación", "No dados por Samuel: no se han añadido"]])
    T["re_precios"] = (["Precio", "Base La Quinta Football Center", "Con 20 % Magno, sin IVA", "Con 21 % IVA", "Nota"], [
        ["Fútbol 7, 60 minutos, máximo 5 jugadores", "380 €", "456 €", "551,76 €", "Confirmado por Samuel"],
        ["Jugador extra por hora, hasta 10 jugadores", "50 €", "60 €", "72,60 €", "Confirmado; no sumado en la cuenta"],
        ["Fútbol 11, 60 minutos", "1.300 €", "1.560 €", "1.887,60 €", "Sustituye a los 1.200 € de base de Marbella Football Center (1.440 €) usados hasta ahora"],
        ["Gimnasio con spa incluido, por persona y día", "60 €", "72 €", "87,12 €", "Los entrenadores no pagan"],
        ["Paquete de club con hotel y campo, por persona y noche", "", "160 a 180 €; 300 € según hotel", "", "Samuel. Sin amistosos, autobús ni nada más; comidas sin confirmar"],
        ["Sesión individual de 90 minutos, hasta 4 jugadores", "", "588 €", "711,48 €", "Sin cambio"],
        ["Condiciones de La Quinta, solo como referencia", "", "", "", "Horario de 9:00 a 19:00; pago 48 horas antes, sin reembolso por cancelación"]])
    # escenarios de paquete, del más bajo (180 €, Samuel) hacia arriba; costes de hotel: ESTIMACIÓN sin tarifa, doble con pensión completa
    casos = [("**Caso de la cuenta: paquete a 180 € y hotel a 95 €, medio**", 180, 95), ("Caso prudente anterior: paquete a 180 € y hotel a 120 €", 180, 120),
             ("1. Paquete a 180 €. Hotel de 3 o 4 estrellas en Estepona o Mijas, a 65 €", 180, 65), ("1. Mismo paquete, hotel a 90 €", 180, 90),
             ("2. Paquete a 200 €. Hotel de 4 estrellas en Marbella o Nueva Andalucía, a 75 €", 200, 75), ("2. Mismo paquete, hotel a 110 €", 200, 110),
             ("3. Paquete a 250 €. Hotel de 4 estrellas superior, zona de La Quinta, a 130 €", 250, 130), ("3. Mismo paquete, hotel a 165 €", 250, 165),
             ("4. Paquete a 300 €. Hotel de 5 estrellas, a 165 €", 300, 165), ("4. Mismo paquete, hotel a 200 €", 300, 200)]
    def fh(t, paq, hc):
        k = calcular(paq, hc); Yk = k["Y"]; o = next((a for a, y in zip(ANOS, Yk) if y["b"] >= k["inv"] * 0.08), None)
        return [t, e((paq - hc) * 42 * 7), e(Yk[0]["b"]), e(Yk[-1]["F"]), e(Yk[-1]["b"]), f"Año {o}" if o else "No en diez años", f"{100 * Yk[-1]['ac'] / k['inv']:.0f} %"]
    T["re_hotel"] = (["Según precio del paquete y coste del hotel, por persona y noche", "Margen de hotel y campo en un stage de invierno", "Beneficio del año 1", "Facturación del año 10", "Beneficio del año 10", "Cubre el 8 % del inversor", "Inversión recuperada en 10 años"], [fh(*x) for x in casos])
    return T

if __name__ == "__main__":
    c = calcular(); T = tablas(c)
    with open(os.path.join(M.RAIZ, "presentacion", "realista_tablas.js"), "w", encoding="utf8") as fh:
        fh.write("window.REAL_T = " + json.dumps({k: V.html(v) for k, v in T.items()}, ensure_ascii=False) + ";\n")
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf8") as fh: fh.write("\n\n".join("<<" + k + ">>\n" + V.md(v) for k, v in T.items()))
    print("inv", [n(x) for x in INV1], "fijo", FIJO, "r", round(c["r"], 3), [n(y["F"]) for y in c["Y"]], [n(y["b"]) for y in c["Y"]], n(c["Y"][-1]["ac"]))
