"""Desglose de un campo de fútbol 11 de césped natural de máxima calidad, sobre perfil de arena con drenaje completo.
Plataforma de 8.500 m² (campo de 105 × 68 m más bandas). Mediciones y precios unitarios propios, a contrastar con ofertas. € sin IVA."""
M2 = 8500
# (partida, medición, bajo, base, alto, nota)
PARTIDAS = [
    ("Replanteo y nivelación láser de la subbase con pendientes", "8.500 m²", 15000, 17000, 25000, "2 €/m²"),
    ("Red de drenaje: tubos dren en espina cada 5 m, colectores, zanjas con grava, arquetas y vertido", "1.700 m de dren y 250 m de colector", 30000, 40000, 60000, "14 €/m de dren y 40 €/m de colector"),
    ("Capa drenante de grava lavada, 10 cm", "850 m³", 24000, 30000, 40000, "35 €/m³ extendida"),
    ("Capa de enraizamiento de arena silícea con enmienda orgánica, 30 cm", "2.550 m³, unas 4.000 t", 90000, 120000, 170000, "30 €/t puesta y extendida"),
    ("Riego automático: 35 aspersores emergentes, tuberías, electroválvulas, programador y sensores", "1 campo", 35000, 45000, 65000, "Sin depósito ni bombeo, que van aparte"),
    ("Césped: bermuda híbrida", "8.500 m²", 25000, 76500, 102000, "Bajo: esquejado a 3 €/m²; base: tepe a 9 €/m²; alto: tepe lavado a 12 €/m²"),
    ("Implantación: resiembra de ryegrass, abonado y mantenimiento hasta la entrega", "3 meses", 10000, 15000, 22000, ""),
    ("Bordillo y canaleta perimetral", "350 m", 12000, 16000, 24000, "45 €/m"),
    ("Ensayos: granulometría de la arena, infiltración y planeidad", "", 4000, 6000, 10000, ""),
]
CAMPO = tuple(sum(p[i] for p in PARTIDAS) for i in (2, 3, 4))
# Opción no incluida: refuerzo híbrido cosido, 40-80 €/m² sobre 7.140 m²
HIBRIDO = (7140 * 40, 7140 * 60, 7140 * 80)
VALLADO = [("Malla perimetral de 2 m", "620 m", 27900, "45 €/m"), ("Redes parabalones de 6 m tras las porterías", "150 m", 15000, "100 €/m"), ("Puertas de acceso de vehículos y peatones", "3", 3100, "")]
DATOS = dict(partidas=PARTIDAS, campo=CAMPO, hibrido=HIBRIDO, vallado=VALLADO, m2=M2)
if __name__ == "__main__":
    print(CAMPO, [round(c / M2, 1) for c in CAMPO], HIBRIDO)
