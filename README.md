# Centro de fútbol en Marbella — estudio de viabilidad

Material de trabajo del estudio de mercado y viabilidad de un centro de entrenamiento de fútbol en San Pedro Alcántara (Marbella).

## Contenido

- `modelo/Modelo_financiero_centro_futbol.xlsx`: modelo editable con cinco hojas.
  - **Inversion**: inversión inicial en tres niveles de obra (económico, base, alto) comparada con la hoja original.
  - **Gastos**: gastos fijos anuales de explotación (bajo, base, alto).
  - **Escenarios**: ingresos, costes directos, EBITDA y resultado neto en escenario conservador, base y alto.
  - **Fases**: plan económico en dos fases (2 campos en una parcela, luego tercer campo en la segunda), con inversión y resultado por fase.
  - **Inversores**: proyección a 10 años de la fase 1 en tres casos, con TIR del proyecto y del inversor (retorno preferente del 8 % y después 49 %).

Las celdas amarillas son hipótesis: al cambiarlas se recalcula todo. Importes en euros sin IVA.

## Avisos

- La mayoría de precios unitarios son estimaciones apoyadas en licitaciones y prensa de 2021-2026; deben sustituirse por presupuestos reales de contratistas.
- Las tarifas de agua regenerada y los parámetros urbanísticos están pendientes de confirmar con ACOSOL y con el Ayuntamiento de Marbella.

## Visualización

- `visualizacion/plan-viabilidad.html`: página con el veredicto de viabilidad, la auditoría de la hoja original, un simulador de la fase 1, el uso del capital, la valoración y negociación del suelo y los 22 pasos hasta la apertura.
- `visualizacion/presentacion-inversores.html`: dossier para inversores con la vista del centro, la implantación sobre la foto aérea, el mercado, los números en tres casos, la propuesta y las ocho fases.

Desde el 14 de noviembre de 2026 el modelo y las páginas parten de dos campos de fútbol 11 sobre las dos parcelas (3,11 M€), fuera del corredor de la línea de alta tensión.

La hoja **Ampliaciones** del modelo recoge las comisiones reales del concierge (10 % de hotel, 20 % y 10 % de alquileres, 5 % de ventas, 100 € por reserva) y las estimaciones de la unidad de readaptación (fase 2) y del pabellón cubierto desmontable (fase 3). Las hojas Escenarios y Fases conservan la hipótesis anterior de margen de agencia; las cifras vigentes de la fase 1 están en la hoja Inversores y en las páginas.

## Versión vigente (25 de noviembre de 2026)

La hoja **Campus** del modelo es la referencia actual: parte de las líneas de ingreso reales de Magno (jugadores individuales, eventos, comisiones) y compara una primera etapa de un solo campo (2,26 M€) con la de dos campos (3,11 M€). El documento de proyecto que la explica está publicado como «Magno Football Center — Proyecto».

## Versión 3 (28 de diciembre de 2026)

Referencia vigente. Sustituye a todo lo anterior.

- `presentacion/`: presentación a inversores con recorrido 3D del recinto (three.js), plano de implantación por fases, inversión por partidas con su fuente, mantenimiento, caja e IVA y propuesta por tramos.
- `modelo/Modelo_MFC_v3.xlsx`: modelo de costes con compra de las dos parcelas a 100 €/m². Hojas: Fase 1, Fase 2, Mantenimiento, Suelo, Caja e IVA.
- `herramientas/geometria.py`: genera `presentacion/datos.js` y los planos a partir de la foto aérea y la superficie catastral.
- `herramientas/modelo.py`: genera el Excel y `presentacion/cifras.js`. Para cambiar una hipótesis, editar este archivo y ejecutarlo.

El enfoque es de costes: construcción, campo, mantenimiento y viabilidad. Los ingresos no se proyectan aquí.
