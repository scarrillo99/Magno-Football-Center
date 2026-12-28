"""Desglose partida a partida de muro perimetral, aparcamiento, módulos, gimnasio y visualización 3D.
Mediciones del plano; precios unitarios propios, a contrastar con ofertas. € sin IVA."""
PERIMETRO = 774   # metros del contorno exterior de las dos parcelas, medido sobre el plano
# (partida, medición, bajo, base, alto, nota)
MURO = [
    ("Muro perimetral de 2,2 m en paneles prefabricados con acabado de estuco y albardilla", "774 m", 774 * 150, 774 * 220, 774 * 320, "150 / 220 / 320 €/m, cimentación incluida"),
    ("Puerta corredera automática de 8 m con control de accesos y videoportero", "1", 12000, 15000, 22000, ""),
    ("Puerta de servicio para maquinaria", "1", 3000, 5000, 8000, ""),
    ("Rótulo de entrada iluminado", "1", 5000, 8000, 12000, ""),
    ("Redes parabalones de 6 m tras las porterías", "150 m", 12000, 15000, 22000, "100 €/m"),
]
PARKING = [
    ("Explanación y base de zahorra compactada, 20 cm", "2.000 m²", 20000, 24000, 30000, "12 €/m²"),
    ("Grava estabilizada en celosía, drenante y desmontable", "2.000 m²", 24000, 36000, 50000, "18 €/m²"),
    ("Vial de acceso desde la entrada", "300 m²", 5000, 7500, 11000, "25 €/m²"),
    ("Bordillos de madera y topes de plaza", "70 plazas", 4000, 6000, 9000, ""),
    ("Marcado de plazas y señalización", "", 1500, 2000, 3000, ""),
    ("Balizas solares de iluminación", "20", 5000, 8000, 12000, "400 € por baliza"),
    ("Arbolado de sombra con riego por goteo", "20 árboles", 4000, 6000, 10000, "300 € por árbol"),
]
# reparto por m² del precio de los módulos (base); bajo y alto escalan en proporción
def _modulo(m2, precios, reparto):
    return [(n, f"{m2} m²", round(m2 * precios[0] * p / precios[1]), m2 * p, round(m2 * precios[2] * p / precios[1]), f"{p} €/m²") for n, p in reparto]
MODULOS = _modulo(372, (1100, 1500, 2000), [
    ("Cimentación sobre apoyos regulables, sin losa", 80), ("Estructura y cerramiento de madera con aislamiento", 520), ("Cubierta a dos aguas", 150),
    ("Carpintería exterior y fachada de cristal", 180), ("Instalaciones: electricidad, climatización, ventilación, fontanería", 290),
    ("Acabados interiores, baños y duchas", 200), ("Transporte, grúa y montaje", 80)])
GIMNASIO = _modulo(300, (1300, 1800, 2400), [
    ("Cimentación sobre apoyos regulables", 90), ("Estructura de madera laminada de gran luz", 600), ("Cubierta a dos aguas con aislamiento", 180),
    ("Fachada de cristal en los cuatro lados", 420), ("Instalaciones y climatización", 300), ("Base del pavimento y acabados", 110), ("Transporte, grúa y montaje", 100)])
VISUAL = [
    ("Ocho imágenes fotorrealistas de estudio", "8", 3000, 4800, 8000, "600 € por imagen"),
    ("Vídeo animado de 90 segundos", "1", 4000, 7000, 12000, ""),
    ("Recorrido virtual interactivo", "1", 2000, 4500, 7500, ""),
    ("Vuelo de dron y modelo del terreno", "1", 1000, 1700, 2500, ""),
]
GRUPOS = [("Muro perimetral, accesos y redes", MURO), ("Aparcamiento y vial de acceso", PARKING), ("Módulos de oficinas y vestuarios", MODULOS),
          ("Gimnasio de madera y cristal", GIMNASIO), ("Visualización 3D profesional", VISUAL)]
suma = lambda g: tuple(sum(p[i] for p in g) for i in (2, 3, 4))
DATOS = dict(grupos=[(n, g, suma(g)) for n, g in GRUPOS], perimetro=PERIMETRO)
if __name__ == "__main__":
    for n, g in GRUPOS: print(n, suma(g))
