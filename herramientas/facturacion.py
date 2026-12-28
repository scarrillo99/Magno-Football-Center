"""Facturación, margen, gastos y punto de equilibrio, año 1 a 5 y mes a mes.
Base: facturación real de Magno (Samuel solo) y precios decididos por Samuel. Lo demás es supuesto visible. No es una previsión. € sin IVA."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelo as M, viable as V, invierno as INV, escenario_equipo as ES

MESES = ES.MESES; ANOS = (1, 2, 3, 4, 5); IVA = 0.21; MAGNO = 0.20
# ---- datos reales ----
REAL = ES.REAL; R26 = ES.CONCEPTO[2026]; FACTURAS = {2025: 28, 2026: 36}
HORAS_2026 = (132, 176)                         # horas de campo vendidas en 2026, según Samuel
_t = [a + b for a, b in zip(REAL[2025], REAL[2026])]; ESTAC = [x / sum(_t) for x in _t]
# ---- precios decididos por Samuel ----
S_CAMPO, S_ENTRENADOR, S_COSTE = 380, 110, 80   # sesión de 90 minutos, hasta 4 jugadores; el entrenador cobra 80 €
SESION = (S_CAMPO + S_ENTRENADOR) * (1 + MAGNO) # 588
EXTRA = 50                                      # jugador extra; duda: si lleva también el 20 %
F11 = 1200 * (1 + MAGNO)                        # 1.440 €/h
GIM = 60 * (1 + MAGNO)                          # 72 € por persona y día, spa incluido
F7_PELADO = 350                                 # folleto; Samuel no ha fijado si lleva el 20 %
FOLLETO = ["Horario de 9:00 a 19:00", "Fútbol 11: 1.200 € más 21 % de IVA por 60 minutos", "Fútbol 7: 350 € más 21 % de IVA por 60 minutos, máximo 5 jugadores; jugador extra, 50 € más IVA por hora, hasta un máximo de 10",
           "Gimnasio: 60 € más 21 % de IVA por persona y día; los entrenadores no pagan; spa incluido", "El pago se hace 48 horas antes del entrenamiento y no se devuelve en caso de cancelación"]
# ---- una persona como Samuel, a la tarifa nueva ----
SES_U = round(sum(HORAS_2026) / 2 / 1.5)        # 103 sesiones: 154 h de campo de 2026 en sesiones de 90 minutos (88 a 117)
RAMPA = (0.4, 0.7, 1.0)                         # supuesto: parte del volumen de Samuel que alcanza una persona nueva en su año 1, 2 y 3
ENTRADA = (1, 2, 3)                             # año en que entra cada una de las tres personas
FIJO_PERSONA = 24000 * ES.SS                    # supuesto: 24.000 € brutos de fijo más cotización; más el variable
VARIABLE = V.VARIABLE_V
ACCESOS_U = 28                                  # accesos de gimnasio por persona y año: los 2.000 € reales de 2026 a 72 €
AJ_2026, ROGON_2025 = 56000, 44390.06           # mayores clientes: evento de Anthony Joshua, 67.760 € con IVA; Rogon, según el control financiero
M_ENTRENADOR = (S_ENTRENADOR - S_COSTE) / S_ENTRENADOR   # el entrenador cobra 80 de cada 110 €
JUG_U = 70                                      # "más de 70 clientes cada verano": dato de Samuel
# ---- clubes ----
CLUBES = {1: {0: 1, 1: 1}, 2: {0: 1, 1: 1, 2: 1, 9: 1}, 3: {0: 2, 1: 2, 2: 1, 9: 1, 6: 1}, 4: {0: 3, 1: 2, 2: 2, 9: 1, 10: 1, 6: 1}, 5: {0: 3, 1: 3, 2: 3, 8: 1, 9: 1, 10: 1, 6: 2}}
H_F11, H_F7, JUG_CLUB, DIAS_GIM, GRUPO, NOCHES, HOTEL, COM_HOTEL, COSTE_DIRECTO = 10, 3, 25, 3, 35, 6, 150, 0.10, 1500
ESTANCIA = [("Fútbol 11", f"{H_F11} h a 1.440 €", H_F11 * F11), ("Fútbol 7 para calentar y porteros", f"{H_F7} h a 350 €", H_F7 * F7_PELADO),
            ("Gimnasio con spa incluido", f"{JUG_CLUB} jugadores, {DIAS_GIM} días a 72 €; los técnicos no pagan", JUG_CLUB * DIAS_GIM * GIM),
            ("Vídeo y dron de los entrenamientos", "5 sesiones a 200 €, supuesto", 1000), ("Comisión de hotel", f"{GRUPO} personas, {NOCHES} noches a {HOTEL} €; comisión del 10 %, supuesto", GRUPO * NOCHES * HOTEL * COM_HOTEL),
            ("Comisión de coches", "Supuesto", 300)]
EST = sum(x[2] for x in ESTANCIA)
# ---- líneas sin dato real: supuestos ----
ABONADOS = {0: 0, 1: 10, 2: 20, 3: 30, 4: 40, 5: 50}; CUOTA, COSTE_AB = V.CUOTA, V.AUTONOMO_ABONADO
ESC_INV = {1: 0, 2: 0, 3: 1, 4: 1, 5: 1}
COCHE_PARTE, COCHE_COM = 0.20, 300
# servicios sueltos: (servicio, precio decidido por Samuel, usos por jugador y año: supuesto, coste directo como parte del precio: supuesto, quién lo presta)
COSTE_DIR = 0.50                                # parte del precio que cobra el profesional por sesión cuando no es plantilla; no consta
SERVICIOS = [("Tratamiento de fisioterapia en el centro", 120, 3, 0.0, "Fisioterapeuta de plantilla: su sueldo está en gastos fijos"),
             ("Fisioterapia a domicilio del jugador", 185, 0.5, 25 / 185, "Fisioterapeuta de plantilla; 25 € de desplazamiento, supuesto"),
             ("Sesión de nutrición", 120, 1, None, "Nutricionista por sesión: coste por confirmar"),
             ("Sesión de psicología", 120, 0.5, None, "Psicólogo por sesión: coste por confirmar"),
             ("Videoanálisis individualizado con el jugador", 190, 1, None, "Analista externo, por ejemplo Rafa Morales: coste por confirmar")]
# paquetes sin precio fijado: (paquete, referencia a precio suelto, rango propuesto al mes)
PAQ_MES = 500                                   # supuesto central del modelo: € al mes por abonado a un paquete
PAQUETES = [("Plan de tres meses de nutrición o psicología, una sesión por semana", "12 sesiones a 120 €: 1.440 €", (1080, 1300), "360 a 430 € al mes: un 10 a 25 % menos que suelto"),
            ("Plan de tres meses de nutrición y psicología juntas", "24 sesiones a 120 €: 2.880 €", (1950, 2450), "650 a 820 € al mes: un 15 a 30 % menos que suelto"),
            ("Análisis de rendimiento, tres o cuatro videollamadas al mes", "3 a 4 sesiones a 190 €: 570 a 760 € al mes", (480, 650), "480 a 650 € al mes: un 15 % menos que suelto")]
VENTA, EVENTO, EVENTO_MARGEN = 125000, 56000, 0.60
# ---- capacidad ----
CAP_ANO, CAP_MES = 700, 90                      # horas de uso de campo entero que admite el césped natural al año y en un mes punta
DESG = {"F7": 1.5 * 0.5, "F11": 1.5 * 0.25}     # una sesión usa medio fútbol 7 = un cuarto de fútbol 11 durante 90 minutos
TEORICO = {"F11": 4, "F7": 2}; REALISTA = {"F11": 2, "F7": 1}   # unidades de entrenamiento individual a la vez
TURNOS_T, TURNOS_R, DIAS_T, DIAS_R = 6, 4, 30, 26               # sesiones de 90 minutos al día y días al mes
CUPO = {c: min(REALISTA[c] * TURNOS_R * DIAS_R, CAP_MES / DESG[c]) for c in ("F11", "F7")}   # sesiones al mes por campo

def unidades(a): return 1 + sum(RAMPA[min(a - e, 2)] for e in ENTRADA if a >= e)
def reparte(total, meses=None): return [total * e for e in ESTAC] if meses is None else [total / len(meses) if i in meses else 0 for i in range(12)]

def ano(a, solo=False, clubes_extra=0, ses_u=SES_U, f11=F11, extra_jug=0, coste_dir=COSTE_DIR, paq=PAQ_MES, ab_extra=0):
    u = 1 if solo else unidades(a); n = u - 1; e = ESC_INV[a]; can, tor = INV.RES_C[e], INV.RES_T[e]; INVIERNO = (0, 1, 2, 9, 10, 11)
    e26 = [x / sum(REAL[2026]) for x in REAL[2026]]; r26 = lambda t: [t * x for x in e26]           # la base real se reparte como se facturó en 2026
    sn = reparte(ses_u * n); cl = [0] * 12 if solo else [CLUBES[a].get(i, 0) for i in range(12)]
    if clubes_extra: cl[1 if clubes_extra > 0 else 0] += clubes_extra
    est = EST + H_F11 * (f11 - F11); abm = [ABONADOS[a - 1] + (ABONADOS[a] - ABONADOS[a - 1]) * (i + 1) / 12 + ab_extra for i in range(12)]
    z = [0] * 12
    # (línea, bloque, facturación mensual, margen mensual)
    L = [("Campo, facturado en 2026", "base", r26(R26["Campo"]), r26(R26["Campo"])),
         ("Entrenador, facturado en 2026", "base", r26(R26["Entrenador"]), r26(R26["Entrenador"] * M_ENTRENADOR)),
         ("Villa y hotel, facturado en 2026", "base", r26(R26["Villa/hotel"]), r26(R26["Villa/hotel"])),
         ("Servicio Magno, facturado en 2026", "base", r26(R26["Servicio Magno"]), r26(R26["Servicio Magno"])),
         ("Gimnasio, facturado en 2026", "base", r26(R26["Gimnasio"]), r26(R26["Gimnasio"] * 0.9)),
         ("Chef, facturado en 2026", "base", r26(R26["Chef"]), r26(R26["Chef"])),
         ("Sesiones de 90 minutos a 588 €", "equipo", [x * (SESION + extra_jug) for x in sn], [x * (SESION - S_COSTE + extra_jug) for x in sn]),
         ("Gimnasio con spa incluido, accesos a 72 €", "equipo", reparte(ACCESOS_U * GIM * n), reparte(ACCESOS_U * GIM * n * 0.9)),
         ("Villas y hoteles: comisiones", "equipo", reparte(R26["Villa/hotel"] * n), reparte(R26["Villa/hotel"] * n)),
         ("Chef", "equipo", reparte(R26["Chef"] * n), reparte(R26["Chef"] * n)),
         ("Clubes: estancias con fútbol 11 a 1.440 €", "otras", [k * est for k in cl], [k * (est - COSTE_DIRECTO) for k in cl]),
         ("Alquiler pelado de fútbol 11 y fútbol 7", "otras", z, z)]
    if not solo:
        L += [(f"{nom}, {pr} €", "otras", reparte(JUG_U * u * q * pr), reparte(JUG_U * u * q * pr * (1 - (coste_dir if cd is None else cd)))) for nom, pr, q, cd, _ in SERVICIOS]
        L += [("Paquetes a distancia de nutrición, psicología y análisis: precio sin fijar", "otras", [k * paq for k in abm], [k * paq * (1 - coste_dir) for k in abm]),
              ("Cantera en grupos", "otras", reparte(can["ingreso"], INVIERNO), reparte(can["margen"], INVIERNO)),
              ("Torneos de invierno", "otras", reparte(tor["ingreso"], (10, 11)), reparte(tor["margen"], (10, 11))),
              ("Coches: comisiones", "otras", reparte(JUG_U * u * COCHE_PARTE * COCHE_COM), reparte(JUG_U * u * COCHE_PARTE * COCHE_COM))]
    lin = [dict(nombre=k, bloque=b, fact=f, margen=m) for k, b, f, m in L]
    # desgaste del césped: las horas reales de Samuel (154 h en medias de fútbol 7) y las sesiones de las personas nuevas
    ses = [SES_U * e26[i] + sn[i] for i in range(12)]
    h7o = [cl[i] * H_F7 + (0 if solo else reparte(can["horas_campo"], INVIERNO)[i]) for i in range(12)]
    s7 = [min(ses[i], CUPO["F7"], max(0, (CAP_MES - h7o[i]) / DESG["F7"])) for i in range(12)]; s11 = [ses[i] - s7[i] for i in range(12)]
    h7 = [h7o[i] + s7[i] * DESG["F7"] for i in range(12)]
    h11 = [s11[i] * DESG["F11"] + cl[i] * H_F11 + (0 if solo else reparte(tor["horas_campo"], (10, 11))[i]) for i in range(12)]
    blo = lambda b, k: sum(sum(l[k]) for l in lin if l["bloque"] == b); B3 = ("base", "equipo", "otras")
    return dict(lineas=lin, u=u, ses=ses, sn=sn, clubes=cl, s7=s7, s11=s11, h7=h7, h11=h11, abonados=0 if solo else ABONADOS[a],
                fact=[sum(l["fact"][i] for l in lin) for i in range(12)], margen=[sum(l["margen"][i] for l in lin) for i in range(12)],
                F={b: blo(b, "fact") for b in B3}, Mg={b: blo(b, "margen") for b in B3})

def calcular():
    v = V.calcular(); base = v["fijo"][0]                       # plantilla del año 1 de la versión viable, con el fútbol 7 y un gestor
    fijo_a = base - FIJO_PERSONA                                # Samuel solo: sin gestores
    fijo_b = [base + FIJO_PERSONA * (min(a, 3) - 1) for a in ANOS]
    A = ano(1, solo=True); B = [ano(a) for a in ANOS]
    res = lambda mg, fj, var=VARIABLE: mg * (1 - var) - fj
    def niveles(y, fj):
        m1 = y["Mg"]["base"]; m2 = m1 + y["Mg"]["equipo"]; m3 = m2 + y["Mg"]["otras"]
        return dict(f1=y["F"]["base"], f2=y["F"]["base"] + y["F"]["equipo"], f3=sum(y["F"].values()), m1=m1, m2=m2, m3=m3, r1=m1 - fijo_a, r2=res(m2, fj), r3=res(m3, fj), fijo=fj, var=m3 * VARIABLE)
    NB = [niveles(y, f) for y, f in zip(B, fijo_b)]
    ra = dict(F=sum(A["fact"]), Mg=sum(A["margen"]), fijo=fijo_a, res=sum(A["margen"]) - fijo_a)
    caja = []; ac = 0
    for y, f in zip(B, fijo_b):
        for i in range(12): ac += y["margen"][i] * (1 - VARIABLE) - f / 12; caja.append(ac)
    def sens(a):
        b = NB[a - 1]["r3"]; f = fijo_b[a - 1]; d = lambda **k: res(sum(ano(a, **k)["Mg"].values()), f) - b; u = unidades(a)
        return [("Un club más", d(clubes_extra=1)), ("Un club menos", d(clubes_extra=-1)),
                ("Cada persona nueva vende 88 sesiones, las 132 h de 2026", d(ses_u=88)), ("Cada persona nueva vende 117 sesiones, las 176 h de 2026", d(ses_u=117)),
                ("Cada persona nueva vende 152 sesiones: los euros de campo y entrenador de 2026", d(ses_u=152)),
                ("Un jugador extra en cada sesión, a 50 €", d(extra_jug=EXTRA)), ("Un jugador extra en cada sesión, a 60 € con el 20 % Magno", d(extra_jug=EXTRA * (1 + MAGNO))),
                ("Clubes con un 25 % de descuento en el fútbol 11", d(f11=F11 * 0.75)),
                ("Paquete a distancia a 400 € al mes en vez de 500 €", d(paq=400)), ("Paquete a distancia a 650 € al mes", d(paq=650)), ("Diez abonados más a paquetes", d(ab_extra=10)),
                ("Nutricionista, psicólogo y analista cobran el 30 % del precio en vez del 50 %", d(coste_dir=0.30)), ("Cobran el 70 % del precio", d(coste_dir=0.70)),
                ("100 horas más de alquiler pelado de fútbol 11 a 1.440 €", 100 * F11 * (1 - VARIABLE)), ("100 horas más de alquiler pelado de fútbol 7 a 350 €", 100 * F7_PELADO * (1 - VARIABLE)),
                ("Las tres personas sin fijo, con un 30 % de su margen", (min(a, 3)) * FIJO_PERSONA - (0.30 - VARIABLE) * B[a - 1]["Mg"]["equipo"]),
                ("Las tres personas con 36.000 € brutos de fijo", -(min(a, 3)) * 12000 * ES.SS),
                ("Una compraventa de propiedad", VENTA * (1 - VARIABLE)), ("Otro evento como el de Anthony Joshua de 2026", EVENTO * EVENTO_MARGEN * (1 - VARIABLE))]
    y5 = B[4]; nec = fijo_b[4] / (1 - VARIABLE); gap = max(0, nec - NB[4]["m3"])
    tope_ind = sum(CUPO.values()) / max(ESTAC)                  # sesiones al año si junio se llena y el resto sigue la estacionalidad real
    abm5 = (ABONADOS[4] + ABONADOS[5]) / 2 + 2.5 / 6    # abonados medios del año 5
    paq_nec = PAQ_MES + gap / (sum(ABONADOS[4] + (ABONADOS[5] - ABONADOS[4]) * (i + 1) / 12 for i in range(12)) * (1 - COSTE_DIR))
    sobra = NB[4]["m3"] - nec; abmes = sum(ABONADOS[4] + (ABONADOS[5] - ABONADOS[4]) * (i + 1) / 12 for i in range(12))
    eq = dict(sobra=sobra, paq_min=PAQ_MES - sobra / (abmes * (1 - COSTE_DIR)), est_min=sobra / (EST - COSTE_DIRECTO), paq_nec=paq_nec, ab_nec=gap / (PAQ_MES * (1 - COSTE_DIR) * 12), nec=nec, gap=gap, ses=nec / (SESION - S_COSTE), h11=nec / F11, est=nec / (EST - COSTE_DIRECTO), tope_ind=tope_ind, tope_margen=tope_ind * (SESION - S_COSTE),
              gap_h11=gap / F11, gap_ses=gap / (SESION - S_COSTE), gap_est=gap / (EST - COSTE_DIRECTO), h11_libre=CAP_ANO - sum(y5["h11"]), nec_a=fijo_a, ses_a=fijo_a / (SESION - S_COSTE))
    return dict(A=A, ra=ra, B=B, NB=NB, fijo_a=fijo_a, fijo_b=fijo_b, caja=caja, sens={a: sens(a) for a in (1, 3, 5)}, eq=eq, v=v)

def tablas(c):
    e = lambda x: f"{x:,.0f}".replace(",", ".").replace("-", "−") + " €"; e2 = lambda x: f"{x:,.2f}".replace(",", "#").replace(".", ",").replace("#", ".") + " €"
    n = lambda x: f"{x:,.0f}".replace(",", "."); pc = lambda x: f"{x * 100:.0f} %"; B, NB, A = c["B"], c["NB"], c["A"]; cab = [""] + [f"Año {a}" for a in ANOS]; T = {}
    T["pr_precios"] = (["Producto", "Base", "Con el 20 % Magno, sin IVA", "Con IVA", "Coste directo", "Margen"], [
        ["Sesión individual de 90 minutos con entrenador Magno, hasta 4 jugadores", "380 € de campo y 110 € de entrenador", e(SESION), e2(SESION * 1.21), "80 € al entrenador", e(SESION - S_COSTE)],
        ["Jugador extra en la sesión", "50 €", "50 € o 60 €: por decidir", "60,50 € o 72,60 €", "", "50 € o 60 €"],
        ["Alquiler de fútbol 11, por hora", "1.200 €, como Marbella Football Center", e(F11), e2(F11 * 1.21), "", e(F11)],
        ["Gimnasio con spa incluido, por persona y día", "60 €", e(GIM), e2(GIM * 1.21), "", "90 %, supuesto"],
        ["Alquiler pelado de fútbol 7, por hora", "350 €, tarifa de folleto", "350 € o 420 €: por decidir", "423,50 € o 508,20 €", "", "350 €"]])
    T["pr_folleto"] = (["Condiciones del folleto de Marbella Football Center que se aplican al alquiler de fútbol 11"], [[x] for x in FOLLETO])
    T["fa_real"] = (["Facturación real sin IVA"] + MESES + ["Total", "Facturas"], [[str(a)] + [n(x) for x in REAL[a]] + ["**" + e(sum(REAL[a])) + "**", str(FACTURAS[a])] for a in REAL])
    A0 = A["lineas"][:6]; nota = ["En campo propio no se paga alquiler a terceros", "El entrenador cobra 80 de cada 110 €", "Contado entero: techo", "", "90 %, supuesto", "Contado entero: techo"]
    T["fa_unidad"] = (["Base mínima real: lo facturado por Samuel solo en 2026", "Facturado", "Margen que quedaría en el centro propio", "Nota"],
                      [[l["nombre"].split(",")[0], e(sum(l["fact"])), e(sum(l["margen"])), nota[i]] for i, l in enumerate(A0)] + [["**Total**", "**" + e(c["ra"]["F"]) + "**", "**" + e(c["ra"]["Mg"]) + "**", ""]])
    un = lambda v, m: [e(v), e(m)]
    T["fa_persona"] = (["Estimación: lo que trae una persona nueva a pleno rendimiento", "Cantidad", "Facturación", "Margen"], [
        ["Sesiones de 90 minutos a 588 €", f"{SES_U}: las 132 a 176 horas de Samuel en 2026", *un(SES_U * SESION, SES_U * (SESION - S_COSTE))],
        ["Gimnasio con spa incluido, a 72 €", f"{ACCESOS_U} accesos", *un(ACCESOS_U * GIM, ACCESOS_U * GIM * 0.9)],
        ["Villas y hoteles: comisiones", "Como Samuel en 2026", *un(R26["Villa/hotel"], R26["Villa/hotel"])], ["Chef", "Como Samuel en 2026", *un(R26["Chef"], R26["Chef"])],
        ["**Total por persona**", "", "**" + e(SES_U * SESION + ACCESOS_U * GIM + R26["Villa/hotel"] + R26["Chef"]) + "**", "**" + e(SES_U * (SESION - S_COSTE) + ACCESOS_U * GIM * 0.9 + R26["Villa/hotel"] + R26["Chef"]) + "**"]])
    T["fa_rampa"] = (cab, [["Personas captando y gestionando", *[str(1 + sum(1 for x in ENTRADA if a >= x)) for a in ANOS]],
        ["Personas nuevas, en equivalente a pleno rendimiento", *[f"{y['u'] - 1:.1f}".replace(".", ",") for y in B]], ["Sesiones de las personas nuevas", *[n(sum(y["sn"])) for y in B]],
        ["Estancias de club", *[n(sum(y["clubes"])) for y in B]], ["Abonados al servicio a distancia al cierre, supuesto", *[n(y["abonados"]) for y in B]]])
    ra = c["ra"]
    T["fa_escenarios"] = (cab, [
        ["**1. Base mínima real: Samuel solo, lo facturado en 2026**", "", "", "", "", ""], ["Facturación", *[e(ra["F"])] * 5], ["Margen que quedaría en el centro propio", *[e(ra["Mg"])] * 5],
        ["**2. Estimación: tres personas más en exclusiva, con rampa**", "", "", "", "", ""],
        ["Facturación que añaden", *[e(x["f2"] - x["f1"]) for x in NB]], ["Margen que añaden", *[e(x["m2"] - x["m1"]) for x in NB]],
        ["**3. Otras estimaciones: clubes y líneas nuevas**", "", "", "", "", ""],
        ["Facturación que añaden", *[e(x["f3"] - x["f2"]) for x in NB]], ["Margen que añaden", *[e(x["m3"] - x["m2"]) for x in NB]],
        ["**Facturación total**", *["**" + e(x["f3"]) + "**" for x in NB]], ["**Margen total**", *["**" + e(x["m3"]) + "**" for x in NB]],
        ["Gastos fijos del centro con Samuel solo", *[e(-ra["fijo"])] * 5], ["**Resultado 1: solo la base real**", *["**" + e(ra["res"]) + "**"] * 5],
        ["Gastos fijos con el fijo de las personas nuevas", *[e(-x["fijo"]) for x in NB]],
        ["**Resultado 2: base real más tres personas**", *["**" + e(x["r2"]) + "**" for x in NB]], ["**Resultado 3: con todas las estimaciones**", *["**" + e(x["r3"]) + "**" for x in NB]],
        ["Parte de los gastos fijos que cubre el margen, con todo", *[pc(x["m3"] * (1 - VARIABLE) / x["fijo"]) for x in NB]]])
    def por_linea(k):
        f = []; nom = {"base": "1. Base mínima real", "equipo": "2. Estimación: tres personas más", "otras": "3. Otras estimaciones"}
        for b in ("base", "equipo", "otras"):
            idx = [i for i, l in enumerate(B[0]["lineas"]) if l["bloque"] == b]
            f += [[B[0]["lineas"][i]["nombre"]] + [e(sum(y["lineas"][i][k])) for y in B] for i in idx]
            f.append([f"**{nom[b]}**"] + ["**" + e(sum(sum(y["lineas"][i][k]) for i in idx)) + "**" for y in B])
        f.append(["**Total**"] + ["**" + e(sum(y[k])) + "**" for y in B]); return f
    T["fa_fact"] = (["Facturación"] + cab[1:], por_linea("fact")); T["fa_margen"] = (["Margen que queda"] + cab[1:], por_linea("margen"))
    for k, t in (("fact", "fa_mes_fact"), ("margen", "fa_mes_margen")):
        T[t] = (["Mes", "Samuel solo"] + cab[1:], [[MESES[i], e(A[k][i])] + [e(y[k][i]) for y in B] for i in range(12)] + [["**Año**", "**" + e(sum(A[k])) + "**"] + ["**" + e(sum(y[k])) + "**" for y in B],
                ["Gasto fijo de cada mes", e(c["fijo_a"] / 12)] + [e(f / 12) for f in c["fijo_b"]]])
    T["fa_campos"] = (["", "Fútbol 11", "Fútbol 7"], [
        ["Equivalencia", "Dos fútbol 7", "Dos unidades de entrenamiento individual"], ["Unidades de entrenamiento individual a la vez, en teoría", "4", "2"],
        ["Sesiones al mes en teoría: 6 turnos al día, 30 días", n(TEORICO["F11"] * TURNOS_T * DIAS_T), n(TEORICO["F7"] * TURNOS_T * DIAS_T)],
        ["Unidades a la vez sin perder privacidad ni nivel", "2", "1"], ["Sesiones al mes por horario: 4 turnos al día, 26 días", n(REALISTA["F11"] * TURNOS_R * DIAS_R), n(REALISTA["F7"] * TURNOS_R * DIAS_R)],
        ["Desgaste de césped por sesión, en horas de campo entero", "0,375 h", "0,75 h"], ["Sesiones al mes que admite el césped: 90 horas", n(CAP_MES / DESG["F11"]), n(CAP_MES / DESG["F7"])],
        ["**Sesiones explotables al mes**", "**" + n(CUPO["F11"]) + "**", "**" + n(CUPO["F7"]) + "**"], ["Horas de campo entero al año que admite el césped", "700", "700"]])
    Q = ["Clubes: parón de invierno", "Clubes: parón de invierno", "Clubes y parón de selecciones", "Descanso y renovación del césped", "Jugadores individuales", "Jugadores individuales: mes más fuerte", "Jugadores individuales y pretemporadas",
         "Renovación del césped", "Parón de selecciones", "Parón de selecciones; empieza la cantera", "Parón de selecciones; torneos", "Torneos y cantera"]
    y = B[4]; cupo = sum(CUPO.values())
    T["fa_ocup"] = (["Mes", "Qué toca", "Clubes año 1", "Año 3", "Año 5", "Sesiones individuales, año 5", "De las 312 explotables", "Fútbol 11: horas de césped, de 90", "Fútbol 7: horas de césped, de 90"],
                    [[MESES[i], Q[i]] + [n(B[a]["clubes"][i]) if B[a]["clubes"][i] else "" for a in (0, 2, 4)] + [n(y["ses"][i]), pc(y["ses"][i] / cupo), n(y["h11"][i]), n(y["h7"][i])] for i in range(12)] +
                    [["**Año**", ""] + ["**" + n(sum(B[a]["clubes"])) + "**" for a in (0, 2, 4)] + ["**" + n(sum(y["ses"])) + "**", "", f"**{n(sum(y['h11']))} de 700**", f"**{n(sum(y['h7']))} de 700**"]])
    q = c["eq"]
    T["fa_equilibrio"] = (["Punto de equilibrio en el año 5", "Cantidad", "Frente a la capacidad"], [
        ["Margen que hace falta para cubrir gastos fijos y variable", e(q["nec"]), "El plan con todo llega a " + e(NB[4]["m3"])],
        ["Si se cubriera solo con sesiones individuales", n(q["ses"]) + " sesiones al año", f"No cabe: con la estacionalidad real, llenar junio da {n(q['tope_ind'])} sesiones al año y {e(q['tope_margen'])} de margen"],
        ["Si se cubriera solo con fútbol 11 a 1.440 € la hora", n(q["h11"]) + " horas al año", "Pasa de las 700 horas que admite el césped" if q["h11"] > CAP_ANO else "Cabe en las 700 horas que admite el césped, casi lleno"],
        ["Si se cubriera solo con estancias de club", n(q["est"]) + " estancias al año", "20 semanas de ventana: 20 con campo en exclusiva, 40 por turnos"],
        *([["**Lo que sobra sobre el plan**", "**" + e(q["sobra"]) + " de margen**", "Es el colchón: todo él son estimaciones"],
           ["Equivale a estancias de club", f"{q['est_min']:.1f}".replace(".", ",") + " estancias", "Con 12 estancias en vez de 14 ya no cubre"],
           ["O al precio medio del paquete a distancia", "Mínimo de " + e(q["paq_min"]) + " al mes con los abonados del plan", "Por debajo de ese precio medio el año 5 no cubre"],
           ["O a horas de fútbol 11 a 1.440 €", n(q["sobra"] / F11) + " horas", f"Quedan {n(q['h11_libre'])} horas libres de fútbol 11 en el año 5"]] if q["gap"] == 0 else
          [["**Lo que falta sobre el plan**", "**" + e(q["gap"]) + " de margen**", ""], ["Equivale a horas de fútbol 11 a 1.440 €", n(q["gap_h11"]) + " horas más", f"Quedan {n(q['h11_libre'])} horas libres de fútbol 11 en el año 5"],
           ["O al precio del paquete a distancia", e(q["paq_nec"]) + " al mes con los abonados del plan", "En vez de los 500 € supuestos"]]),
        ["Samuel solo: sesiones para cubrir los gastos del centro", n(q["ses_a"]) + " sesiones al año", f"En 2026 vendió el equivalente a {SES_U}"]])
    T["fa_sens"] = (["Si cambia una cosa, el resultado del año cambia en", "Año 1", "Año 3", "Año 5"], [[s[0], *[("+" if c["sens"][a][i][1] > 0 else "") + e(c["sens"][a][i][1]) for a in (1, 3, 5)]] for i, s in enumerate(c["sens"][1])])
    T["cl_estancia"] = (["Una estancia de club: 7 días, 6 noches, 35 personas", "Cómo se calcula", "Facturación"], [[a, b, e(v)] for a, b, v in ESTANCIA] +
                        [["**Facturación por estancia**", "", "**" + e(EST) + "**"], ["Coste directo: limpieza, lavandería y refuerzo", "Supuesto", e(-COSTE_DIRECTO)], ["**Margen por estancia**", "", "**" + e(EST - COSTE_DIRECTO) + "**"]])
    e2b = lambda x: e2(x)
    T["pr_servicios"] = (["Servicio", "Precio sin IVA", "Con IVA", "Coste directo", "Margen por sesión", "Usos por jugador y año, supuesto"],
                         [[nom, e(pr) if pr != 185 else "180 a 190 €", e2b(pr * 1.21) if pr != 185 else "217,80 a 229,90 €", quien, e(pr * (1 - (COSTE_DIR if cd is None else cd))) + (", con el 50 % supuesto" if cd is None else ""), str(q).replace(".", ",")] for nom, pr, q, cd, quien in SERVICIOS])
    T["pr_paquetes"] = (["Paquete, precio sin fijar", "A precio suelto", "Rango propuesto", "Al mes"], [[a, b, f"{n(r[0])} a {n(r[1])} €" + (" los tres meses" if r[0] > 700 else " al mes"), d_] for a, b, r, d_ in PAQUETES])
    T["cl_capacidad"] = (["Clubes a la vez en el centro", "Recomendado, con campo en exclusiva", "Máximo, por turnos de mañana y tarde", "Estancias al año en las 20 semanas de ventana"],
                         [["Fase 1: un fútbol 11 y el fútbol 7", "1 club", "2 clubes", "20 a 40"], ["Fase 2: dos fútbol 11 y el fútbol 7", "2 clubes", "4 clubes", "40 a 80"]])
    T["fa_supuestos"] = (["Línea", "Qué es", "De dónde sale"], [
        ["Precio de la sesión, del fútbol 11 y del gimnasio", "Decisión de Samuel", "588 €, 1.440 € la hora y 72 € por persona y día, sin IVA"],
        ["Base de Samuel", "Dato real", "Lo facturado en 2026, 110.919 €, sin crecimiento: es el mínimo, no el techo"], ["Volumen de una persona nueva", "Estimación sobre dato real", "Las horas de campo de Samuel en 2026, 132 a 176: se toman 154 horas, 103 sesiones de 90 minutos"],
        ["Rampa de una persona nueva", "Supuesto", "40 % del volumen de Samuel en su primer año, 70 % en el segundo y 100 % desde el tercero; entra una persona por año"],
        ["Coste de cada persona nueva", "Supuesto", "24.000 € brutos de fijo más cotización, 31.680 € al año, y el 15 % del margen como variable"],
        ["Estacionalidad", "Dato real", "Reparto por meses de lo facturado en 2025 y 2026: junio, el 45 %"],
        ["Clubes", "Supuesto", "Ninguna estancia firmada hoy; 2, 4, 7, 10 y 14 al año"],
        ["Alquiler pelado de fútbol 11 y fútbol 7", "Sin dato", "No se supone ninguna hora; solo en sensibilidad"],
        ["Precio de fisioterapia, nutrición, psicología y videoanálisis", "Decisión de Samuel", "120 €, 180 a 190 € a domicilio, 120 €, 120 € y 190 € por sesión, sin IVA"],
        ["Cuántos servicios compra cada jugador", "Supuesto", "70 jugadores por persona; por jugador y año, 3 fisioterapias en el centro, media a domicilio, 1 de nutrición, media de psicología y 1 videoanálisis"],
        ["Coste directo de nutricionista, psicólogo y analista", "No consta", "Se supone el 50 % del precio; el fisioterapeuta es de plantilla y está en gastos fijos"],
        ["Paquetes a distancia", "Precio sin fijar", "Supuesto de 500 € al mes por abonado y 10 abonados más cada año; hoy, ninguno"],
        ["Cantera y torneos de invierno", "Supuesto", "Modelo de invierno: escenario prudente los años 1 y 2, base después"],
        ["Coches", "Supuesto", "20 % de los jugadores, 300 € de comisión"], ["Compraventa y eventos", "Sin dato", "Fuera del plan; solo en sensibilidad"],
        ["Spa", "Decisión de Samuel", "Incluido en el acceso al gimnasio: no se cobra ni se cuenta aparte"]])
    return T

if __name__ == "__main__":
    c = calcular(); T = tablas(c); e = lambda x: f"{x:,.0f}".replace(",", ".")
    with open(os.path.join(M.RAIZ, "presentacion", "facturacion_tablas.js"), "w", encoding="utf8") as fh:
        fh.write("window.FACT_T = " + json.dumps({k: V.html(v) for k, v in T.items()}, ensure_ascii=False) + ";\n")
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf8") as fh: fh.write("\n\n".join(f"<<{k}>>\n" + V.md(v) for k, v in T.items()))
    print("caja fin años", [e(c["caja"][11 + 12 * i]) for i in range(5)], "EST", e(EST), "cupo", CUPO, {k: e(x) for k, x in c["eq"].items()})
    for a, y in enumerate(c["B"], 1): print(a, "meses que cubren", [MESES[i] for i in range(12) if y["margen"][i] * (1 - VARIABLE) >= c["fijo_b"][a - 1] / 12])
