"""Equipamiento del centro de alto rendimiento. Precios orientativos sin IVA: los fabricantes no publican tarifa,
así que son órdenes de magnitud propios hasta tener ofertas. 'visto' = se identifica en las fotos de Marbella Football Center."""
# (zona, equipo, marca de referencia, unidades, precio unitario, visto en las fotos)
EQUIPOS = [
    ("Gimnasio", "Jaulas de potencia en línea (rig)", "Ruster", 5, 2500, True),
    ("Gimnasio", "Barras olímpicas de 20 kg", "Ruster", 6, 450, True),
    ("Gimnasio", "Juegos de discos bumper de 150 kg", "Ruster", 6, 1200, True),
    ("Gimnasio", "Bancos regulables", "", 6, 600, True),
    ("Gimnasio", "Juego de mancuernas de 2 a 40 kg con mancuernero", "", 1, 9000, True),
    ("Gimnasio", "Kettlebells de 4 a 32 kg con soporte", "", 1, 2500, True),
    ("Gimnasio", "Balones medicinales, balones de pared y soportes", "", 1, 1800, True),
    ("Gimnasio", "Bicicletas de ciclo indoor", "Life Fitness IC", 12, 2400, True),
    ("Gimnasio", "Máquinas de carga con discos", "Hammer Strength", 4, 4500, True),
    ("Gimnasio", "Columnas de poleas dobles", "Life Fitness", 2, 6500, True),
    ("Gimnasio", "Poleas neumáticas", "Keiser", 2, 8500, True),
    ("Gimnasio", "Máquinas inerciales con medidor", "Exxentric", 2, 4500, True),
    ("Gimnasio", "Extensión y curl de piernas", "Life Fitness", 2, 5000, True),
    ("Gimnasio", "Juegos de cajones pliométricos blandos", "", 2, 900, True),
    ("Gimnasio", "Bosu, fitball, suspensión, gomas y cuerdas de batida", "", 1, 3500, True),
    ("Gimnasio", "Pista de sprint de césped, 25 m", "", 1, 4000, True),
    ("Gimnasio", "Pavimento técnico de caucho, 300 m²", "", 300, 45, True),
    ("Gimnasio", "Pantallas, marcador y sonido", "", 1, 6000, True),
    ("Gimnasio", "Medidores de velocidad de barra en las jaulas", "", 2, 2500, True),
    ("Gimnasio", "Cintas de correr curvas de alto rendimiento", "Woodway", 2, 12000, False),
    ("Gimnasio", "Cintas de correr motorizadas", "", 2, 9000, False),
    ("Gimnasio", "Remos, esquí y bicicletas de aire", "Concept2", 6, 1300, False),
    ("Gimnasio", "Prensa de piernas neumática", "Keiser", 1, 9000, False),
    ("Gimnasio", "Plataformas de halterofilia", "", 3, 1500, False),
    ("Gimnasio", "Sprint resistido y asistido motorizado", "1080 Sprint", 1, 20000, False),
    ("Gimnasio", "Plataformas de fuerza dobles", "", 1, 12000, False),
    ("Gimnasio", "Dinamometría de isquiotibiales y aductores", "VALD", 1, 12000, False),
    ("Fisioterapia", "Camillas eléctricas de tres cuerpos", "", 4, 2200, False),
    ("Fisioterapia", "Camilla de quiropraxia con caídas", "", 1, 6000, False),
    ("Fisioterapia", "Tecarterapia", "Indiba", 2, 12000, False),
    ("Fisioterapia", "Ondas de choque", "Storz", 1, 14000, False),
    ("Fisioterapia", "Láser de alta potencia", "", 1, 12000, False),
    ("Fisioterapia", "Ecógrafo musculoesquelético", "", 1, 18000, False),
    ("Fisioterapia", "Electroterapia y ultrasonido", "", 2, 2500, False),
    ("Fisioterapia", "Botas de presoterapia", "Normatec", 4, 1300, False),
    ("Fisioterapia", "Frío y compresión", "Game Ready", 2, 3500, False),
    ("Fisioterapia", "Mobiliario clínico y material", "", 1, 9000, False),
    ("Crioterapia", "Cabina eléctrica de crioterapia de cuerpo entero", "", 1, 90000, False),
    ("Crioterapia", "Crioterapia localizada", "", 1, 12000, False),
    ("Readaptación", "Cinta antigravedad", "AlterG", 1, 45000, False),
    ("Readaptación", "Dinamómetro isocinético", "", 1, 60000, False),
    ("Readaptación", "Ergómetro con test de esfuerzo", "", 1, 4000, False),
    ("Readaptación", "Propiocepción, equilibrio y material", "", 1, 10000, False),
    ("Análisis", "Pantalla de gran formato y sonido", "", 1, 12000, False),
    ("Análisis", "Puestos de analista con doble monitor", "", 2, 5000, False),
    ("Análisis", "Chalecos GPS", "", 10, 900, False),
    ("Análisis", "Servidor y almacenamiento de vídeo", "", 1, 4000, False),
    ("Análisis", "Butacas y mobiliario para diez plazas", "", 1, 8000, False),
    ("Porterías y material de campo", "Juegos de porterías de fútbol 11 de aluminio, móviles, con ruedas y contrapeso antivuelco", "", 2, 5000, False),
    ("Porterías y material de campo", "Juegos de porterías de fútbol 7 de aluminio, móviles, con ruedas y contrapeso", "", 2, 3000, False),
    ("Porterías y material de campo", "Porterías de entrenamiento de 3 × 2 m de aluminio", "", 4, 1100, False),
    ("Porterías y material de campo", "Redes de repuesto, contrapesos adicionales y carros de transporte", "", 1, 2000, False),
    ("Porterías y material de campo", "Balones, conos, picas, maniquíes, petos y banquillos móviles", "", 1, 6000, False),
    ("Cámaras y dron", "Cámaras 4K motorizadas en mástiles móviles alrededor del campo", "", 4, 6000, False),
    ("Cámaras y dron", "Cámaras panorámicas tácticas de seguimiento automático", "", 2, 5000, False),
    ("Cámaras y dron", "Cámaras de alta velocidad para técnica y carrera", "", 2, 4000, False),
    ("Cámaras y dron", "Cámaras fijas en gimnasio y readaptación", "", 6, 800, False),
    ("Cámaras y dron", "Drones profesionales 4K con baterías y accesorios", "", 2, 3500, False),
    ("Cámaras y dron", "Red, grabadores, conmutación y puesto de realización", "", 1, 15000, False),
    ("Nutrición, preparación física y psicología", "Analizador de composición corporal", "", 1, 12000, False),
    ("Nutrición, preparación física y psicología", "Analizador de gases para pruebas de esfuerzo", "", 1, 25000, False),
    ("Nutrición, preparación física y psicología", "Lactato, antropometría y material de test", "", 1, 3000, False),
    ("Nutrición, preparación física y psicología", "Biofeedback para psicología", "", 1, 6000, False),
    ("Nutrición, preparación física y psicología", "Equipos de videollamada en tres despachos", "", 3, 2000, False),
    ("Nutrición, preparación física y psicología", "Mobiliario de tres despachos y sala de test", "", 1, 9000, False),
]
# (espacio, m²)
ESPACIOS = [("Sala de fisioterapia con cuatro camillas", 60), ("Crioterapia y tecnología de recuperación", 30),
            ("Sala de readaptación", 60), ("Sala de análisis de rendimiento", 40),
            ("Tres despachos: nutrición, preparación física y psicología", 45), ("Sala de test", 25)]
SS = 1.32
# (puesto, personas, bruto anual)
PERSONAL = [("Fisioterapeutas", 2, 26000), ("Readaptador y preparador físico", 1, 28000), ("Analista de rendimiento", 1, 26000),
            ("Nutricionista deportivo", 1, 26000), ("Psicólogo deportivo", 1, 28000), ("Preparador físico de seguimiento", 1, 28000), ("Operador de vídeo y piloto de dron", 1, 22000)]
# (gasto anual, importe)
GASTOS = [("Licencias de análisis de vídeo y datos", 25000), ("Plataforma de seguimiento a distancia", 12000), ("Seguro y registro de los drones", 1500), ("Consumibles de fisioterapia y recuperación", 6000),
          ("Contratos de mantenimiento de equipos", 20000), ("Electricidad de la cabina de crioterapia", 5000)]

def total(zona=None, visto=None):
    return sum(u * p for z, _, _, u, p, v in EQUIPOS if (zona is None or z == zona) and (visto is None or v == visto))
M2 = sum(m for _, m in ESPACIOS)
COSTE_PERSONAL = sum(n * b * SS for _, n, b in PERSONAL)
COSTE_GASTOS = sum(g for _, g in GASTOS)

_dep = [p for p in PERSONAL if p[0] in ("Nutricionista deportivo", "Psicólogo deportivo", "Preparador físico de seguimiento")]
_coste = sum(n * b * SS for _, n, b in _dep) + 12000 + total("Nutrición, preparación física y psicología") / 10
import math
SERVICIO = dict(personal=sum(n * b * SS for _, n, b in _dep), plataforma=12000, reposicion=total("Nutrición, preparación física y psicología") / 10, coste=_coste,
                precios=[(m, m * 12, math.ceil(_coste / (m * 12))) for m in (300, 500, 800)])

if __name__ == "__main__":
    f = lambda x: f"{x:,.0f}".replace(",", ".")
    for z in ("Gimnasio", "Fisioterapia", "Crioterapia", "Readaptación", "Análisis", "Cámaras y dron", "Nutrición, preparación física y psicología", "Porterías y material de campo"): print(z, f(total(z)))
    print("gimnasio visto", f(total("Gimnasio", True)), "añadido", f(total("Gimnasio", False)), "TOTAL", f(total()), "m2", M2, "personal", f(COSTE_PERSONAL), "gastos", f(COSTE_GASTOS))
    # servicio anual a distancia: lo que cuesta y cuántos jugadores lo pagan
    for k in SERVICIO: print(k, f(SERVICIO[k]) if not isinstance(SERVICIO[k], list) else SERVICIO[k])
