"""Línea eléctrica aérea: distancias del diseño al eje, escenarios y contingencia. No suma nada al caso base."""
import json, math, os
import geometria as G, modelo as M, viable as V

L = G.LINEA
def _dseg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
dp = lambda p: min(_dseg(p, L[i], L[i + 1]) for i in range(len(L) - 1))
def drect(r):
    u0, u1, v0, v1 = r
    return min(dp(p) for i in range(81) for p in ((u0 + (u1 - u0) * i / 80, v0), (u0 + (u1 - u0) * i / 80, v1), (u0, v0 + (v1 - v0) * i / 80), (u1, v0 + (v1 - v0) * i / 80)))
LONGITUD = sum(math.dist(L[i], L[i + 1]) for i in range(len(L) - 1))     # metros de línea sobre la finca, según la foto aérea
ANCHOS = (30, 40, 50, 60)                                                # anchura total de franja libre: 30 m es el supuesto del diseño
ELEMENTOS = [("Campo de fútbol 11, fase 1", drect(G.CAMPO1), 1), ("Fútbol 7 y sus redes parabalones", drect(G.F7), 1), ("Depósito de riego", dp(G.DEPOSITO[:2]) - G.DEPOSITO[2], 1),
             ("Aparcamiento", drect(G.APARCAMIENTO), 1), ("Grada móvil", drect(G.GRADA1), 1), ("Torre de luz más cercana, fase 1", min(dp(t) for t in G.TORRES1), 1),
             *[(m[0], drect(m[1:]), 1) for m in G.MODULOS],
             ("Campo de fútbol 11, fase 2", drect(G.CAMPO2), 2), ("Torre de luz más cercana, fase 2", min(dp(t) for t in G.TORRES2), 2), *[(m[0], drect(m[1:]), 2) for m in G.MODULOS2]]
# contingencia: estimación propia de orden de magnitud, sin presupuesto y sin conocer la tensión
TRAMO = (250, 350)                                                       # metros a intervenir: de apoyo a apoyo, supuesto
CONT = [("Hasta 30 kV: media tensión", (25000, 70000), (60000, 150000)), ("45 a 66 kV", (80000, 200000), (250000, 600000)), ("132 a 220 kV", (250000, 600000), (800000, 2000000))]
ESTUDIO = (8000, 23000)                                                  # topográfico de la línea, cálculo de distancias, señalización y puesta a tierra: estimación

def tablas():
    TV = V.calcular()['inv']['viable']['base']['total']
    e = lambda x: f"{x:,.0f}".replace(",", ".") + " €"; r = lambda a: f"{a[0]:,.0f} a {a[1]:,.0f} €".replace(",", "."); T = {}
    T["ln_distancias"] = (["Elemento", "Fase", "Distancia al eje de la línea", *[f"Franja de {a} m" for a in ANCHOS]],
                          [[n, str(f), f"{d:.0f} m", *["Dentro" if d < a / 2 else "Fuera" for a in ANCHOS]] for n, d, f in sorted(ELEMENTOS, key=lambda x: x[1])] +
                          [["Valla, seto de seguridad y arbolado perimetral", "1", "Cruzan bajo la línea", *["Dentro"] * 4], ["Acceso y viales", "1", "Cruzan bajo la línea", *["Dentro"] * 4]])
    T["ln_norma"] = (["Norma", "Qué dice", "Qué supone aquí"], [
        ["Ley 24/2013 del Sector Eléctrico, artículo 58", "No se puede imponer una servidumbre nueva sobre campos deportivos ya existentes", "No protege al proyecto: la línea es anterior a los campos"],
        ["Ley 24/2013, artículo 59.1", "El dueño puede cercar o edificar dejando a salvo la servidumbre, con autorización administrativa y condiciones de seguridad; y puede pedir el cambio de trazado, a su costa, si no hay dificultades técnicas", "Vallar y construir fuera de la servidumbre es posible con autorización. Desviar la línea lo paga el promotor"],
        ["Real Decreto 223/2008, ITC-LAT 07", "Prohíbe edificios e instalaciones industriales bajo la servidumbre de vuelo y su franja lateral de seguridad: mínimo práctico de 5 m, hasta 220 kV, desde los conductores extremos desviados por el viento. Exige alturas y distancias con la flecha máxima", "Campos, módulos, gradas, torres de luz, redes y depósito, fuera de esa franja. La anchura exacta depende de la tensión y de los conductores"],
        ["ITC-LAT 07, apoyos", "Los apoyos cerca de campos de juego son apoyos frecuentados: antiescalada, puesta a tierra y señalización", "Si hay un apoyo dentro o junto al recinto, esas medidas son obligatorias"],
        ["Proyecto de actuación, licencia e informes sectoriales", "Pueden condicionar la autorización a desviar, elevar o soterrar la línea, o a dejar franja libre", "No está decidido: es la contingencia de esta sección"]])
    T["ln_escenarios"] = (["Escenario", "Qué supone", "Efecto en el diseño", "Coste", "Plazo y autorizaciones"], [
        ["A. Compatible sin tocar la línea", "Se respeta la servidumbre de vuelo y la franja de seguridad que fijen la compañía e Industria", "Es el diseño actual con franja de 30 m supuesta. Bajo la línea, solo valla, acceso y plantación baja. Unos " + f"{LONGITUD * 30:,.0f}".replace(",", ".") + " m² de finca sin uso deportivo",
         f"{r(ESTUDIO)}: levantamiento de la línea, cálculo de distancias, señalización y puesta a tierra. Estimación sin presupuesto. No está en el caso base", "Informe escrito de la compañía y de Industria antes de comprar. Sin obra en la línea"],
        ["B. Elevar o desviar la línea", "Recrecer o sustituir apoyos para ganar altura, o cambiar el trazado al borde de la finca, a costa del promotor", "Libera parte de la franja; el alcance lo decide el proyecto de la compañía",
         f"{r((CONT[0][1][0], CONT[-1][1][1]))} según la tensión. Estimación sin presupuesto", "Proyecto de la compañía, autorización administrativa de la Junta y corte programado de la línea. Estimación: 9 a 18 meses"],
        ["C. Soterrar el tramo afectado", f"Enterrar entre {TRAMO[0]} y {TRAMO[1]} m con dos pasos de aéreo a subterráneo, a costa del promotor", "Libera la mitad oeste. Sobre la zanja queda otra servidumbre, más estrecha, sin edificar ni plantar árboles",
         f"{r((CONT[0][2][0], CONT[-1][2][1]))} según la tensión. Estimación sin presupuesto", "Lo mismo que B, con obra civil. Estimación: 12 a 24 meses. En alta tensión puede no ser viable"]])
    T["ln_contingencia"] = (["Contingencia separada, no sumada al caso base", "B. Elevar o desviar", "C. Soterrar el tramo", "C sobre la inversión de la versión viable"],
                            [[t, r(b), r(c), f"{100 * c[0] / TV:.0f} a {100 * c[1] / TV:.0f} %"] for t, b, c in CONT])
    T["ln_datos"] = (["Dato que falta", "A quién pedirlo"], [
        ["Titular de la línea", "Distribuidora de la zona o Red Eléctrica, según la tensión; placa de los apoyos"], ["Tensión en kV", "Titular"], ["Trazado exacto y posición de los conductores extremos", "Titular; levantamiento topográfico"],
        ["Altura de los conductores y flecha máxima", "Titular; levantamiento topográfico"], ["Apoyos dentro o fuera de las parcelas", "Visita y topográfico"],
        ["Servidumbre inscrita y su texto", "Nota simple del Registro de la Propiedad y escritura"], ["Informe escrito de la compañía sobre distancias y usos permitidos", "Titular"],
        ["Informe escrito de Industria de la Junta de Andalucía", "Delegación territorial competente en energía"], ["Criterio de Urbanismo en el proyecto de actuación", "Ayuntamiento de Marbella"]])
    return T

if __name__ == "__main__":
    T = tablas()
    with open(os.path.join(M.RAIZ, "presentacion", "linea_tablas.js"), "w", encoding="utf8") as fh:
        fh.write("window.LINEA_T = " + json.dumps({k: V.html(v) for k, v in T.items()}, ensure_ascii=False) + ";\n")
    for k, (h, rows) in T.items():
        print("<<" + k + ">>"); print("| " + " | ".join(h) + " |"); [print("| " + " | ".join(x) + " |") for x in rows]; print()
