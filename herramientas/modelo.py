"""Modelo de costes v3 (28/12/2026): genera modelo/Modelo_MFC_v3.xlsx y presentacion/cifras.js.

Importes en euros sin IVA. Cada partida lleva: nombre, bajo, base, alto, clave de fuente y nota.
Las fuentes son extractos de buscador: hay que comprobarlas en origen antes de citarlas.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import equipamiento as EQ, invierno as INV, campo as CA, recinto as RE

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FUENTES = {
    "campo": ("Presupuestos y proyectos de campos de césped natural", [
        ("Habitissimo: unos 240.000 € para un campo de 100 × 60 m", "https://www.habitissimo.es/presupuestos/construir-campo-futbol"),
        ("Proyecto de reforma del campo natural de San Roque: 413.685 €", "https://oa.upm.es/88379/1/TFM_MARIA_TERESA_ALVAREZ_VILA.pdf"),
        ("Pitchcare: campo de academia con drenaje intensivo y capa de enraizamiento, 120.000 libras sin movimiento de tierras", "https://www.pitchcare.com/blogs/news/natural-grass-pitches"),
        ("Guía de precios: césped natural instalado de 10 a 25 €/m²; híbrido de 40 a 80 €/m²", "https://www.52spain.com/d/42468-guia-de-precios-del-cesped-para-futbol-en-espana-2024-comparativa-de-costos-entre-cesped-natural-y-cesped-artificial")]),
    "tierras": ("Precio de desmonte del generador de precios CYPE (2,1–2,4 €/m³ de coste directo)", [
        ("CYPE: desmonte", "https://www.generadordeprecios.info/obra_nueva/Acondicionamiento_del_terreno/AD_Movimiento_de_tierras_en_edifi/Desmontes/Desmonte.html")]),
    "torres": ("Sin precio europeo publicado; alquiler de torre LED a 29 €/día (tarifa de 2022)", [
        ("Tarifa TST de alquiler", "https://www.aparejadoresmadrid.es/documents/20181/294110/TST+FOLLETO/4d735291-a7b5-491a-a6c8-8839e21ba6e3"),
        ("Referencia fija: 150.000 € por torres y LED en Ibiza", "https://www.noudiari.es/deportes-ibiza/sale-a-licitacion-el-cambio-del-alumbrado-del-campo-de-futbol-de-santa-gertrudis-por-150-000-euros/")]),
    "modulos": ("Adjudicaciones públicas de módulos prefabricados de vestuario", [
        ("Ontígola 2022: 55.218 € por unos 63 m², unos 870 €/m²", "https://contrataciondelestado.es"),
        ("Berango 2019: dos módulos de vestuario, 38.945 €", "https://www.euskadi.eus/gobierno-vasco//contenidos/anuncio_contratacion/expjaso14288/es_doc/es_arch_expjaso14288.html"),
        ("Pamplona 2025: tres módulos, 111.320 €", "https://www.noticiasdenavarra.com/pamplona/2025/03/10/campo-softball-rochapea-modulos-prefabricados-9377061.html")]),
    "grada": ("Graderío de 200 plazas en Huelva: 37.000 € más 18.000 € de preparación", [
        ("Ayuntamiento de Huelva, 2025", "https://www.huelva.es/portal/es/noticias/el-ayuntamiento-instala-un-nuevo-grader%C3%ADo-en-el-campo-de-f%C3%BAtbol-de-el-torrej%C3%B3n-para-200")]),
    "agua": ("Estimación propia: ACOSOL debe dar el coste en respuesta a la solicitud del 28/12/2026", [
        ("Referencia: conexión de agua regenerada en Elche, 229.503 €", "https://www.elperiodic.com/elx/riego-agua-regenerada-llegara-huertos-palmeras-comienzos-2025_983269")]),
    "vallado": ("Guía de precios: malla de 13 a 100 €/m instalada", [
        ("Cronoshare", "https://www.cronoshare.com/cuanto-cuesta/vallar-terreno")]),
    "electricidad": ("Derechos regulados de baja tensión: unos 3.700 € para 100 kW; la extensión en suelo rústico la paga el solicitante y no tiene precio publicado", [
        ("Derechos de acometida", "https://tarifasgasluz.com/faq/derechos-acometida"),
        ("CYPE: envolvente de centro de transformación, 6.077 €", "https://generadordeprecios.info/espacios_urbanos/Instalaciones/Urbanas/Centros_de_transformacion/Centro_de_transformacion_prefabricado.html")]),
    "estimacion": ("Estimación propia, sin fuente publicada: pedir presupuesto", []),
    "porterias": ("Precio orientativo propio; referencias de tienda: juego de dos porterías móviles de fútbol 7 a 2.192 € y portería de aluminio de 3 × 2 m a 1.095 €", [
        ("Decathlon, porterías de fútbol", "https://www.decathlon.es/es/deportes/futbol/porterias")]),
    "equipos": ("Precio orientativo propio máquina a máquina: los fabricantes no publican tarifa; pedir ofertas", [
        ("Cinta antigravedad: de 30.000 a 60.000 dólares", "https://exercisepick.com/how-much-is-an-alter-g-treadmill/")]),
    "nivel": ("Estimación propia para el nivel de acabado de las fotos de referencia: pedir presupuesto", []),
    "madera": ("Estimación propia por encima del rango publicado de vivienda modular de madera (600–1.200 €/m²), por uso público y acabado alto", [
        ("Idealista: modular de madera desde 1.200 €/m²", "https://www.idealista.com/news/node/817410"),
        ("Habitissimo: prefabricada llave en mano, unos 800 €/m²", "https://www.habitissimo.es/presupuestos/construir-casa-prefabricada-llave-en-mano")]),
    "spa": ("Referencia francesa de spa de hotel de cuatro estrellas: 2.800 €/m² en zona seca y 6.500 €/m² en zona húmeda", [
        ("L'Hôtellerie Restauration", "https://www.lhotellerie-restauration.fr/sos-experts/1-5-combien-coute-un-spa")]),
    "nordico": ("Precios de catálogo doméstico: sauna exterior de 5.000 a 22.000 €, tina nórdica de 5.400 a 7.400 €; la versión de uso público cuesta más", [
        ("Haven of Heat", "https://havenofheat.com/es/blogs/sauna-guides/best-outdoor-sauna-for-every-budget-2024-edition"),
        ("Skargards", "https://www.skargards.com/ie/hottub/configurator/")]),
    "gimnasio": ("Licitaciones de equipamiento de gimnasio municipal: 258.669 € y 366.137 €", [
        ("Torrevieja", "https://www.elperiodic.com/torrevieja/ayuntamiento-torrevieja-invierte-258669-euros-adquision-nuva-maquinaria-para-gimnasio-municipal-ciudad-deportiva_934984")]),
    "maquinaria": ("Mercado de ocasión: segadora triplex Toro Reelmaster de 20.000 a 37.700 €; aireadora Verti-Drain usada, 18.500 $", [
        ("Mascus", "https://www.mascus.es/groundcare/greens-mowers"), ("Turfnet", "https://www.turfnet.com/classifieds/item/50974-2012-redexim-verti-drain-7416/")]),
    "honorarios": ("Honorarios de arquitecto e ingeniería: del 4 al 12 % de la obra", [
        ("Habitissimo", "https://www.habitissimo.es/presupuestos/arquitectos")]),
    "icio": ("Impuesto de obra de Marbella, 4 % (web no oficial); tasa de licencia no localizada", [
        ("impuestosde.com", "https://impuestosde.com/municipio/marbella")]),
    "prestacion": ("Ley andaluza de suelo, artículo 22.5: hasta el 10 % del presupuesto de ejecución material", [
        ("Alerta de EY sobre la prestación compensatoria", "https://www.ey.com/content/dam/ey-unified-site/ey-com/es-es/technical/alertas-fiscal-legal/documents/ey-21-12-17-alerta-prestacion-compensatoria-andalucia.pdf")]),
    "itp": ("Transmisiones patrimoniales en Andalucía en 2026: 7 %", [
        ("Guía fiscal", "https://guiafiscal.es/patrimonio/itp/andalucia/")]),
    "salario": ("Salarios de referencia: jardinero 21.921 €; encargado de zonas verdes 37.568 €", [
        ("ERI", "https://www.erieri.com/salary/job/foreman-grounds-maintenance/spain")]),
    "mant": ("Desglose publicado: abonado 2.000–5.000 €, resiembra 3.000–8.000 €, fitosanitarios 2.000–4.000 €", [
        ("Modelos de plan de negocios", "https://modelosdeplandenegocios.com/blogs/news/cuanto-cuesta-hacer-campo-futbol")]),
    "renovacion": ("Contrato de resiembra y regeneración de un campo en Totana: 10.818 €", [
        ("Ayuntamiento de Totana", "https://www.totana.es/noticia.asp?cat=26086")]),
    "resiembra": ("Reposición completa de césped: 144.522 € en Zaragoza y 250.000 € en Gran Canaria", [
        ("Ayuntamiento de Zaragoza", "https://www.zaragoza.es/sede/servicio/contratacion-publica/7974"),
        ("RTVC", "https://rtvc.es/renovacion-cesped-estadio-de-gran-canaria-idd-18-julio-2025/")]),
    "iva": ("Devolución mensual de IVA (REDEME); Hacienda dispone de seis meses", [
        ("Agencia Tributaria", "https://sede.agenciatributaria.gob.es/Sede/iva/obtener-devolucion-iva/solicitar-devolucion-mensualmente/permanencia-registro-baja-exclusion.html")]),
    "poligono": ("Convenio de la segunda fase del polígono: 94.000 m² y 2,87 M€ a cargo de los propietarios", [
        ("Ayuntamiento de Marbella", "https://www.marbella.es/actualidad/noticias/el-ayuntamiento-da-luz-verde-al-convenio-de-colaboracion-que-permitira-culminar-la-urbanizacion-de-la-segunda-fase-del-poligono-industrial-de-san-pedro.html")]),
    "naves": ("Anuncios de naves en San Pedro: venta a unos 1.430 €/m²; alquiler a unos 10,2 €/m² al mes", [
        ("Idealista", "https://www.idealista.com/inmueble/96847954/")]),
    "anuncio": ("Anuncio de finca rústica de 39.570 m² junto al Football Center: 5.620.000 €", [
        ("Grupo Ibercosta, ref. R5308000", "https://grupoibercosta.com/en/rs/r5308000")]),
}

M2_PARCELA = {"norte": 19785, "sur": 19786}
PRECIO_M2 = 100
ITP = 0.07
IVA = 0.21

# (partida, bajo, base, alto, fuente, nota)
OBRA1 = [
    ("Campo de fútbol 11 de césped natural sobre perfil de arena, con drenaje y riego", CA.CAMPO[0], CA.CAMPO[1], CA.CAMPO[2], "campo", "Desglose partida a partida"),
    ("Movimiento de tierras y taludes de una plataforma", 70000, 120000, 220000, "tierras", "Pendiente de topográfico"),
    ("Campo de fútbol 7 de césped natural de 50 × 30 m: perfil de arena, drenaje, riego, tierras, dos torres LED móviles y redes", 109771, 169563, 256796, "campo", "Desglose en f7.py"),
    ("Cuatro torres de luz LED móviles", 50000, 80000, 120000, "torres", "Alternativa: alquiler por temporada"),
    ("Módulos de madera de alta calidad: oficinas de Magno y vestuarios (372 m²)", 409000, 558000, 744000, "madera", "1.100 / 1.500 / 2.000 €/m² instalado"),
    ("Gimnasio modular de madera y cristal con pista de sprint (300 m²)", 390000, 540000, 720000, "madera", "1.300 / 1.800 / 2.400 €/m²"),
    ("Pabellón de recuperación: piscina, vaso de contraste y fisioterapia (150 m²)", 450000, 675000, 975000, "spa", "3.000 / 4.500 / 6.500 €/m² de zona húmeda"),
    ("Pabellón de salud y rendimiento: fisioterapia, crioterapia, readaptación, análisis y despachos (260 m²)", 364000, 468000, 624000, "madera", "1.400 / 1.800 / 2.400 €/m²"),
    ("Zona nórdica exterior: dos saunas de madera, baños fríos, tina caliente y tarima", 90000, 130000, 190000, "nordico", "Todo en cabinas y vasos prefabricados"),
    ("Jardinería, caminos, iluminación exterior y rotulación", 60000, 100000, 160000, "estimacion", ""),
    ("Grada desmontable de 250 plazas", 46000, 58000, 80000, "grada", "185 €/plaza más preparación"),
    ("Agua regenerada: punto de entrega, depósito, bombeo e ingeniería", 150000, 220000, 330000, "agua", "Punto de entrega 140.000 €, depósito y bombeo 60.000 €, ingeniería 20.000 €"),
    ("Aparcamiento de grava estabilizada y vial de acceso (2.000 m²)", *RE.suma(RE.PARKING), "estimacion", "Desglose partida a partida"),
    ("Muro perimetral completo, accesos y redes parabalones", *RE.suma(RE.MURO), "estimacion", "774 m de muro; desglose partida a partida"),
    ("Acometida eléctrica y centro de transformación", 40000, 80000, 160000, "electricidad", "Pedir punto de conexión a la distribuidora"),
    ("Saneamiento autónomo, agua potable y redes interiores", 45000, 70000, 110000, "estimacion", ""),
]
EQUIPO1 = [
    ("Equipamiento de gimnasio de última generación", round(EQ.total("Gimnasio") * 0.85), EQ.total("Gimnasio"), round(EQ.total("Gimnasio") * 1.25), "equipos", "Desglose máquina a máquina"),
    ("Fisioterapia y crioterapia", round((EQ.total("Fisioterapia") + EQ.total("Crioterapia")) * 0.85), EQ.total("Fisioterapia") + EQ.total("Crioterapia"), round((EQ.total("Fisioterapia") + EQ.total("Crioterapia")) * 1.25), "equipos", ""),
    ("Readaptación y sala de análisis de rendimiento", round((EQ.total("Readaptación") + EQ.total("Análisis")) * 0.85), EQ.total("Readaptación") + EQ.total("Análisis"), round((EQ.total("Readaptación") + EQ.total("Análisis")) * 1.25), "equipos", ""),
    ("Cámaras, drones y departamento de nutrición, preparación física y psicología", round((EQ.total("Cámaras y dron") + EQ.total("Nutrición, preparación física y psicología")) * 0.85), EQ.total("Cámaras y dron") + EQ.total("Nutrición, preparación física y psicología"), round((EQ.total("Cámaras y dron") + EQ.total("Nutrición, preparación física y psicología")) * 1.25), "equipos", ""),
    ("Porterías móviles de fútbol 11 y fútbol 7 y material de campo", round(EQ.total("Porterías y material de campo") * 0.85), EQ.total("Porterías y material de campo"), round(EQ.total("Porterías y material de campo") * 1.25), "porterias", "Dos juegos de fútbol 11, dos de fútbol 7 y cuatro de entrenamiento"),
    ("Mobiliario de oficinas, recepción e informática", 30000, 45000, 70000, "estimacion", ""),
    ("Maquinaria de mantenimiento de césped", 80000, 110000, 220000, "maquinaria", "Parte de ocasión"),
]
OBRA2 = [
    ("Segundo campo de fútbol 11 de césped natural sobre perfil de arena", CA.CAMPO[0], CA.CAMPO[1], CA.CAMPO[2], "campo", ""),
    ("Movimiento de tierras y taludes", 70000, 120000, 220000, "tierras", ""),
    ("Cuatro torres de luz LED móviles", 50000, 80000, 120000, "torres", ""),
    ("Módulos de madera: segundos vestuarios y almacén de jardinería (336 m²)", 370000, 504000, 672000, "madera", "1.100 / 1.500 / 2.000 €/m²"),
    ("Segunda grada desmontable de 250 plazas", 46000, 58000, 80000, "grada", ""),
    ("Ampliación de riego y bombeo", 20000, 30000, 50000, "estimacion", ""),
    ("Vallado de la parcela sur, redes y servicios", 45000, 65000, 95000, "vallado", ""),
]
EQUIPO2 = [
    ("Porterías móviles de fútbol 11 y fútbol 7 para el segundo campo", 17300, 20400, 25500, "porterias", ""),
    ("Equipamiento de vestuarios y maquinaria adicional", 20000, 35000, 60000, "estimacion", ""),
]
PCT = {"honorarios": (0.05, 0.07, 0.10), "icio": (0.045, 0.05, 0.055), "prestacion": (0.01, 0.10, 0.10), "contingencia": (0.08, 0.12, 0.18)}
ESTUDIOS = {1: tuple(a + b for a, b in zip((20000, 30000, 45000), RE.suma(RE.VISUAL))), 2: (6000, 10000, 15000)}
FONDO = (100000, 150000, 250000)

MANT1 = [  # un campo, por año
    ("Encargado de césped (30.000 € brutos más un 32 % de cotización)", 39600, "salario"),
    ("Peón de jardinería a media jornada", 14500, "salario"),
    ("Abonado y enmiendas", 5000, "mant"),
    ("Fitosanitarios y humectantes", 3000, "mant"),
    ("Arena de recebo, 120 toneladas", 4200, "estimacion"),
    ("Resiembra de invierno con ryegrass", 5000, "mant"),
    ("Renovación anual: escarificado, pinchado y regeneración", 10800, "renovacion"),
    ("Agua regenerada: 8.400 m³ a 0,20 €/m³", 1700, "agua"),
    ("Analíticas del agua y control de legionela", 4000, "estimacion"),
    ("Energía de bombeo", 1000, "estimacion"),
    ("Combustible y reparación de maquinaria", 6000, "estimacion"),
    ("Marcaje, porterías y redes", 2000, "estimacion"),
    ("Fútbol 7: abonos, arena, resiembra, renovación y agua (1.814 m³)", 6415, "mant"),
    ("Fútbol 7: una quinta parte de un peón de jardinería", 5780, "salario"),
]
MANT2_EXTRA = [
    ("Segundo peón de jardinería a jornada completa", 28900, "salario"),
    ("Materiales, renovación y agua del segundo campo", 35700, "mant"),
]
RECINTO = [
    ("Electricidad de módulos, piscinas, saunas e iluminación", 50000, "estimacion"),
    ("Tratamiento de agua y mantenimiento de las piscinas", 8000, "estimacion"),
    ("Mantenimiento de módulos, madera exterior, equipos y jardinería", 25000, "estimacion"),
    ("Limpieza", 18000, "estimacion"),
    ("Licencias de vídeo y seguimiento, consumibles, mantenimiento de equipos y drones", EQ.COSTE_GASTOS, "estimacion"),
    ("Seguros", 12000, "estimacion"),
    ("Seguridad y alarmas", 8000, "estimacion"),
    ("Impuesto de bienes inmuebles, tasas y gestoría", 5000, "estimacion"),
]
REPOSICION = [  # (elemento, coste, vida en años, fuente)
    ("Resiembra completa del campo", 150000, 10, "resiembra"),
    ("Electrónica de riego y bombeo", 30000, 15, "estimacion"),
    ("Maquinaria de césped", 110000, 10, "maquinaria"),
    ("Torres de luz LED", 80000, 10, "torres"),
    ("Resiembra del fútbol 7 y sus dos torres LED", 72400, 10, "resiembra"),
    ("Equipamiento de gimnasio, fisioterapia, readaptación y análisis", EQ.total(), 10, "equipos"),
    ("Depuración y climatización de las piscinas", 120000, 15, "nivel"),
    ("Renovación interior de módulos y tratamiento de la madera", 100000, 10, "madera"),
    ("Saunas, baños fríos y tina caliente", 80000, 10, "nordico"),
    ("Grada", 58000, 20, "grada"),
]


def fase(obra, equipo, n, con_fondo):
    r = {}
    for i, caso in enumerate(("bajo", "base", "alto")):
        o = sum(p[1 + i] for p in obra)
        e = sum(p[1 + i] for p in equipo)
        pem = o / 1.19                      # la obra contratada incluye un 19 % de gastos generales y beneficio
        hon = o * PCT["honorarios"][i]
        est = ESTUDIOS[n][i]
        icio = pem * PCT["icio"][i]
        pre = pem * PCT["prestacion"][i]
        con = (o + e) * PCT["contingencia"][i]
        fondo = FONDO[i] if con_fondo else 0
        base_iva = o + e + hon + est + con
        r[caso] = dict(obra=o, equipo=e, honorarios=hon, estudios=est, icio=icio, prestacion=pre, contingencia=con, fondo=fondo,
                       construccion=o + e + hon + est + icio + pre + con, iva=base_iva * IVA)
    return r


def suelo():
    """Compra de las dos parcelas al inicio (decisión del 28/12/2026)."""
    m2 = sum(M2_PARCELA.values())
    precio = m2 * PRECIO_M2
    return dict(m2=m2, precio=precio, itp=precio * ITP, notaria=12000, revision=10000, total=precio * (1 + ITP) + 22000)


def calcular():
    f1, f2 = fase(OBRA1, EQUIPO1, 1, True), fase(OBRA2, EQUIPO2, 2, False)
    s1, s2 = suelo(), None
    mant1 = sum(p[1] for p in MANT1)
    mant2 = mant1 + sum(p[1] for p in MANT2_EXTRA)
    recinto = sum(p[1] for p in RECINTO)
    repo = sum(c / v for _, c, v, _ in REPOSICION)
    b = f1["base"]
    total_compra = b["construccion"] + b["fondo"] + s1["total"]
    renta = 72000
    opcion_inicial = b["construccion"] + b["fondo"] + renta
    opcion_ano5 = s1["precio"] - 5 * renta + s1["itp"] + 22000
    coste_anual = mant1 + recinto + repo
    prima = 60000
    previa = 100000
    tramo_a = 250000
    tramo_b = s1["total"] - prima
    tramo_c = total_compra - previa - tramo_a - tramo_b
    return dict(f1=f1, f2=f2, s1=s1, s2=s2, mant1=mant1, mant2=mant2, recinto=recinto, repo=repo, total_compra=total_compra,
                renta=renta, opcion_inicial=opcion_inicial, opcion_ano5=opcion_ano5, coste_anual=coste_anual,
                total_f2=f2["base"]["construccion"], prima=prima,
                tramos=dict(previa=previa, a=tramo_a, b=tramo_b, c=tramo_c),
                umbral_compra=coste_anual + 0.08 * total_compra, umbral_opcion=coste_anual + renta + 0.08 * opcion_inicial, m2_total=s1["m2"])


def excel(c):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = Workbook(); B = Font(bold=True); Y = PatternFill("solid", fgColor="FFF2CC"); H = PatternFill("solid", fgColor="E7DCC3"); E = '#,##0 €'

    def cab(ws, r, vals):
        for i, v in enumerate(vals, 1):
            x = ws.cell(r, i, v); x.font = B; x.fill = H; x.alignment = Alignment(wrap_text=True, vertical="top")

    def hoja_fase(ws, titulo, obra, equipo, n, con_fondo, suelo_d):
        ws["A1"] = titulo; ws["A1"].font = B
        cab(ws, 3, ["Partida", "Bajo", "Base", "Alto", "Base de la cifra", "Nota"]); r = 4; o0 = r
        for p in obra:
            ws.cell(r, 1, p[0])
            for j in range(3): x = ws.cell(r, 2 + j, p[1 + j]); x.fill = Y; x.number_format = E
            ws.cell(r, 5, FUENTES[p[4]][0]); ws.cell(r, 6, p[5]); r += 1
        o1 = r - 1; ws.cell(r, 1, "Subtotal obra e instalaciones").font = B
        for col in "BCD": ws[f"{col}{r}"] = f"=SUM({col}{o0}:{col}{o1})"; ws[f"{col}{r}"].number_format = E; ws[f"{col}{r}"].font = B
        ro = r; r += 1; e0 = r
        for p in equipo:
            ws.cell(r, 1, p[0])
            for j in range(3): x = ws.cell(r, 2 + j, p[1 + j]); x.fill = Y; x.number_format = E
            ws.cell(r, 5, FUENTES[p[4]][0]); ws.cell(r, 6, p[5]); r += 1
        e1 = r - 1; ws.cell(r, 1, "Subtotal equipamiento y maquinaria").font = B
        for col in "BCD": ws[f"{col}{r}"] = f"=SUM({col}{e0}:{col}{e1})"; ws[f"{col}{r}"].number_format = E; ws[f"{col}{r}"].font = B
        re_ = r; r += 1
        pct_rows = {}
        for k, nombre in (("honorarios", "Honorarios: % sobre obra"), ("icio", "Impuesto de obra y tasa: % sobre ejecución material (obra / 1,19)"),
                          ("prestacion", "Prestación compensatoria: % sobre ejecución material"), ("contingencia", "Contingencia: % sobre obra y equipamiento")):
            ws.cell(r, 1, nombre)
            for j, col in enumerate("BCD"): x = ws[f"{col}{r}"]; x.value = PCT[k][j]; x.fill = Y; x.number_format = '0.0%'
            pct_rows[k] = r; r += 1
        filas = []
        for nombre, f in (("Honorarios de proyecto y dirección", lambda col: f"={col}{ro}*{col}{pct_rows['honorarios']}"),
                          ("Estudios: topográfico, geotécnico y ambiental", None),
                          ("Impuesto de obra y tasa de licencia", lambda col: f"={col}{ro}/1.19*{col}{pct_rows['icio']}"),
                          ("Prestación compensatoria por suelo rústico", lambda col: f"={col}{ro}/1.19*{col}{pct_rows['prestacion']}"),
                          ("Contingencia", lambda col: f"=({col}{ro}+{col}{re_})*{col}{pct_rows['contingencia']}")):
            ws.cell(r, 1, nombre)
            for j, col in enumerate("BCD"):
                x = ws[f"{col}{r}"]; x.value = f(col) if f else ESTUDIOS[n][j]; x.number_format = E
                if not f: x.fill = Y
            filas.append(r); r += 1
        ws.cell(r, 1, "TOTAL construcción").font = B
        for col in "BCD": ws[f"{col}{r}"] = f"={col}{ro}+{col}{re_}+SUM({col}{filas[0]}:{col}{filas[-1]})"; ws[f"{col}{r}"].number_format = E; ws[f"{col}{r}"].font = B
        rt = r; r += 1
        ws.cell(r, 1, "IVA soportado (21 %), recuperable")
        for col in "BCD": ws[f"{col}{r}"] = f"=({col}{ro}+{col}{re_}+{col}{filas[0]}+{col}{filas[1]}+{col}{filas[4]})*0.21"; ws[f"{col}{r}"].number_format = E
        r += 1
        if con_fondo:
            ws.cell(r, 1, "Apertura y fondo de maniobra")
            for j, col in enumerate("BCD"): x = ws[f"{col}{r}"]; x.value = FONDO[j]; x.fill = Y; x.number_format = E
            rf = r; r += 1
        if suelo_d:
            ws.cell(r, 1, f"Compra de las dos parcelas: {suelo_d['m2']} m² a {PRECIO_M2} €/m²")
            for col in "BCD": ws[f"{col}{r}"] = suelo_d["precio"]; ws[f"{col}{r}"].number_format = E
            rs = r; r += 1
            ws.cell(r, 1, "Transmisiones patrimoniales (7 %), notaría, registro y revisión legal")
            for col in "BCD": ws[f"{col}{r}"] = f"={col}{rs}*0.07+22000"; ws[f"{col}{r}"].number_format = E
            r += 1
        ws.cell(r, 1, "TOTAL de la fase").font = B
        for col in "BCD":
            ws[f"{col}{r}"] = f"={col}{rt}" + (f"+{col}{rs}+{col}{r - 1}" if suelo_d else "") + (f"+{col}{rf}" if con_fondo else ""); ws[f"{col}{r}"].number_format = E; ws[f"{col}{r}"].font = B
        ws.column_dimensions["A"].width = 66
        for col in "BCD": ws.column_dimensions[col].width = 15
        ws.column_dimensions["E"].width = 70; ws.column_dimensions["F"].width = 46

    ws = wb.active; ws.title = "Fase 1"
    hoja_fase(ws, "Fase 1: compra de las dos parcelas, un campo y la sede de Magno. € sin IVA. Amarillo = hipótesis editable.", OBRA1, EQUIPO1, 1, True, c["s1"])
    hoja_fase(wb.create_sheet("Fase 2"), "Fase 2: segundo campo sobre la parcela sur, ya comprada. € sin IVA.", OBRA2, EQUIPO2, 2, False, c["s2"])

    ws = wb.create_sheet("Mantenimiento"); ws["A1"] = "Coste anual de tener el recinto abierto, sin personal comercial ni de servicios. € sin IVA."; ws["A1"].font = B
    cab(ws, 3, ["Partida", "Importe anual", "Base de la cifra"]); r = 4
    def bloque(titulo, filas):
        nonlocal r
        ws.cell(r, 1, titulo).font = B; r += 1; r0 = r
        for n_, v, f in filas:
            ws.cell(r, 1, n_); x = ws.cell(r, 2, v); x.fill = Y; x.number_format = E; ws.cell(r, 3, FUENTES[f][0]); r += 1
        ws.cell(r, 1, "Subtotal").font = B; ws.cell(r, 2, f"=SUM(B{r0}:B{r - 1})").number_format = E; r += 2; return r - 2
    a = bloque("Mantenimiento del campo 1", MANT1); b_ = bloque("Añadido por el campo 2 (fase 2)", MANT2_EXTRA); c_ = bloque("Resto del recinto", RECINTO)
    ws.cell(r, 1, "Plan de reposición").font = B; r += 1; cab(ws, r, ["Elemento", "Coste", "Vida útil (años)", "Reserva anual"]); r += 1; r0 = r
    for n_, coste, vida, f in REPOSICION:
        ws.cell(r, 1, n_); x = ws.cell(r, 2, coste); x.fill = Y; x.number_format = E; y = ws.cell(r, 3, vida); y.fill = Y
        ws.cell(r, 4, f"=B{r}/C{r}").number_format = E; r += 1
    ws.cell(r, 1, "Reserva anual de reposición").font = B; ws.cell(r, 4, f"=SUM(D{r0}:D{r - 1})").number_format = E; rr = r; r += 2
    ws.cell(r, 1, "COSTE ANUAL DEL RECINTO, fase 1").font = B; ws.cell(r, 2, f"=B{a}+B{c_}+D{rr}").number_format = E; r += 1
    ws.cell(r, 1, "COSTE ANUAL DEL RECINTO, fase 2").font = B; ws.cell(r, 2, f"=B{a}+B{b_}+B{c_}+D{rr}*1.6").number_format = E
    ws.column_dimensions["A"].width = 66; ws.column_dimensions["B"].width = 16; ws.column_dimensions["C"].width = 70; ws.column_dimensions["D"].width = 16

    ws = wb.create_sheet("Suelo"); ws["A1"] = "Suelo: compra de las dos parcelas, y comparación con un alquiler con opción de compra a cinco años"; ws["A1"].font = B
    filas = [("Superficie (m²)", c["s1"]["m2"], '#,##0'), ("Precio pedido (€/m²)", PRECIO_M2, E), ("Precio de las dos parcelas", "=B3*B4", E),
             ("Transmisiones patrimoniales (7 %)", "=B5*0.07", E), ("Notaría, registro y revisión legal", 22000, E), ("COMPRA: desembolso total", "=B5+B6+B7", E), (None,) * 3,
             ("Renta anual propuesta en la opción", c["renta"], E), ("Años de alquiler", 5, '0'), ("Rentas pagadas, descontadas del precio", "=B10*B11", E),
             ("Pago al ejercer la opción en el año 5", "=B5-B12+B6+B7", E), ("OPCIÓN: desembolso total en cinco años", "=B12+B13", E), (None,) * 3,
             ("Valor como rústico si el proyecto fracasa (€/m², 30 a 55)", 40, E), ("Valor del suelo en ese caso", "=B3*B16", E), ("Pérdida sobre el precio pagado", "=B5-B17", E),
             ("Precio anunciado de la finca completa (€/m², sin verificar)", 142, E)]
    for i, f in enumerate(filas, 3):
        if f[0] is None: continue
        ws.cell(i, 1, f[0]); x = ws.cell(i, 2, f[1]); x.number_format = f[2]
        if not str(f[1]).startswith("="): x.fill = Y
        if "desembolso total" in f[0]: ws.cell(i, 1).font = B; x.font = B
    ws.column_dimensions["A"].width = 62; ws.column_dimensions["B"].width = 18

    ws = wb.create_sheet("Caja e IVA"); ws["A1"] = "Calendario de caja de la fase 1 con compra de las dos parcelas (€). El IVA se paga con la obra y se recupera después."; ws["A1"].font = B
    b = c["f1"]["base"]; t = c["tramos"]
    cab(ws, 3, ["Concepto", "2027 S1", "2027 S2", "2028 S1", "2028 S2", "2029 S1", "Total"])
    cons_sin_trib = b["obra"] + b["equipo"] + b["contingencia"]
    cal = [("Fase previa: estudios, proyecto de actuación y asesores", [60000, 40000, 0, 0, 0]),
           ("Prima de opción sobre el suelo", [0, c["prima"], 0, 0, 0]),
           ("Proyecto de ejecución y dirección de obra", [0, 0, 20000, round(b["honorarios"] + b["estudios"] - 120000), 0]),
           ("Compra del suelo, impuestos y gastos", [0, 0, round(c["s1"]["total"] - c["prima"]), 0, 0]),
           ("Impuesto de obra y prestación compensatoria", [0, 0, round(b["icio"] + b["prestacion"]), 0, 0]),
           ("Obra, equipamiento y contingencia", [0, 0, round(cons_sin_trib * 0.55), round(cons_sin_trib * 0.45), 0]),
           ("Apertura y fondo de maniobra", [0, 0, 0, round(b["fondo"]), 0]),
           ("IVA soportado", [21000, 21000, round(cons_sin_trib * 0.55 * 0.21 + 6300), round(cons_sin_trib * 0.45 * 0.21 + 6300), 0]),
           ("IVA devuelto por Hacienda", [0, -21000, -21000, -round(cons_sin_trib * 0.55 * 0.21 + 6300), -round(cons_sin_trib * 0.45 * 0.21 + 6300)])]
    r = 4
    for nombre, vals in cal:
        ws.cell(r, 1, nombre)
        for j, v in enumerate(vals): ws.cell(r, 2 + j, v).number_format = E
        ws.cell(r, 7, f"=SUM(B{r}:F{r})").number_format = E; r += 1
    ws.cell(r, 1, "Salida neta de caja del semestre").font = B
    for col in "BCDEFG": ws[f"{col}{r}"] = f"=SUM({col}4:{col}{r - 1})"; ws[f"{col}{r}"].number_format = E; ws[f"{col}{r}"].font = B
    r += 1; ws.cell(r, 1, "Caja acumulada necesaria").font = B
    for i, col in enumerate("BCDEF"): ws[f"{col}{r}"] = f"=SUM($B{r - 1}:{col}{r - 1})"; ws[f"{col}{r}"].number_format = E
    ws.column_dimensions["A"].width = 58
    for col in "BCDEFG": ws.column_dimensions[col].width = 15
    c["calendario"] = cal
    wb.save(os.path.join(RAIZ, "modelo", "Modelo_MFC_v3.xlsx"))


if __name__ == "__main__":
    c = calcular()
    excel(c)
    salida = dict(c, recinto_d=RE.DATOS, campo_d=CA.DATOS, invierno=INV.DATOS, servicio=EQ.SERVICIO, equipos=EQ.EQUIPOS, espacios=EQ.ESPACIOS, personal=[(n, k, b, k * b * EQ.SS) for n, k, b in EQ.PERSONAL], obra1=OBRA1, equipo1=EQUIPO1, obra2=OBRA2, equipo2=EQUIPO2, mant1=MANT1, mant2extra=MANT2_EXTRA, recinto_l=RECINTO,
                  reposicion=REPOSICION, fuentes=FUENTES, pct=PCT, precio_m2=PRECIO_M2)
    with open(os.path.join(RAIZ, "presentacion", "cifras.js"), "w", encoding="utf8") as f:
        f.write("// Generado por herramientas/modelo.py: no editar a mano.\nwindow.CIFRAS = " + json.dumps(salida, ensure_ascii=False) + ";\n")
    r = lambda x: f"{x:,.0f}".replace(",", ".")
    for k in ("f1", "f2"):
        for caso in ("bajo", "base", "alto"):
            print(k, caso, {a: r(b) for a, b in c[k][caso].items()})
    print("suelo", {a: r(b) for a, b in c["s1"].items()})
    for k in ("mant1", "mant2", "recinto", "repo", "total_compra", "opcion_inicial", "opcion_ano5", "coste_anual", "total_f2", "prima", "umbral_compra", "umbral_opcion"):
        print(k, r(c[k]))
    print("tramos", {a: r(b) for a, b in c["tramos"].items()})
    for n, v in c["calendario"]: print(n, [r(x) for x in v])
