"""Actividad de invierno en el campo: torneos y entrenamiento de cantera en grupos.
Todas las cifras son hipótesis editables, salvo las referencias citadas. € sin IVA."""
SEMANAS = 24          # octubre a marzo, sin Navidad ni festivos
CAPACIDAD = 700       # horas de uso al año que admite un campo de césped natural

# --- Entrenamiento de cantera en grupos de 5 o 6 -------------------------------------------
PRECIO = 30           # € por jugador y sesión de 60 minutos (hipótesis; un entrenador particular anuncia 40 €/h)
ENTRENADOR = 40       # € por hora pagados al entrenador (hipótesis a confirmar; sensibilidad 30/40/50)
COORDINACION = 3600   # coordinador a tiempo parcial, seis meses
SEGURO = 15           # seguro de accidentes por jugador y temporada
ZONAS = 4             # un campo de fútbol 11 da cuatro zonas de trabajo simultáneas
HORARIO = [("Lunes a viernes", "17:00 a 20:00", 15), ("Sábado", "10:00 a 13:00", 3)]   # horas de campo a la semana
# (escenario, horas de campo a la semana, grupos a la vez, jugadores por grupo)
CANTERA = [("Prudente", 6, 2, 5), ("Base", 10, 3, 5), ("Alto", 15, 4, 6)]

def cantera(h, g, j, entrenador=ENTRENADOR):
    sesiones = h * g * SEMANAS                 # sesiones de grupo en la temporada
    jugadores = h * g * j / 2                  # cada jugador viene dos veces por semana
    ingreso = sesiones * j * PRECIO
    coste = sesiones * entrenador + COORDINACION + jugadores * SEGURO
    return dict(horas_campo=h * SEMANAS, sesiones=sesiones, jugadores=jugadores, ingreso=ingreso, entrenadores=sesiones * entrenador,
                otros=COORDINACION + jugadores * SEGURO, margen=ingreso - coste, ocupacion=h * g / (18 * ZONAS))

# --- Torneos de invierno ---------------------------------------------------------------------
# (concepto, importe) por torneo
LOCAL = dict(nombre="Torneo local de fin de semana, fútbol 7", equipos=16, dias=2, horas_campo=12,
             ingresos=[("Inscripción: 16 equipos a 150 €", 16 * 150)],
             costes=[("Árbitros: 32 partidos a 20 €", 640), ("Trofeos y medallas", 500), ("Coordinación: dos personas, dos días", 400),
                     ("Asistencia sanitaria, dos días", 500), ("Seguro de responsabilidad civil", 150)])
VISITA = dict(nombre="Torneo privado de tres días con academias visitantes", equipos=12, dias=3, horas_campo=24,
              ingresos=[("Inscripción: 12 equipos a 900 €", 12 * 900),
                        ("Comisión de alojamiento, 10 %: 8 equipos, 20 personas, 3 noches a 80 €", round(8 * 20 * 3 * 80 * 0.10))],
              costes=[("Árbitros: 36 partidos a 30 €", 1080), ("Trofeos y medallas", 800), ("Coordinación: tres personas, tres días", 1080),
                      ("Asistencia sanitaria, tres días", 900), ("Seguro de responsabilidad civil", 300), ("Captación de equipos", 1500)])
for t in (LOCAL, VISITA):
    t["ingreso"] = sum(v for _, v in t["ingresos"]); t["coste"] = sum(v for _, v in t["costes"]); t["margen"] = t["ingreso"] - t["coste"]
# (escenario, torneos locales, torneos con visitantes) por invierno
TORNEOS = [("Prudente", 2, 0), ("Base", 4, 2), ("Alto", 6, 4)]

def torneos(a, b):
    return dict(horas_campo=a * LOCAL["horas_campo"] + b * VISITA["horas_campo"], ingreso=a * LOCAL["ingreso"] + b * VISITA["ingreso"],
                coste=a * LOCAL["coste"] + b * VISITA["coste"], margen=a * LOCAL["margen"] + b * VISITA["margen"])

RES_C = [dict(cantera(h, g, j), nombre=n, horas=h, grupos=g, por_grupo=j) for n, h, g, j in CANTERA]
RES_T = [dict(torneos(a, b), nombre=n, locales=a, visita=b) for n, a, b in TORNEOS]
SENS = [(e, [round(cantera(h, g, j, e)["margen"]) for _, h, g, j in CANTERA]) for e in (30, 40, 50)]
DATOS = dict(semanas=SEMANAS, capacidad=CAPACIDAD, precio=PRECIO, entrenador=ENTRENADOR, zonas=ZONAS, horario=HORARIO, cantera=RES_C, torneos=RES_T,
             local=LOCAL, visita=VISITA, sens=SENS, grupo_hora=dict(ingreso5=5 * PRECIO, ingreso6=6 * PRECIO, margen5=5 * PRECIO - ENTRENADOR, margen6=6 * PRECIO - ENTRENADOR))

if __name__ == "__main__":
    f = lambda x: f"{x:,.0f}".replace(",", ".")
    for r in RES_C: print(r["nombre"], {k: (f(v) if k != "ocupacion" else round(v * 100)) for k, v in r.items() if k != "nombre"})
    for t in (LOCAL, VISITA): print(t["nombre"], f(t["ingreso"]), f(t["coste"]), f(t["margen"]))
    for r in RES_T: print(r["nombre"], {k: f(v) for k, v in r.items() if k != "nombre"})
    print(SENS)
    for c, t in zip(RES_C, RES_T): print(c["nombre"], "horas campo", f(c["horas_campo"] + t["horas_campo"]), "margen", f(c["margen"] + t["margen"]))
