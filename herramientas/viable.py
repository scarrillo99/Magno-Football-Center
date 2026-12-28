"""Versión viable de la fase 1 frente a la versión completa (10,49 M€). Genera presentacion/viable.js.
Reglas: una parcela comprada y opción sobre la segunda; piscina, crioterapia de cuerpo entero e isocinético a etapa posterior;
malla con seto en lugar de muro; equipo contratado por hitos. Todo lo que no es dato real es hipótesis marcada. € sin IVA."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelo as M, equipamiento as EQ, invierno as INV, recinto as RE, escenario_equipo as ES

SS = 1.32
PERIMETRO_NORTE = 598            # m, contorno de la parcela norte medido sobre el plano
PRIMA_OPCION = 60000             # hipótesis: 3 % del precio de la parcela sur, a descontar del precio; plazo 3 años
L = PERIMETRO_NORTE
# Cerramiento de seguridad abierto a la vista: la valla transparente es la barrera; el seto bajo espinoso impide acercarse a ella;
# los cipreses columnares espaciados dan presencia sin cerrar. Nada opaco por encima de 1,1 m.
N_CIPRES = round(L / 8)
CERRAMIENTO = [("Valla de panel rígido de malla fina de 2,5 m, lacada en antracita, con remate antiescalada: se ve a través", f"{L} m", L * 55, L * 70, L * 95, "55 / 70 / 95 €/m"),
               ("Seto bajo defensivo de 1,1 m por fuera de la valla: espino de fuego y agracejo, tres plantas por metro", f"{L} m", L * 18, L * 25, L * 36, "18 / 25 / 36 €/m"),
               ("Cipreses columnares de 3 a 3,5 m, uno cada 8 m", f"{N_CIPRES}", N_CIPRES * 130, N_CIPRES * 180, N_CIPRES * 260, "130 / 180 / 260 € plantado"),
               ("Riego por goteo con programador", f"{L} m", L * 6, L * 8, L * 12, "6 / 8 / 12 €/m"),
               ("Diez cámaras perimetrales con analítica de vídeo, conectadas a central de alarmas", "10", 12000, 18000, 28000, "Una cada 60 m; avisan al vigilante")] + RE.MURO[1:]
CASETA = ("Caseta de control de madera junto a la entrada: puesto de vigilancia, aseo con ducha y zona de descanso (24 m²)", 24 * 1400, 24 * 1800, 24 * 2400, "madera", "1.400 / 1.800 / 2.400 €/m²")
CASETA_EQUIPO = ("Puesto de control: monitores, grabador, comunicaciones, mobiliario y cocina pequeña", 7000, 9000, 13000, "estimacion", "")
# Vigilancia nocturna con empresa de seguridad: un puesto de 22:00 a 06:00 todas las noches
HORAS_NOCHE, NOCHES, TARIFA_VIGILANTE = 8, 365, (17, 20, 24)   # €/h facturados por vigilante sin arma, con nocturnidad y festivos: estimación propia
JORNADA_CONVENIO = 1782                                        # horas anuales de un vigilante a jornada completa
VIGILANCIA = tuple(HORAS_NOCHE * NOCHES * t for t in TARIFA_VIGILANTE)
SETO_MANT = [("Dos recortes al año del seto bajo", L * 4), ("Reposición de plantas falladas y abonado", 1000), ("Agua y revisión del goteo", 500)]
QUITAR_OBRA = ("Pabellón de recuperación",)
ETAPA_POSTERIOR = [("Pabellón de recuperación con piscina y vaso de contraste", 675000, "obra"), ("Cabina de crioterapia de cuerpo entero", 90000, "equipo"), ("Dinamómetro isocinético", 60000, "equipo")]
# Palancas adicionales, no aprobadas: las decide Samuel
PALANCAS = [("Torres de luz alquiladas por temporada en vez de compradas", "obra", 80000, "Añade un alquiler anual; pedir oferta de torres deportivas"),
            ("Grada alquilada por evento en vez de comprada", "obra", 58000, "Solo hace falta en torneos y eventos"),
            ("Pabellón de salud de 220 m² en vez de 260 m²: sin las salas de crioterapia e isocinético, que se añaden como módulo después", "obra", 40 * 1800, "40 m² a 1.800 €/m²"),
            ("Negociar el suelo a 80 €/m² en vez de 100 €/m²", "suelo", None, "Depende de la propiedad")]

def suelo(precio_m2=100, m2=M.M2_PARCELA["norte"]):
    p = m2 * precio_m2
    return dict(m2=m2, precio=p, itp=p * M.ITP, gastos=22000, total=p * (1 + M.ITP) + 22000)

def obra_viable(quitar=()):
    o = []
    for p in M.OBRA1:
        if p[0].startswith(QUITAR_OBRA): continue
        if p[0].startswith("Muro perimetral"): p = ("Cerramiento de seguridad de la parcela norte: valla transparente, seto bajo espinoso, cipreses, cámaras, accesos y redes", *RE.suma(CERRAMIENTO), "vallado", "598 m de valla transparente, seto bajo espinoso y cipreses")
        o.append(p)
    o.append(CASETA)
    for nombre, tipo, imp, _ in PALANCAS:
        if nombre in quitar and tipo == "obra":
            clave = {"Torres": "Cuatro torres", "Grada": "Grada desmontable", "Pabellón": "Pabellón de salud"}[nombre.split()[0]]
            o = [(q[0], q[1] - imp * q[1] / q[2], q[2] - imp, q[3] - imp * q[3] / q[2], q[4], q[5]) if q[0].startswith(clave) else q for q in o]
    return [q for q in o if q[2] > 1]

def equipo_viable():
    e = []
    for p in M.EQUIPO1:
        if p[0].startswith("Fisioterapia y crioterapia"): p = ("Fisioterapia y crioterapia localizada", *(round((p[2] - 90000) * k) for k in (0.85, 1, 1.25)), p[4], "Cabina de cuerpo entero, a etapa posterior")
        if p[0].startswith("Readaptación"): p = (p[0], *(round((p[2] - 60000) * k) for k in (0.85, 1, 1.25)), p[4], "Isocinético, a etapa posterior")
        e.append(p)
    e.append(CASETA_EQUIPO)
    return e

def inversion(quitar=(), precio_m2=100):
    f = M.fase(obra_viable(quitar), equipo_viable(), 1, True)
    s = suelo(precio_m2)
    for k in f: f[k]["total"] = f[k]["construccion"] + f[k]["fondo"] + s["total"] + PRIMA_OPCION
    return f, s

# ---- gastos del centro ----
RECINTO_V = [("Electricidad de módulos, saunas e iluminación, sin piscina climatizada", 38000), ("Tratamiento de agua de baños fríos y tina", 3000),
             ("Mantenimiento de módulos, madera exterior, equipos y jardinería", 22000), ("Limpieza", 18000),
             ("Licencias de vídeo y seguimiento, consumibles y mantenimiento de equipos", EQ.COSTE_GASTOS - 5000),
             ("Seguros", 10000), ("Central de alarmas y mantenimiento de cámaras", 8000),
             ("Vigilante nocturno de empresa de seguridad: 8 horas, 365 noches", VIGILANCIA[1]), ("Mantenimiento del seto bajo y los cipreses", sum(v for _, v in SETO_MANT)), ("Impuesto de bienes inmuebles, tasas y gestoría", 4000)]
def centro_v():
    mant = sum(p[1] for p in M.MANT1); rec = sum(v for _, v in RECINTO_V)
    repo = sum(c / v for n, c, v, _ in M.REPOSICION if "piscinas" not in n) - 150000 / 10 + 18000 / 8
    return mant, rec, repo

# ---- equipo por años: (puesto, coste año 1, año 2, año 3, hito de contratación) ----
b = lambda bruto, parte=1: bruto * SS * parte
PLANTILLA = [
    ("Dirección (promotor)", b(45000), b(45000), b(45000), "Desde el inicio"),
    ("Gestores comerciales con fijo de 24.000 €", b(24000), b(24000, 2), b(24000, 3), "Uno al abrir; cada siguiente, cuando el anterior tenga firmado un margen de 100.000 € al año. El resto de la red, a comisión pura"),
    ("Marketing y contenido", b(24000), b(24000), b(24000) + b(30000), "Una persona al abrir; responsable de marketing en el año 3 si se cumple el plan"),
    ("Recepción y administración", b(22000), b(22000), b(22000), "Desde el inicio"),
    ("Fisioterapeutas", b(26000) + b(26000, 4 / 12), b(26000, 2), b(26000, 2), "Uno fijo y uno de temporada de mayo a agosto; el segundo pasa a fijo con clubes de invierno firmados"),
    ("Readaptador y preparador físico, que lleva también el seguimiento a distancia", b(28000), b(28000), b(28000, 2), "Segundo preparador a partir de 40 abonados"),
    ("Analista de rendimiento, que opera cámaras y dron", b(26000), b(26000), b(26000) + b(22000), "Operador de vídeo aparte en el año 3 si hay torneos y clubes firmados"),
    ("Nutricionista y psicólogo", 0, b(26000 + 28000, 0.5), b(26000 + 28000), "Año 1 por sesión (coste variable); media jornada a partir de 20 abonados; jornada completa a partir de 40"),
    ("Presupuesto de marketing y captación", 20000, 30000, 40000, ""),
    ("Renting de furgonetas, seguro y combustible", 14800, 29600, 29600, "Una furgoneta el primer año"),
    ("Programas, telefonía, gestoría y viajes", 18000, 22000, 25000, ""),
]
VARIABLE_V = 0.15        # parte del margen que cobra el equipo como variable (10 % en la versión completa)
AUTONOMO_ABONADO = 150   # €/mes por abonado pagados a nutricionista y psicólogo por sesión en el año 1 (hipótesis)
CUOTA = 500              # €/mes del servicio a distancia
HORA_REAL = 480          # €/h facturados en 2026 (132 h, 63.360 €)
CAPACIDAD = 700          # horas al año que aguanta el césped natural

def calcular():
    fA, sA = inversion()
    todas = tuple(p[0] for p in PALANCAS)
    fB, sB = inversion(todas, 80)
    act = M.calcular(); fijo_act, esc_act = ES.calc()
    mant, rec, repo = centro_v(); centro = mant + rec + repo
    eq = [sum(p[i] for p in PLANTILLA) for i in (1, 2, 3)]
    fijo = [centro + e for e in eq]
    caja = [mant + rec + e for e in eq]
    capA, capB, capAct = fA["base"]["total"], fB["base"]["total"], act["total_compra"]
    margenes = [sum(ES._mar(l, i) for l in ES.LINEAS) for i in range(3)]
    res = lambda mar, f, var: mar * (1 - var) - f
    # puente de palancas, una a una sobre la versión viable
    puente = []
    for nombre, tipo, imp, nota in PALANCAS:
        t = inversion((nombre,), 80 if tipo == "suelo" else 100)[0]["base"]["total"]
        puente.append((nombre, capA - t, nota))
    # sensibilidad del precio del suelo
    sens = [(p, suelo(p)["total"], capA - suelo(100)["total"] + suelo(p)["total"], suelo(p, M.M2_PARCELA["sur"])["total"] - PRIMA_OPCION) for p in (100, 90, 80, 70)]
    # estacionalidad real: reparto mensual de la facturación de 2025 y 2026
    mes = [a + c for a, c in zip(ES.REAL[2025], ES.REAL[2026])]; tot = sum(mes); cuota_mes = [m / tot for m in mes]
    def valle(inicio, ingreso_anual, coste_anual):
        acum, peor = 0, 0
        for k in range(12):
            acum += ingreso_anual * cuota_mes[(inicio + k) % 12] - coste_anual / 12; peor = min(peor, acum)
        return -peor
    valles = [valle(m, caja[0], caja[0]) for m in range(12)]
    # etapa posterior con sus honorarios, tributos y contingencia
    k_obra = 1 + M.PCT["honorarios"][1] + (M.PCT["icio"][1] + M.PCT["prestacion"][1]) / 1.19 + M.PCT["contingencia"][1]; k_eq = 1 + M.PCT["contingencia"][1]
    posterior = [(n, v, v * (k_obra if t == "obra" else k_eq)) for n, v, t in ETAPA_POSTERIOR]
    # margen real de 2026 trasladado al centro propio
    c26 = ES.CONCEPTO[2026]
    real = [("Campo: 132 horas facturadas a 480 €", c26["Campo"], c26["Campo"], "En campo propio no se paga alquiler a terceros"),
            ("Entrenador", c26["Entrenador"], c26["Entrenador"] * 0.30, "Margen del 30 %, hipótesis"),
            ("Servicio Magno", c26["Servicio Magno"], c26["Servicio Magno"], ""),
            ("Villa y hotel", c26["Villa/hotel"], c26["Villa/hotel"], "Contado entero como margen: techo"),
            ("Chef", c26["Chef"], c26["Chef"], "Contado entero como margen: techo"),
            ("Gimnasio", c26["Gimnasio"], c26["Gimnasio"] * 0.9, "")]
    margen_real = sum(r[2] for r in real)
    # unidades de venta: margen por unidad antes del variable del equipo
    ab = (CUOTA - AUTONOMO_ABONADO) * 12
    can = INV.RES_C[1]; tv = INV.DATOS
    unidades = [("Hora de campo al precio real facturado en 2026", HORA_REAL, "Dato real. Tarifa de folleto de Marbella Football Center: 350 € fútbol 7 y 1.200 € fútbol 11"),
                ("Semana de club en invierno: 10 horas de campo", 10 * HORA_REAL, "Hipótesis: dos horas al día, cinco días"),
                ("Abonado al servicio a distancia, 500 € al mes", ab, "Hipótesis: 150 € al mes por abonado a nutricionista y psicólogo por sesión"),
                ("Grupo de cantera de 5 jugadores, temporada de 24 semanas", can["margen"] / (can["jugadores"] / 5), "Modelo de invierno: 30 € por jugador y sesión"),
                ("Torneo con equipos visitantes", 8980, "Modelo de invierno: 12 equipos a 900 € más comisión de alojamiento"),
                ("Cada 100.000 € de alquiler de villas", 15000, "Comisión media del 15 %, hipótesis"),
                ("Cada 100.000 € facturados de entrenador", 30000, "Margen del 30 %, hipótesis")]
    # paquetes de demanda firmada: (línea, unidad, cantidad para cubrir gastos, cantidad para dar retorno, margen unitario, horas de campo por unidad)
    PAQ = [("Horas de campo ya facturadas en 2026, renovadas", "horas", 132, 132, HORA_REAL, 1),
           ("Semanas de club en invierno", "semanas", 12, 14, 10 * HORA_REAL, 10),
           ("Horas de campo sueltas en temporada alta", "horas", 100, 100, HORA_REAL, 1),
           ("Abonados al servicio a distancia", "abonados", 50, 60, ab, 0),
           ("Jugadores de cantera en grupos de 5 o 6", "jugadores", 75, 75, None, None),
           ("Torneos con equipos visitantes", "torneos", 3, 3, 8980, 24),
           ("Alquiler de villas intermediado", "€ de alquiler", 1000000, 3000000, 0.15, 0),
           ("Coches: comisiones", "€ de comisión", 30000, 50000, 1, 0),
           ("Facturación de entrenador", "€", 150000, 250000, 0.30, 0),
           ("Gimnasio y recuperación", "€", 40000, 80000, 0.90, 0),
           ("Servicio Magno", "€", 50000, 80000, 1, 0),
           ("Compraventa de inmuebles: comisiones", "€ de comisión", 125000, 375000, 1, 0)]
    cant = {75: INV.RES_C[1]}
    paquete = []; horas = [0, 0]; suma = [0, 0]
    for n, u, q1, q2, m, h in PAQ:
        if m is None: m1, m2, h1, h2 = cant[q1]["margen"], cant[q2]["margen"], cant[q1]["horas_campo"], cant[q2]["horas_campo"]
        else: m1, m2, h1, h2 = q1 * m, q2 * m, q1 * h, q2 * h
        paquete.append((n, u, q1, m1, q2, m2)); horas[0] += h1; horas[1] += h2; suma[0] += m1; suma[1] += m2
    umbral_gastos = fijo[0] / (1 - VARIABLE_V); umbral_retorno = (fijo[0] + 0.08 * capA) / (1 - VARIABLE_V)
    return dict(
        inv=dict(viable=fA, objetivo=fB, suelo=sA, suelo_obj=sB, prima=PRIMA_OPCION), capital=dict(actual=capAct, viable=capA, objetivo=capB),
        actual=dict(f1=act["f1"], suelo=act["s1"]["total"], fijo=fijo_act, coste_centro=act["coste_anual"], variable=ES.VARIABLE,
                    resultado=[e["resultado"] for e in esc_act], equilibrio=fijo_act / (1 - ES.VARIABLE), equilibrio_retorno=(fijo_act + 0.08 * capAct) / (1 - ES.VARIABLE)),
        centro=dict(mant=mant, recinto=rec, repo=repo, total=centro, lineas=RECINTO_V), plantilla=PLANTILLA, equipo=eq, fijo=fijo, caja=caja, variable=VARIABLE_V,
        margenes=margenes, resultado=[[res(m, f, VARIABLE_V) for m in margenes] for f in fijo],
        equilibrio=[f / (1 - VARIABLE_V) for f in fijo], equilibrio_retorno=[(f + 0.08 * capA) / (1 - VARIABLE_V) for f in fijo], retorno8=0.08 * capA,
        puente=puente, sens=sens, posterior=posterior, cerramiento=[(c[0], c[1], c[2], c[3], c[4]) for c in CERRAMIENTO], cerramiento_total=RE.suma(CERRAMIENTO),
        estacional=dict(cuota=cuota_mes, tres=sum(sorted(cuota_mes, reverse=True)[:3]), mayjul=sum(cuota_mes[4:7]), valle_enero=valles[0], valle_peor=max(valles), mes_peor=valles.index(max(valles)), real={a: sum(v) for a, v in ES.REAL.items()}),
        real=real, margen_real=margen_real, unidades=unidades, paquete=paquete, paquete_suma=suma, paquete_horas=horas, capacidad=CAPACIDAD,
        umbral_gastos=umbral_gastos, umbral_retorno=umbral_retorno, techo_campo=CAPACIDAD * HORA_REAL, techo_campo_lista=CAPACIDAD * 1200,
        seguridad=dict(vigilancia=VIGILANCIA, horas=HORAS_NOCHE * NOCHES, personas=HORAS_NOCHE * NOCHES / JORNADA_CONVENIO, seto_mant=SETO_MANT, caseta=CASETA[1:4], caseta_equipo=CASETA_EQUIPO[1:4],
                       k_obra=k_obra, k_eq=k_eq),
        umbral_retorno_obj=(fijo[0] + 0.08 * capB) / (1 - VARIABLE_V),
        fase2=dict(suelo=suelo(100, M.M2_PARCELA["sur"])["total"] - PRIMA_OPCION, obra=act["total_f2"]))

def tablas(c):
    f = lambda x: f"{x:,.0f}".replace(",", ".").replace("-", "−") + " €"; n = lambda x: f"{x:,.0f}".replace(",", ".")
    A, V, O = c["actual"], c["inv"]["viable"], c["inv"]["objetivo"]; cap = c["capital"]
    tot_act = lambda k: A["f1"][k]["construccion"] + A["f1"][k]["fondo"] + A["suelo"]
    tres = lambda r: " / ".join(f(x) for x in r)
    T = {}
    T["comparativa"] = (["", "Versión actual", "Versión viable (recortes aprobados)", "Viable objetivo (con palancas por decidir)"], [
        ["Suelo comprado al inicio", "Dos parcelas, 39.571 m²: " + f(A["suelo"]), "Parcela norte, 19.785 m²: " + f(c["inv"]["suelo"]["total"]), "Parcela norte a 80 €/m²: " + f(c["inv"]["suelo_obj"]["total"])],
        ["Opción sobre la parcela sur", "No hace falta", f(c["inv"]["prima"]) + " de prima", f(c["inv"]["prima"]) + " de prima"],
        ["Construcción y equipamiento", f(A["f1"]["base"]["construccion"]), f(V["base"]["construccion"]), f(O["base"]["construccion"])],
        ["Apertura y fondo de maniobra", f(150000), f(150000), f(150000)],
        ["**Inversión de la fase 1**", "**" + f(cap["actual"]) + "**", "**" + f(cap["viable"]) + "**", "**" + f(cap["objetivo"]) + "**"],
        ["Rango bajo a alto", f(tot_act("bajo")) + " a " + f(tot_act("alto")), f(V["bajo"]["total"]) + " a " + f(V["alto"]["total"]), f(O["bajo"]["total"]) + " a " + f(O["alto"]["total"])],
        ["IVA a financiar, recuperable", f(A["f1"]["base"]["iva"]), f(V["base"]["iva"]), f(O["base"]["iva"])],
        ["Gastos fijos del año 1", f(A["fijo"]) + ", " + f(A["fijo"] / 12) + " al mes", f(c["fijo"][0]) + ", " + f(c["fijo"][0] / 12) + " al mes", "Igual, más el alquiler de torres y grada, sin oferta todavía"],
        ["Gastos fijos con la plantilla completa", f(A["fijo"]) + " desde el día uno", f(c["fijo"][2]) + " en el año 3, solo si se cumplen los hitos", "Igual"],
        ["Variable del equipo sobre el margen", "10 %", "15 %", "15 %"],
        ["Resultado del año 1: prudente / base / alto", tres(A["resultado"]), tres(c["resultado"][0]), "Igual que la viable"],
        ["Punto de equilibrio: margen anual necesario", f(A["equilibrio"]), f(c["equilibrio"][0]), f(c["equilibrio"][0])],
        ["Retorno del 8 % al inversor", f(0.08 * cap["actual"]) + " al año", f(c["retorno8"]) + " al año", f(0.08 * cap["objetivo"]) + " al año"],
        ["Margen anual para cubrir gastos y dar el 8 %", f(A["equilibrio_retorno"]), f(c["umbral_retorno"]), f(c["umbral_retorno_obj"])]])
    T["suelo"] = (["Precio negociado", "Parcela norte con impuestos y gastos", "Inversión de la fase 1", "Parcela sur al ejercer la opción"], [[f"{p} €/m²", f(a), f(b_), f(d)] for p, a, b_, d in c["sens"]])
    T["puente"] = (["Palanca adicional, no aprobada", "Ahorro en la inversión", "Contrapartida"], [[p[0], f(p[1]), p[2]] for p in c["puente"]] + [["**Las cuatro a la vez**", "**" + f(cap["viable"] - cap["objetivo"]) + "**", "Fase 1 en " + f(cap["objetivo"])]])
    T["posterior"] = (["Lo que pasa a etapa posterior", "Partida", "Con honorarios, tributos y contingencia"], [[p[0], f(p[1]), f(p[2])] for p in c["posterior"]] + [["**Total de la etapa posterior**", "**" + f(sum(p[1] for p in c["posterior"])) + "**", "**" + f(sum(p[2] for p in c["posterior"])) + "**"]])
    T["cerramiento"] = (["Cerramiento de la versión viable", "Medición", "Bajo", "Base", "Alto"], [[x[0], x[1], f(x[2]), f(x[3]), f(x[4])] for x in c["cerramiento"]] + [["**Total**", ""] + ["**" + f(x) + "**" for x in c["cerramiento_total"]]])
    sg = c["seguridad"]; ct = c["cerramiento_total"]
    T["seguridad"] = (["Seguridad nocturna", "Bajo", "Base", "Alto"], [
        ["Caseta de control de madera de 24 m² junto a la entrada", f(sg["caseta"][0]), f(sg["caseta"][1]), f(sg["caseta"][2])],
        ["Puesto de control: monitores, grabador, comunicaciones y mobiliario", f(sg["caseta_equipo"][0]), f(sg["caseta_equipo"][1]), f(sg["caseta_equipo"][2])],
        ["**Inversión en caseta y puesto**"] + ["**" + f(a + b_) + "**" for a, b_ in zip(sg["caseta"], sg["caseta_equipo"])],
        ["Vigilante nocturno, 8 horas las 365 noches: " + n(sg["horas"]) + " horas al año"] + [f(x) + " al año" for x in sg["vigilancia"]],
        ["Mantenimiento del seto bajo y los cipreses"] + [f(sum(v for _, v in sg["seto_mant"])) + " al año"] * 3])
    T["plantilla"] = (["Puesto", "Año 1", "Año 2", "Año 3", "Hito de contratación"], [[p[0], f(p[1]), f(p[2]), f(p[3]), p[4]] for p in c["plantilla"]] + [["**Equipo y estructura**"] + ["**" + f(x) + "**" for x in c["equipo"]] + [""]])
    ce = c["centro"]
    T["fijos"] = (["Gastos fijos de la versión viable", "Año 1", "Año 2", "Año 3"], [
        ["Mantenimiento del campo"] + [f(ce["mant"])] * 3, ["Recinto: electricidad, licencias, limpieza, seguros y tributos"] + [f(ce["recinto"])] * 3, ["Reserva de reposición"] + [f(ce["repo"])] * 3,
        ["Equipo y estructura"] + [f(x) for x in c["equipo"]], ["**Total al año**"] + ["**" + f(x) + "**" for x in c["fijo"]], ["Al mes"] + [f(x / 12) for x in c["fijo"]],
        ["Salida de caja al año, sin la reserva"] + [f(x) for x in c["caja"]],
        ["Resultado prudente"] + [f(r[0]) for r in c["resultado"]], ["Resultado base"] + [f(r[1]) for r in c["resultado"]], ["Resultado alto"] + [f(r[2]) for r in c["resultado"]]])
    T["real"] = (["Línea facturada en 2026", "Facturado", "Margen en centro propio", "Supuesto"], [[r[0], f(r[1]), f(r[2]), r[3]] for r in c["real"]] + [["**Total**", "**" + f(sum(r[1] for r in c["real"])) + "**", "**" + f(c["margen_real"]) + "**", ""]])
    T["unidades"] = (["Unidad de venta", "Margen por unidad", "De dónde sale"], [[u[0], f(u[1]), u[2]] for u in c["unidades"]])
    T["paquete"] = (["Qué hay que tener firmado", "Para cubrir gastos del año 1", "Margen", "Para cubrir gastos y dar el 8 %", "Margen"],
                    [[p[0], n(p[2]) + " " + p[1], f(p[3]), n(p[4]) + " " + p[1], f(p[5])] for p in c["paquete"]] +
                    [["**Margen firmado**", "", "**" + f(c["paquete_suma"][0]) + "**", "", "**" + f(c["paquete_suma"][1]) + "**"],
                     ["Margen necesario", "", f(c["umbral_gastos"]), "", f(c["umbral_retorno"])],
                     ["Horas de campo usadas, de 700", "", n(c["paquete_horas"][0]) + " h", "", n(c["paquete_horas"][1]) + " h"]])
    return T

def html(t):
    import re
    neg = lambda x: re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", str(x))
    num = lambda x: bool(re.match(r"^(<strong>)?[−-]?[\d.]+ (€|h)(</strong>)?$", neg(x)))
    cab, filas = t
    return ("<thead><tr>" + "".join(f"<th>{h}</th>" for h in cab) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f'<td{" class=d" if num(x) and i else ""}>{neg(x)}</td>' for i, x in enumerate(r)) + "</tr>" for r in filas) + "</tbody>")

def md(t):
    cab, filas = t
    return "\n".join(["| " + " | ".join(cab) + " |", "|" + " --- |" * len(cab)] + ["| " + " | ".join(str(x).replace("-", "−") if str(x)[:1] == "-" else str(x) for x in r) + " |" for r in filas])


if __name__ == "__main__":
    c = calcular(); f = lambda x: f"{x:,.0f}".replace(",", ".")
    with open(os.path.join(M.RAIZ, "presentacion", "viable.js"), "w", encoding="utf8") as fh:
        fh.write("window.VIABLE = " + json.dumps(c, ensure_ascii=False, default=float) + ";\n")
    for k in ("viable", "objetivo"):
        for caso in ("bajo", "base", "alto"): print(k, caso, {a: f(v) for a, v in c["inv"][k][caso].items()})
    print("suelo", {a: f(v) for a, v in c["inv"]["suelo"].items()}, "capital", {a: f(v) for a, v in c["capital"].items()})
    print("puente", [(n[:30], f(v)) for n, v, _ in c["puente"]]); print("sens", [[f(x) for x in s] for s in c["sens"]])
    print("centro", {a: f(v) for a, v in c["centro"].items() if a != "lineas"}, "equipo", [f(x) for x in c["equipo"]], "fijo", [f(x) for x in c["fijo"]], "caja", [f(x) for x in c["caja"]], "mes", [f(x / 12) for x in c["fijo"]])
    for p in c["plantilla"]: print("  ", p[0][:50], [f(x) for x in p[1:4]])
    print("margenes", [f(x) for x in c["margenes"]], "resultado", [[f(x) for x in r] for r in c["resultado"]], "actual", [f(x) for x in c["actual"]["resultado"]], f(c["actual"]["fijo"]))
    print("equilibrio", [f(x) for x in c["equilibrio"]], "con retorno", [f(x) for x in c["equilibrio_retorno"]], "8%", f(c["retorno8"]), "actual", f(c["actual"]["equilibrio"]), f(c["actual"]["equilibrio_retorno"]))
    print("posterior", [(n[:20], f(v), f(t)) for n, v, t in c["posterior"]], f(sum(t for _, _, t in c["posterior"])))
    e = c["estacional"]; print("estacional", [round(x * 100) for x in e["cuota"]], round(e["tres"] * 100), round(e["mayjul"] * 100), f(e["valle_enero"]), f(e["valle_peor"]), e["mes_peor"])
    print("real", f(c["margen_real"]), "umbrales", f(c["umbral_gastos"]), f(c["umbral_retorno"]), "paquete", [f(x) for x in c["paquete_suma"]], c["paquete_horas"], "techo", f(c["techo_campo"]))
    for p in c["paquete"]: print("  ", p[0][:45], p[2], f(p[3]), p[4], f(p[5]))
    for u in c["unidades"]: print("  u", u[0][:50], f(u[1]))
    print("seguridad", c["seguridad"], "actual +inv", f((c["cerramiento_total"][1] * 0 + CASETA[2]) * c["seguridad"]["k_obra"] + 9000 * c["seguridad"]["k_eq"]))
    print("fase2", {a: f(v) for a, v in c["fase2"].items()}, "cerramiento", c["cerramiento_total"])
    T = tablas(c)
    with open(os.path.join(M.RAIZ, "presentacion", "viable_tablas.js"), "w", encoding="utf8") as fh:
        fh.write("window.VIABLE_T = " + json.dumps({k: html(v) for k, v in T.items()}, ensure_ascii=False) + ";\n")
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf8") as fh: fh.write("\n\n".join(f"<<{k}>>\n" + md(v) for k, v in T.items()))
