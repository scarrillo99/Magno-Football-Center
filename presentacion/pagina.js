// Rellena las tablas de la página a partir de cifras.js (generado por herramientas/modelo.py).
(function () {
  const C = window.CIFRAS; if (!C) return;
  const $ = id => document.getElementById(id);
  const eur = n => new Intl.NumberFormat('de-DE', { maximumFractionDigits: 0 }).format(Math.round(n)) + ' €';
  const mill = n => new Intl.NumberFormat('es-ES', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(n / 1e6) + ' M€';
  const fila = (celdas, cls) => '<tr' + (cls ? ' class="' + cls + '"' : '') + '>' + celdas.map(c => typeof c === 'object' ? '<td class="d">' + c.v + '</td>' : '<td>' + c + '</td>').join('') + '</tr>';
  const fuente = k => C.fuentes[k] ? C.fuentes[k][0] : '';
  const b1 = C.f1.base, b2 = C.f2.base, s = C.s1;

  $('k-total').textContent = mill(C.total_compra);
  $('k-suelo').textContent = Math.round(s.total / C.total_compra * 100) + ' %';
  $('k-anual').textContent = eur(Math.round(C.coste_anual / 1000) * 1000);

  $('t-suelo').tBodies[0].innerHTML = [
    fila(['Superficie de las dos parcelas', { v: new Intl.NumberFormat('es-ES').format(s.m2) + ' m²' }]),
    fila(['Precio a ' + C.precio_m2 + ' €/m²', { v: eur(s.precio) }]),
    fila(['Transmisiones patrimoniales, 7 %', { v: eur(s.itp) }]),
    fila(['Notaría, registro y revisión legal (estimación)', { v: eur(s.notaria + s.revision) }]),
    fila(['Coste total del suelo', { v: eur(s.total) }], 'total')].join('');

  function tablaFase(id, obra, equipo, f, suelo, fondo) {
    const r = obra.map(p => fila([p[0] + (p[5] ? '<small>' + p[5] + '</small>' : ''), { v: eur(p[2]) }, fuente(p[4])]));
    r.push(fila(['Obra e instalaciones', { v: eur(f.obra) }, ''], 'total'));
    equipo.forEach(p => r.push(fila([p[0] + (p[5] ? '<small>' + p[5] + '</small>' : ''), { v: eur(p[2]) }, fuente(p[4])])));
    r.push(fila(['Honorarios de proyecto y dirección (7 %)', { v: eur(f.honorarios) }, fuente('honorarios')]));
    r.push(fila(['Estudios: topográfico, geotécnico y ambiental', { v: eur(f.estudios) }, fuente('estimacion')]));
    r.push(fila(['Impuesto de obra y tasa de licencia (5 %)', { v: eur(f.icio) }, fuente('icio')]));
    r.push(fila(['Prestación compensatoria por suelo rústico (10 %)', { v: eur(f.prestacion) }, fuente('prestacion')]));
    r.push(fila(['Contingencia (12 %)', { v: eur(f.contingencia) }, 'Criterio propio para obra en ladera sin topográfico']));
    r.push(fila(['Total construcción', { v: eur(f.construccion) }, ''], 'total'));
    if (fondo) r.push(fila(['Apertura y fondo de maniobra', { v: eur(f.fondo) }, fuente('estimacion')]));
    if (suelo) r.push(fila(['Compra de las dos parcelas, con impuestos y gastos', { v: eur(suelo.total) }, fuente('itp')]));
    if (suelo) r.push(fila(['Total fase 1', { v: eur(f.construccion + f.fondo + suelo.total) }, ''], 'total'));
    r.push(fila(['IVA a financiar, recuperable', { v: eur(f.iva) }, fuente('iva')]));
    $(id).tBodies[0].innerHTML = r.join('');
  }
  tablaFase('t-f1', C.obra1, C.equipo1, b1, s, true);
  tablaFase('t-f2', C.obra2, C.equipo2, b2, null, false);

  const partes = [['Suelo', s.total, '#c39a52'], ['Obra e instalaciones', b1.obra, '#3f8a56'], ['Equipamiento y maquinaria', b1.equipo, '#7fb893'],
    ['Honorarios, estudios y tributos', b1.honorarios + b1.estudios + b1.icio + b1.prestacion, '#8e979c'], ['Contingencia', b1.contingencia, '#e0a84e'], ['Fondo de maniobra', b1.fondo, '#5f6058']];
  $('barra').innerHTML = partes.map(p => '<i style="width:' + (p[1] / C.total_compra * 100) + '%;background:' + p[2] + '"></i>').join('');
  $('barra-ley').innerHTML = partes.map(p => '<span><i style="background:' + p[2] + '"></i>' + p[0] + ' · ' + eur(p[1]) + '</span>').join('');

  const m = [fila(['<strong>Campo 1</strong>', { v: '' }, ''])];
  C.mant1.forEach(p => m.push(fila([p[0], { v: eur(p[1]) }, fuente(p[2])])));
  m.push(fila(['Mantenimiento del campo 1', { v: eur(C.mant1.reduce((a, p) => a + p[1], 0)) }, ''], 'total'));
  C.recinto_l.forEach(p => m.push(fila([p[0], { v: eur(p[1]) }, fuente(p[2])])));
  m.push(fila(['Resto del recinto', { v: eur(C.recinto) }, ''], 'total'));
  m.push(fila(['Reserva de reposición', { v: eur(C.repo) }, 'Ver plan de reposición']));
  m.push(fila(['Coste anual del recinto, fase 1', { v: eur(C.coste_anual) }, ''], 'total'));
  const extra = C.mant2extra.reduce((a, p) => a + p[1], 0);
  m.push(fila(['Añadido por el segundo campo', { v: eur(extra + C.repo * 0.6) }, 'Segundo peón, materiales, agua y reposición']));
  $('t-mant').tBodies[0].innerHTML = m.join('');
  $('t-repo').tBodies[0].innerHTML = C.reposicion.map(p => fila([p[0], { v: eur(p[1]) }, { v: p[2] + ' años' }, { v: eur(p[1] / p[2]) }])).join('') +
    fila(['Reserva anual', { v: '' }, { v: '' }, { v: eur(C.repo) }], 'total');

  const cal = C.calendario, tot = [0, 0, 0, 0, 0];
  const filas = cal.map(l => { l[1].forEach((v, i) => tot[i] += v); return fila([l[0]].concat(l[1].map(v => ({ v: v ? eur(v) : '' })))); });
  let ac = 0; const acum = tot.map(v => (ac += v));
  $('t-caja').tBodies[0].innerHTML = filas.join('') + fila(['Salida neta del semestre'].concat(tot.map(v => ({ v: eur(v) }))), 'total') +
    fila(['Caja acumulada necesaria'].concat(acum.map(v => ({ v: eur(v) }))), 'total');

  $('t-umbral').tBodies[0].innerHTML = [
    fila(['Mantener el recinto abierto: campo, instalaciones y reposición', { v: eur(C.coste_anual) }]),
    fila(['Retribuir al 8 % el capital de la fase 1 (' + mill(C.total_compra) + ')', { v: eur(0.08 * C.total_compra) }]),
    fila(['Umbral anual con compra del suelo', { v: eur(C.umbral_compra) }], 'total')].join('');

  $('t-horas').tBodies[0].innerHTML = [['Fútbol 7, 60 minutos, hasta 5 jugadores', 350], ['Fútbol 11, 60 minutos', 1200]].map(p => fila([p[0], { v: eur(p[1]) }, { v: new Intl.NumberFormat('es-ES').format(Math.ceil(C.coste_anual / p[1])) }])).join('');
  (function () {
    const zonas = ['Gimnasio', 'Fisioterapia', 'Crioterapia', 'Readaptación', 'Análisis', 'Cámaras y dron', 'Nutrición, preparación física y psicología', 'Porterías y material de campo'], tz = z => C.equipos.filter(e => e[0] === z).reduce((a, e) => a + e[3] * e[4], 0);
    const txt = { 'Gimnasio': '300 m² de madera y cristal: jaulas, peso libre, máquinas, cardio, pista de sprint y medición de fuerza.', 'Fisioterapia': 'Cuatro camillas a la vez, con tecarterapia, ondas de choque, láser y ecógrafo.', 'Crioterapia': 'Cabina de cuerpo entero y crioterapia localizada.', 'Readaptación': 'Cinta antigravedad y dinamómetro isocinético para volver de una lesión con datos.', 'Análisis': 'Sala para diez personas con pantalla grande, puestos de analista y GPS.', 'Cámaras y dron': 'Cámaras 4K alrededor del campo, panorámicas tácticas, alta velocidad y dos drones: cada entrenamiento queda grabado.', 'Nutrición, preparación física y psicología': 'Tres despachos y sala de test. El jugador sigue con su equipo todo el año, también a distancia.', 'Porterías y material de campo': 'Porterías de aluminio móviles con ruedas y contrapeso: dos juegos de fútbol 11, dos de fútbol 7 y cuatro de entrenamiento.' };
    const I = C.invierno, n = v => new Intl.NumberFormat('de-DE').format(Math.round(v));
    $('t-cantera').tBodies[0].innerHTML = [['Horas de campo a la semana', r => r.horas], ['Grupos a la vez, de cuatro posibles', r => r.grupos], ['Jugadores por grupo', r => r.por_grupo], ['Jugadores inscritos, dos sesiones por semana', r => n(r.jugadores)], ['Parte ocupada del horario disponible', r => Math.round(r.ocupacion * 100) + ' %'], ['Ingresos de la temporada', r => eur(r.ingreso)], ['Entrenadores, a ' + I.entrenador + ' € la hora', r => eur(-r.entrenadores)], ['Coordinación y seguro', r => eur(-r.otros)]].map(f => fila([f[0]].concat(I.cantera.map(r => ({ v: f[1](r) }))))).join('') + fila(['Margen de la temporada'].concat(I.cantera.map(r => ({ v: eur(r.margen) }))), 'total') + fila(['Horas de césped consumidas'].concat(I.cantera.map(r => ({ v: n(r.horas_campo) }))));
    const tor = t => fila(['<strong>' + t.nombre + '</strong>', { v: '' }], 'total') + t.ingresos.map(x => fila([x[0], { v: eur(x[1]) }])).join('') + t.costes.map(x => fila([x[0], { v: eur(-x[1]) }])).join('') + fila(['Margen por torneo, con ' + t.horas_campo + ' horas de campo', { v: eur(t.margen) }], 'total');
    $('t-torneo').tBodies[0].innerHTML = tor(I.local) + tor(I.visita);
    $('t-torneos').tBodies[0].innerHTML = [['Torneos locales', r => r.locales], ['Torneos con academias visitantes', r => r.visita], ['Ingresos', r => eur(r.ingreso)], ['Costes', r => eur(-r.coste)]].map(f => fila([f[0]].concat(I.torneos.map(r => ({ v: f[1](r) }))))).join('') + fila(['Margen del invierno'].concat(I.torneos.map(r => ({ v: eur(r.margen) }))), 'total') + fila(['Horas de césped consumidas'].concat(I.torneos.map(r => ({ v: n(r.horas_campo) }))));
    const K = C.campo_d, st = i => K.partidas.reduce((a, p) => a + p[i], 0);
    $('t-campo').tBodies[0].innerHTML = K.partidas.map(p => fila([p[0] + (p[5] ? '<small>' + p[5] + '</small>' : ''), p[1], { v: eur(p[2]) }, { v: eur(p[3]) }, { v: eur(p[4]) }])).join('') + fila(['Campo terminado', '', { v: eur(st(2)) }, { v: eur(st(3)) }, { v: eur(st(4)) }], 'total') + fila(['Por metro cuadrado', '', { v: Math.round(st(2) / K.m2) + ' €' }, { v: Math.round(st(3) / K.m2) + ' €' }, { v: Math.round(st(4) / K.m2) + ' €' }]);
    const R = C.recinto_d, rr = [];
    R.grupos.forEach(g => { rr.push(fila(['<strong>' + g[0] + '</strong>', '', { v: eur(g[2][0]) }, { v: eur(g[2][1]) }, { v: eur(g[2][2]) }], 'total'));
      g[1].forEach(p => rr.push(fila([p[0] + (p[5] ? '<small>' + p[5] + '</small>' : ''), p[1], { v: eur(p[2]) }, { v: eur(p[3]) }, { v: eur(p[4]) }]))); });
    $('t-recinto').tBodies[0].innerHTML = rr.join('');
    Object.keys(window.FACT_T || {}).forEach(k => { const t = $('v-' + k); if (t) t.innerHTML = window.FACT_T[k]; });
    Object.keys(window.CLUBES_T || {}).forEach(k => { const t = $('v-' + k); if (t) t.innerHTML = window.CLUBES_T[k]; });
    Object.keys(window.F7_T || {}).forEach(k => { const t = $('v-' + k); if (t) t.innerHTML = window.F7_T[k]; });
    Object.keys(window.VIABLE_T || {}).forEach(k => { const t = $('v-' + k); if (t) t.innerHTML = window.VIABLE_T[k]; });
    const sv = C.servicio; $('t-servicio').tBodies[0].innerHTML = sv.precios.map(p => fila([eur(p[0]) + ' al mes', { v: eur(p[1]) }, { v: p[2] }])).join(''); $('sv-coste').textContent = eur(sv.coste);
    $('r-zonas').innerHTML = zonas.map(z => '<div class="tarjeta"><span class="etq">' + z + '</span><span class="cifra">' + eur(tz(z)) + '</span><p>' + txt[z] + '</p></div>').join('');
    const r = []; zonas.forEach(z => { r.push(fila(['<strong>' + z + '</strong>', '', { v: '' }, { v: '' }, { v: eur(tz(z)) }], 'total'));
      C.equipos.filter(e => e[0] === z).forEach(e => r.push(fila([e[1] + (z === 'Gimnasio' && !e[5] ? '<small>Añadido sobre lo visto en las fotos</small>' : ''), e[2], { v: e[3] }, { v: eur(e[4]) }, { v: eur(e[3] * e[4]) }]))); });
    r.push(fila(['Total equipamiento', '', { v: '' }, { v: '' }, { v: eur(C.equipos.reduce((a, e) => a + e[3] * e[4], 0)) }], 'total'));
    $('t-equipos').tBodies[0].innerHTML = r.join('');
    $('t-personal').tBodies[0].innerHTML = C.personal.map(p => fila([p[0], { v: p[1] }, { v: eur(p[3]) }])).join('') + fila(['Total', { v: '' }, { v: eur(C.personal.reduce((a, p) => a + p[3], 0)) }], 'total');
  })();
  const t = C.tramos;
  $('t-tramos').tBodies[0].innerHTML = [
    fila(['Promotor', { v: eur(t.previa) }, 'Estudios, topográfico, proyecto de actuación, expediente de agua y asesores', 'Ya comprometido']),
    fila(['Tramo A', { v: eur(t.a) }, 'Prima de la opción sobre el suelo, proyecto de ejecución y tasas', 'Informe urbanístico favorable y disponibilidad de agua por escrito']),
    fila(['Tramo B · suelo', { v: eur(t.b) }, 'Compra de las dos parcelas, impuestos y gastos', 'Autorización urbanística, licencia de obras y concesión de agua']),
    fila(['Tramo C · obra', { v: eur(t.c) }, 'Campo, sede, instalaciones, equipamiento y apertura', 'Obra a precio cerrado; desembolso por certificaciones']),
    fila(['Total fase 1', { v: eur(C.total_compra) }, '', ''], 'total')].join('');

  $('l-fuentes').innerHTML = Object.keys(C.fuentes).filter(k => C.fuentes[k][1].length).map(k =>
    '<li>' + C.fuentes[k][0] + ': ' + C.fuentes[k][1].map(f => '<a href="' + f[1] + '">' + f[0] + '</a>').join('; ') + '</li>').join('');

  // plano por fases
  const marco = $('plano');
  function plano(n) {
    fetch('plano-fase' + n + '.svg').then(r => r.ok ? r.text() : Promise.reject()).then(t => { marco.innerHTML = t; }).catch(() => {});
    $('pl1').setAttribute('aria-pressed', String(n === 1)); $('pl2').setAttribute('aria-pressed', String(n === 2));
  }
  $('pl1').addEventListener('click', () => plano(1)); $('pl2').addEventListener('click', () => plano(2));
  plano(1);
})();
