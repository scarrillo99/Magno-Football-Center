"""Ingresos reales de Magno Marbella (factura a factura) y escenario de equipo.
Todo lo que no es dato real es hipótesis editable. Genera modelo/Escenario_equipo.xlsx."""
from openpyxl import Workbook
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import equipamiento as EQ, modelo as _m, invierno as INV
_c = _m.calcular()

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
REAL = {2025: [2960, 9620, 1500, 0, 10800, 29640, 24919, 1800, 0, 0, 0, 0],
        2026: [12400, 6500, 9300, 2460, 8500, 57000, 7100, 1759, 1400, 1000, 0, 3500]}
CONCEPTO = {2025: {"Campo": 31270, "Entrenador": 37000, "Servicio Magno": 8869, "Villa/hotel": 0, "Chef": 2100, "Gimnasio": 2000},
            2026: {"Campo": 63360, "Entrenador": 26070, "Servicio Magno": 8239, "Villa/hotel": 9500, "Chef": 1750, "Gimnasio": 2000}}
SS = 1.32  # coste de empresa sobre bruto (hipótesis)
# (partida, coste anual) — estructura fija del equipo; hipótesis propias
EQUIPO = [("Dirección (promotor), 45.000 € brutos", 45000 * SS),
          ("Cinco gestores comerciales, 24.000 € brutos de fijo cada uno", 5 * 24000 * SS),
          ("Responsable de marketing, 30.000 € brutos", 30000 * SS),
          ("Contenido y redes, 24.000 € brutos", 24000 * SS),
          ("Recepción y administración, 22.000 € brutos", 22000 * SS),
          ("Salud, rendimiento, nutrición, psicología y vídeo: ocho profesionales", EQ.COSTE_PERSONAL),
          ("Presupuesto de marketing y captación", 40000),
          ("Renting de dos furgonetas, seguro y combustible", 29600),
          ("Programas, telefonía, gestoría y viajes", 25000)]
CENTRO = [("Mantenimiento del campo: jardineros, productos, agua y maquinaria", _c["mant1"]),
          ("Recinto: electricidad, piscinas, madera, licencias, limpieza, seguros, seguridad y tributos", _c["recinto"]),
          ("Reserva de reposición", _c["repo"])]
# Tarifas publicadas del folleto de sesiones individuales de MFC (sin IVA, por 60 minutos)
TARIFAS = {"Marbella Football Center": (350, 1200), "La Quinta": (380, 1300), "Banús": (250, 900), "Estepona": (250, 900), "Atalaya": (250, 900)}
F7, F11, GIMNASIO = 350, 1200, 60   # tarifa propia = la de Marbella Football Center
# El campo entra solo con el volumen real de 2026 (63.360 €); las horas adicionales van en sensibilidad, sin suponer ocupación
LINEAS = [("Campo propio, volumen real de 2026", [63360, 63360, 63360], 1.0, "132 horas a 480 €, facturadas en 2026"),
          ("Entrenador", [90000, 150000, 220000], 0.30, "Margen del 30 % tras pagar al entrenador"),
          ("Gimnasio y recuperación", [20000, 40000, 70000], 0.90, "Instalación propia"),
          ("Servicio Magno", [30000, 50000, 80000], 1.0, "Porcentaje de servicio"),
          ("Comisiones de villas y hoteles", [90000, 150000, 240000], 1.0, "15 % medio sobre 0,6 / 1,0 / 1,6 M€ de alquileres"),
          ("Comisiones de compraventa", [125000, 250000, 500000], 1.0, "5 % sobre 1 / 2 / 4 ventas de 2,5 M€"),
          ("Comisiones de coches", [15000, 30000, 50000], 1.0, ""),
          ("Chef y reservas", [5000, 10000, 15000], 1.0, ""),
          ("Eventos", [0, 56000, 112000], 0.60, "0 / 1 / 2 eventos como el de 2026")]
for _n, _r, _h in (("Entrenamiento de cantera en grupos, invierno", INV.RES_C, "6 / 10 / 15 horas de campo a la semana; 30 € por jugador"),
                   ("Torneos de invierno", INV.RES_T, "2 / 6 / 10 torneos")):
    LINEAS.append((_n, [r["ingreso"] for r in _r], None, _h, [r["margen"] for r in _r]))
_mar = lambda l, i: l[4][i] if l[2] is None else l[1][i] * l[2]
VARIABLE = 0.10      # parte del margen que cobra el equipo como variable
CAPITAL, RETORNO = _c["total_compra"], 0.08

def calc():
    fijo = sum(c for _, c in EQUIPO) + sum(c for _, c in CENTRO)
    esc = []
    for i in range(3):
        ing = sum(l[1][i] for l in LINEAS); mar = sum(_mar(l, i) for l in LINEAS)
        esc.append(dict(ingreso=ing, margen=mar, variable=mar * VARIABLE, resultado=mar * (1 - VARIABLE) - fijo))
    return fijo, esc

if __name__ == "__main__":
    f = lambda x: f"{x:,.0f}".replace(",", ".")
    fijo, esc = calc()
    for a in REAL: t = sum(REAL[a]); print(a, f(t), "may-jul", f(sum(REAL[a][4:7])), round(sum(REAL[a][4:7]) / t * 100), "%")
    print("equipo", f(sum(c for _, c in EQUIPO)), "centro", f(sum(c for _, c in CENTRO)), "fijo", f(fijo), "mes", f(fijo / 12))
    for n, e in zip(("prudente", "base", "alto"), esc): print(n, {k: f(v) for k, v in e.items()}, "tras 8%", f(e["resultado"] - CAPITAL * RETORNO))
    for l in LINEAS: print(l[0], [f(_mar(l, i)) for i in range(3)])
    print("equilibrio margen", f(fijo / (1 - VARIABLE)), "con retorno", f((fijo + CAPITAL * RETORNO) / (1 - VARIABLE)))
    for a in (2025, 2026):
        c = CONCEPTO[a]["Campo"]; print(a, "ahorro campo 50/65/80", [f(c * p) for p in (.5, .65, .8)])
    print("coste lista 2026", f(63360 / 480 * F7), round(F7 / 480 * 100), "%")
    for n, e in zip(("prudente", "base", "alto"), esc):
        falta = max(0, -e["resultado"]) / (1 - VARIABLE); print(n, "horas extra F7", f(falta / F7), "F11", f(falta / F11))
        falta = max(0, CAPITAL * RETORNO - e["resultado"]) / (1 - VARIABLE); print("   con retorno F7", f(falta / F7), "F11", f(falta / F11))
    print("recinto solo: F7", f(_c["coste_anual"] / F7), "F11", f(_c["coste_anual"] / F11))
    wb = Workbook(); ws = wb.active; ws.title = "Facturación real"
    ws.append(["Base sin IVA"] + MESES + ["Total"])
    for a in REAL: ws.append([a] + REAL[a] + [f"=SUM(B{ws.max_row + 1}:M{ws.max_row + 1})"])
    ws = wb.create_sheet("Gastos anuales"); ws.append(["Partida", "Al año", "Al mes"])
    for n, c in CENTRO + EQUIPO: ws.append([n, round(c), f"=B{ws.max_row + 1}/12"])
    ws.append(["Total", f"=SUM(B2:B{ws.max_row})", f"=SUM(C2:C{ws.max_row})"])
    ws = wb.create_sheet("Escenario de equipo"); ws.append(["Línea", "Margen", "Prudente", "Base", "Alto", "Hipótesis"])
    for l in LINEAS: ws.append([l[0], 1.0] + [round(_mar(l, i)) for i in range(3)] + [l[3]] if l[2] is None else [l[0], l[2]] + l[1] + [l[3]])
    n = ws.max_row
    ws.append(["Margen que queda"] + [""] + [f"=SUMPRODUCT($B2:$B{n},{c}2:{c}{n})" for c in "CDE"])
    ws.append(["Variable del equipo", VARIABLE] + [f"={c}{n + 1}*$B{n + 2}" for c in "CDE"])
    ws.append(["Gastos fijos", ""] + [round(fijo)] * 3)
    ws.append(["Resultado antes de retribuir el capital", ""] + [f"={c}{n + 1}-{c}{n + 2}-{c}{n + 3}" for c in "CDE"])
    wb.save("modelo/Escenario_equipo.xlsx")
