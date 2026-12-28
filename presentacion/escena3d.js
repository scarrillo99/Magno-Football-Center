// Escena 3D del recinto. Coordenadas del mundo: X = u (este), Z = -v (sur), Y = altura, en metros.
(function () {
  const D = window.MFC, T = window.THREE;
  const lienzo = document.getElementById('escena');
  const marco = document.getElementById('recorrido');
  if (!D || !T || !lienzo) { marco && marco.classList.add('sin3d'); return; }
  let renderer;
  try { renderer = new T.WebGLRenderer({ canvas: lienzo, antialias: true }); }
  catch (e) { marco.classList.add('sin3d'); return; }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;

  const CIELO = 0xdfe8ea;
  const escena = new T.Scene();
  escena.background = new T.Color(CIELO);
  escena.fog = new T.Fog(CIELO, 600, 1700);
  const camara = new T.PerspectiveCamera(42, 1, 0.3, 3000);

  escena.add(new T.HemisphereLight(0xffffff, 0x8f8a70, 0.78));
  const sol = new T.DirectionalLight(0xfff1d6, 0.95);
  sol.position.set(-150, 260, 190);
  sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048);
  Object.assign(sol.shadow.camera, { left: -280, right: 280, top: 280, bottom: -280, near: 10, far: 800 });
  sol.target.position.set(110, 0, 0);
  escena.add(sol, sol.target);

  function lienzoTex(w, h, fn, rx, ry) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h);
    const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; if (rx) t.repeat.set(rx, ry || 1);
    t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t;
  }
  let semilla = 7; const azar = () => (semilla = (semilla * 16807) % 2147483647) / 2147483647;
  function ruido(x, w, h, n, a) { for (let i = 0; i < n; i++) { x.fillStyle = 'rgba(' + (azar() < 0.5 ? '0,0,0' : '255,255,255') + ',' + (azar() * a) + ')'; x.fillRect(azar() * w, azar() * h, 2, 2); } }
  const texMadera = (base, junta) => lienzoTex(256, 256, (x, w, h) => {
    x.fillStyle = base; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 16; i++) { x.fillStyle = 'rgba(0,0,0,' + (0.02 + azar() * 0.1) + ')'; x.fillRect(i * 16, 0, 16, h); x.fillStyle = junta; x.fillRect(i * 16, 0, 1.5, h); }
    ruido(x, w, h, 1200, 0.07);
  }, 3, 1);
  const texGrano = (base, n, a) => lienzoTex(256, 256, (x, w, h) => { x.fillStyle = base; x.fillRect(0, 0, w, h); ruido(x, w, h, n, a); }, 6, 6);
  const MT = (map, extra) => new T.MeshLambertMaterial(Object.assign({ map }, extra || {}));
  const M = (color, extra) => new T.MeshLambertMaterial(Object.assign({ color }, extra || {}));
  const mat = {
    crema: M(0xf1efe6), madera: MT(texMadera('#c79a68', 'rgba(70,45,20,.5)')), maderaOscura: MT(texMadera('#4f3d2e', 'rgba(15,10,5,.6)')), tarima: MT(texMadera('#b58f62', 'rgba(60,40,20,.45)')), piedra: M(0x8d8d88), estuco: MT(texGrano('#f1ecdf', 2500, 0.04), { emissive: 0x4a463c }), asfalto: MT(texGrano('#5d5e5c', 3000, 0.08)), pino: M(0x2f5d3a), maderaClara: MT(texMadera('#dcae72', 'rgba(90,60,25,.35)'), { side: T.DoubleSide }), teja: M(0x2e2e2c, { side: T.DoubleSide }), blanco: M(0xdcc096, { side: T.BackSide }),
    cristal: new T.MeshBasicMaterial({ color: 0xbfe3ee, transparent: true, opacity: 0.2, side: T.DoubleSide, depthWrite: false }), goma: M(0x4a4f55), azul: M(0x3f7fb5), granate: M(0x9a3b45), tartan: M(0x3f9a4f), gres: M(0xd8cdb8), piscina: M(0x1f5560), tejado: M(0x2a2a26), negro: M(0x141412), oro: M(0xc39a52), acero: M(0x8e979c),
    grava: M(0xb7b09c), agua: M(0x4aa3c4), vidrio: M(0x24343c), tronco: M(0x5b4a35),
    olivo: M(0x6f7f4a), arbol: M(0x3f6b3a), tierra: M(0xa39a7c), borde: M(0x2c7a4a),
    foco: new T.MeshBasicMaterial({ color: 0xfff3c4 }), red: new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.16, side: T.DoubleSide, depthWrite: false }),
    valla: new T.MeshBasicMaterial({ color: 0x1f2b24, transparent: true, opacity: 0.28, side: T.DoubleSide, depthWrite: false }),
    franja: new T.MeshBasicMaterial({ color: 0xc8402f, transparent: true, opacity: 0.26, depthWrite: false }),
  };

  const fase1 = new T.Group(), fase2 = new T.Group(), soloFase1 = new T.Group();
  escena.add(fase1, fase2, soloFase1);
  // versiones: completa (muro, piscina, crioterapia de cuerpo entero) y viable (malla con seto, una parcela en fase 1)
  const gCompleta = new T.Group(), gViable = new T.Group(), gViable1 = new T.Group(), gViable2 = new T.Group();
  escena.add(gCompleta, gViable, gViable1, gViable2);

  function sombra(m, proyecta) { m.castShadow = proyecta !== false; m.receiveShadow = true; return m; }
  function caja(grupo, u0, u1, v0, v1, alto, material, y0) {
    const m = sombra(new T.Mesh(new T.BoxGeometry(Math.abs(u1 - u0), alto, Math.abs(v1 - v0)), material));
    m.position.set((u0 + u1) / 2, (y0 || 0) + alto / 2, -(v0 + v1) / 2);
    grupo.add(m); return m;
  }
  function plano(grupo, u0, u1, v0, v1, material, y) {
    const m = new T.Mesh(new T.PlaneGeometry(Math.abs(u1 - u0), Math.abs(v1 - v0)), material);
    m.rotation.x = -Math.PI / 2; m.position.set((u0 + u1) / 2, y, -(v0 + v1) / 2); m.receiveShadow = true;
    grupo.add(m); return m;
  }
  function poligono(grupo, puntos, material, y) {
    const s = new T.Shape(puntos.map(p => new T.Vector2(p[0], p[1])));
    const m = new T.Mesh(new T.ShapeGeometry(s), material);
    m.rotation.x = -Math.PI / 2; m.position.y = y; grupo.add(m); return m;   // (x, y) de la forma -> (X, -Z)
  }
  function dentro(p, poli) {
    let c = false;
    for (let i = 0, j = poli.length - 1; i < poli.length; j = i++) {
      const a = poli[i], b = poli[j];
      if ((a[1] > p[1]) !== (b[1] > p[1]) && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]) c = !c;
    }
    return c;
  }

  // ---- cielo, sierra al norte y mar al sur ----
  escena.add(new T.Mesh(new T.SphereGeometry(2700, 24, 12), new T.MeshBasicMaterial({ side: T.BackSide, fog: false, depthWrite: false, map: lienzoTex(4, 256, (x, w, h) => {
    const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#3f7fbe'); g.addColorStop(0.42, '#9ec3df'); g.addColorStop(0.5, '#dfe8ea'); g.addColorStop(1, '#dfe8ea'); x.fillStyle = g; x.fillRect(0, 0, w, h); }) })));
  [[-900, -1500, 480, 210], [-420, -1620, 560, 330], [60, -1750, 720, 470], [560, -1650, 620, 360], [1050, -1520, 520, 250]].forEach((m, i) => {
    const c = new T.Mesh(new T.ConeGeometry(m[2], m[3], 7), new T.MeshLambertMaterial({ color: i % 2 ? 0x6f7f90 : 0x66778a, fog: false, flatShading: true }));
    c.position.set(m[0], m[3] / 2 - 12, m[1]); c.rotation.y = i * 1.3; escena.add(c); });
  (function () { const mar = new T.Mesh(new T.PlaneGeometry(5000, 900), new T.MeshBasicMaterial({ color: 0x6f9dbd, fog: false })); mar.rotation.x = -Math.PI / 2; mar.position.set(100, -0.2, 1750); escena.add(mar); })();

  // ---- terreno: foto aérea real como suelo ----
  const lejos = new T.Mesh(new T.PlaneGeometry(4000, 4000), M(0x7f8468));
  lejos.rotation.x = -Math.PI / 2; lejos.position.y = -0.4; escena.add(lejos);
  const foto = new T.Group();
  const texFoto = new T.TextureLoader().load('aerea.jpg', () => pintar());
  texFoto.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const suelo = new T.Mesh(new T.PlaneGeometry(D.foto.ancho, D.foto.alto), new T.MeshLambertMaterial({ map: texFoto }));
  suelo.rotation.x = -Math.PI / 2; suelo.receiveShadow = true; foto.add(suelo);
  foto.position.set(D.foto.centro[0], 0, -D.foto.centro[1]); foto.rotation.y = D.foto.giro;
  escena.add(foto);

  function contorno(grupo, puntos, color) {
    const g = new T.BufferGeometry().setFromPoints(puntos.concat([puntos[0]]).map(p => new T.Vector3(p[0], 0.35, -p[1])));
    grupo.add(new T.Line(g, new T.LineBasicMaterial({ color })));
  }
  // explanada de la zona construida, para que de cerca no se vea la foto ampliada
  const explanada = M(0xd3c9ab);
  poligono(fase1, [[38, 8], [209, 8], [211, 90], [40, 90]], explanada, 0.05).receiveShadow = true;
  poligono(fase2, [[100, 8], [209, 8], [211, -100], [128, -100], [100, -64]], explanada, 0.05).receiveShadow = true;

  // ---- campo de césped con sus líneas ----
  function texturaCampo() {
    const c = document.createElement('canvas'); c.width = 1050; c.height = 680;
    const x = c.getContext('2d');
    for (let i = 0; i < 14; i++) { x.fillStyle = i % 2 ? '#2f9a57' : '#2a8c4e'; x.fillRect(i * 75, 0, 75, 680); }
    ruido(x, 1050, 680, 14000, 0.05);
    x.strokeStyle = '#f4f7f2'; x.lineWidth = 3;
    x.strokeRect(2, 2, 1046, 676);
    x.beginPath(); x.moveTo(525, 0); x.lineTo(525, 680); x.stroke();
    x.beginPath(); x.arc(525, 340, 91.5, 0, Math.PI * 2); x.stroke();
    [[2, 1], [1048, -1]].forEach(([px, s]) => {
      x.strokeRect(Math.min(px, px + s * 165), 340 - 201.5, 165, 403);
      x.strokeRect(Math.min(px, px + s * 55), 340 - 91.5, 55, 183);
      x.beginPath(); x.arc(px + s * 110, 340, 3, 0, Math.PI * 2); x.fillStyle = '#f4f7f2'; x.fill();
    });
    const t = new T.CanvasTexture(c); t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t;
  }
  const matCampo = new T.MeshLambertMaterial({ map: texturaCampo() });
  function porteria(grupo, x, z, giro) {
    const g = new T.Group(), b = new T.MeshLambertMaterial({ color: 0xffffff });
    [[-3.66, 1.22, 0, 0.12, 2.44, 0.12], [3.66, 1.22, 0, 0.12, 2.44, 0.12], [0, 2.44, 0, 7.44, 0.12, 0.12]].forEach(p => {
      const m = new T.Mesh(new T.BoxGeometry(p[3], p[4], p[5]), b); m.position.set(p[0], p[1], p[2]); g.add(m);
    });
    const r = new T.Mesh(new T.PlaneGeometry(7.3, 2.4), mat.red); r.position.set(0, 1.2, -1.6); g.add(r);
    g.position.set(x, 0, z); g.rotation.y = giro; grupo.add(g);
  }
  function campo(grupo, c, cruzado) {
    const [u0, u1, v0, v1] = c, cx = (u0 + u1) / 2, cz = -(v0 + v1) / 2;
    plano(grupo, u0 - 1.2, u1 + 1.2, v0 - 1.2, v1 + 1.2, mat.borde, 0.12);
    const m = new T.Mesh(new T.PlaneGeometry(105, 68), matCampo);
    m.rotation.x = -Math.PI / 2; if (cruzado) m.rotation.z = Math.PI / 2;
    m.position.set(cx, 0.16, cz); m.receiveShadow = true; grupo.add(m);
    if (cruzado) {
      porteria(grupo, cx, -v0, Math.PI); porteria(grupo, cx, -v1, 0);
      [-v0 + 4, -v1 - 4].forEach(z => { const r = new T.Mesh(new T.PlaneGeometry(74, 6), mat.red); r.position.set(cx, 3, z); grupo.add(r); });
    } else {
      porteria(grupo, u0, cz, -Math.PI / 2); porteria(grupo, u1, cz, Math.PI / 2);
      [u0 - 4, u1 + 4].forEach(x => { const r = new T.Mesh(new T.PlaneGeometry(74, 6), mat.red); r.rotation.y = Math.PI / 2; r.position.set(x, 3, cz); grupo.add(r); });
    }
  }
  campo(fase1, D.campo1, false);
  [[128, 60, 0], [136, 48, 0], [141, 66, 0], [150, 55, 1], [158, 44, 1], [163, 62, 0], [171, 50, 1], [178, 58, 1], [150, 30, 2], [118, 54, 2]].forEach(j => persona(fase1, j[0], j[1], [0xf1efe6, 0x141412, 0xc39a52][j[2]], 0.16));
  [[160, -30, 0], [172, -52, 1], [181, -40, 0], [166, -66, 1], [176, -20, 2]].forEach(j => persona(fase2, j[0], j[1], [0xf1efe6, 0x9a3b45, 0xc39a52][j[2]], 0.16));
  campo(fase2, D.campo2, true);
  // opciones: fútbol 7 de 50 × 30 m en la parcela sur (versión completa) y zona de calentamiento en la banda sur de la parcela norte (viable)
  const gF7 = new T.Group(); escena.add(gF7);
  (function () {
    const [u0, u1, v0, v1] = [104, 134, -54, -4], cx = (u0 + u1) / 2, cz = -(v0 + v1) / 2;
    plano(gF7, u0 - 2, u1 + 2, v0 - 2, v1 + 2, mat.borde, 0.12);
    const tex = lienzoTex(300, 500, (x, W, H) => { for (let i = 0; i < 10; i++) { x.fillStyle = i % 2 ? '#3aa75e' : '#44b869'; x.fillRect(0, i * H / 10, W, H / 10); } ruido(x, W, H, 5000, 0.05);
      x.strokeStyle = '#f4f7f2'; x.lineWidth = 3; x.strokeRect(2, 2, W - 4, H - 4); x.beginPath(); x.moveTo(0, H / 2); x.lineTo(W, H / 2); x.stroke(); x.beginPath(); x.arc(W / 2, H / 2, 60, 0, 7); x.stroke();
      x.strokeRect(W / 2 - 90, 2, 180, 90); x.strokeRect(W / 2 - 90, H - 92, 180, 90); });
    tex.repeat.set(1, 1); const m = new T.Mesh(new T.PlaneGeometry(30, 50), MT(tex)); m.rotation.x = -Math.PI / 2; m.position.set(cx, 0.16, cz); m.receiveShadow = true; gF7.add(m);
    [v0, v1].forEach(v => { caja(gF7, cx - 3, cx - 2.9, v - 0.05, v + 0.05, 2, mat.crema, 0.16); caja(gF7, cx + 2.9, cx + 3, v - 0.05, v + 0.05, 2, mat.crema, 0.16); caja(gF7, cx - 3, cx + 3, v - 0.05, v + 0.05, 0.1, mat.crema, 2.1); });
    [[112, -20, 0], [124, -14, 0], [118, -30, 2], [110, -42, 1], [127, -46, 1]].forEach(j => persona(gF7, j[0], j[1], [0xf1efe6, 0x141412, 0xc39a52][j[2]], 0.16));
    const z = [100, 160, 1.5, 13.5]; plano(gViable, z[0] - 0.6, z[1] + 0.6, z[2] - 0.6, z[3] + 0.6, mat.borde, 0.12);
    const tz = lienzoTex(600, 120, (x, W, H) => { for (let i = 0; i < 12; i++) { x.fillStyle = i % 2 ? '#3aa75e' : '#44b869'; x.fillRect(i * W / 12, 0, W / 12, H); } ruido(x, W, H, 4000, 0.05); x.strokeStyle = '#f4f7f2'; x.lineWidth = 3; x.strokeRect(2, 2, W - 4, H - 4); });
    tz.repeat.set(1, 1); const mz = new T.Mesh(new T.PlaneGeometry(60, 12), MT(tz)); mz.rotation.x = -Math.PI / 2; mz.position.set(130, 0.16, -7.5); mz.receiveShadow = true; gViable.add(mz);
    [[108, 6], [112, 9], [116, 6], [120, 9], [140, 7], [146, 8]].forEach(j => persona(gViable, j[0], j[1], 0xf1efe6, 0.16));
  })();

  // ---- módulos de madera, gimnasio acristalado y zona de recuperación ----
  function cubierta(grupo, u0, u1, v0, v1, yBase, alto, material) {       // a dos aguas, cumbrera a lo largo de v
    const w = (u1 - u0) / 2 + 0.7, f = new T.Shape([new T.Vector2(-w, 0), new T.Vector2(w, 0), new T.Vector2(0, alto)]);
    const m = sombra(new T.Mesh(new T.ExtrudeGeometry(f, { depth: (v1 - v0) + 1, bevelEnabled: false }), material));
    m.position.set((u0 + u1) / 2, yBase, -v1 - 0.5); grupo.add(m); return m;
  }
  function ventanas(grupo, u0, u1, v0, v1) {
    const n = Math.max(2, Math.round((v1 - v0) / 3));
    for (let i = 0; i < n; i++) { const v = v0 + (i + 0.5) * (v1 - v0) / n;
      [u0 - 0.03, u0 + 0.19].forEach(u => { const w = new T.Mesh(new T.PlaneGeometry(1.3, 1.3), mat.vidrio); w.rotation.y = u < u0 ? -Math.PI / 2 : Math.PI / 2; w.position.set(u, 1.85, -v); grupo.add(w); }); }
  }
  // módulo de madera hueco: tres paredes, fachada este acristalada, techo de madera y cubierta a dos aguas
  function modulo(grupo, u0, u1, v0, v1, suelo) {
    const h = 2.8, e = 0.16;
    caja(grupo, u0 - 0.1, u1 + 0.1, v0 - 0.1, v1 + 0.1, 0.2, mat.negro, 0);
    plano(grupo, u0, u1, v0, v1, suelo || mat.tarima, 0.22);
    caja(grupo, u0, u0 + e, v0, v1, h, mat.madera, 0.2); caja(grupo, u0, u1, v0, v0 + e, h, mat.madera, 0.2); caja(grupo, u0, u1, v1 - e, v1, h, mat.madera, 0.2);
    const n = Math.max(2, Math.round((v1 - v0) / 3.2));
    for (let i = 0; i <= n; i++) { const v = v0 + i * (v1 - v0) / n; caja(grupo, u1 - 0.14, u1, v - 0.07, v + 0.07, h, mat.maderaOscura, 0.2); }
    const gl = new T.Mesh(new T.PlaneGeometry(v1 - v0, 2.2), mat.cristal); gl.rotation.y = Math.PI / 2; gl.position.set(u1 - 0.07, 1.3, -(v0 + v1) / 2); grupo.add(gl);
    caja(grupo, u1 - 0.14, u1, v0, v1, 0.6, mat.madera, 2.4);
    const t = new T.Mesh(new T.PlaneGeometry(u1 - u0, v1 - v0), mat.maderaClara); t.rotation.x = Math.PI / 2; t.position.set((u0 + u1) / 2, 2.95, -(v0 + v1) / 2); grupo.add(t);
    cubierta(grupo, u0, u1, v0, v1, 3.0, 1.5, mat.teja); ventanas(grupo, u0, u1, v0, v1);
  }
  // ---- mobiliario y personas ----
  function mesa(g, u, v, w, d, m) { caja(g, u - w / 2, u + w / 2, v - d / 2, v + d / 2, 0.05, m || mat.maderaClara, 0.95);
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(q => { const a = u + q[0] * (w / 2 - 0.08), b = v + q[1] * (d / 2 - 0.08); caja(g, a - 0.03, a + 0.03, b - 0.03, b + 0.03, 0.73, mat.negro, 0.22); }); }
  function silla(g, u, v, dir, m) { caja(g, u - 0.23, u + 0.23, v - 0.23, v + 0.23, 0.08, m || mat.negro, 0.62); const b = v + (dir || -1) * 0.22; caja(g, u - 0.23, u + 0.23, b - 0.03, b + 0.03, 0.5, m || mat.negro, 0.7); caja(g, u - 0.04, u + 0.04, v - 0.04, v + 0.04, 0.4, mat.acero, 0.22); }
  function pantalla(g, u, v, ancho, alto, y, giro, imagen) {
    const p = new T.Mesh(new T.BoxGeometry(ancho, alto, 0.06), mat.negro); p.position.set(u, y, -v); p.rotation.y = giro || 0; g.add(p);
    const i = new T.Mesh(new T.PlaneGeometry(ancho - 0.1, alto - 0.1), imagen || new T.MeshBasicMaterial({ color: 0x27414d })); i.position.z = 0.035; p.add(i); return p; }
  function camilla(g, u, v) { caja(g, u - 0.35, u + 0.35, v - 1, v + 1, 0.12, mat.crema, 0.78); caja(g, u - 0.28, u + 0.28, v - 0.8, v + 0.8, 0.56, mat.negro, 0.22); }
  function persona(g, u, v, color, y0) { y0 = y0 || 0.2;
    const neutro = y0 > 0.17; const c = sombra(new T.Mesh(new T.CylinderGeometry(0.2, 0.16, 0.75, 8), M(neutro ? 0xe4e1d8 : color))); c.position.set(u, y0 + 1.15, -v); g.add(c);
    const p = sombra(new T.Mesh(new T.CylinderGeometry(0.15, 0.11, 0.8, 8), M(neutro ? 0xd2cfc6 : 0x1c1c1c))); p.position.set(u, y0 + 0.4, -v); g.add(p);
    const k = new T.Mesh(new T.SphereGeometry(0.13, 10, 8), M(neutro ? 0xe4e1d8 : 0xd9a983)); k.position.set(u, y0 + 1.68, -v); g.add(k); }
  function planta(g, u, v) { caja(g, u - 0.22, u + 0.22, v - 0.22, v + 0.22, 0.45, mat.negro, 0.22); const c = new T.Mesh(new T.SphereGeometry(0.42, 8, 6), mat.arbol); c.position.set(u, 1.2, -v); c.scale.y = 1.5; g.add(c); }
  const pantallaCampo = () => new T.MeshBasicMaterial({ map: matCampo.map });
  function oficinas(g, u0, u1, v0, v1) {
    modulo(g, u0, u1, v0, v1);
    caja(g, u0 + 4, u0 + 8, v1 - 3.2, v1 - 2.5, 1.1, mat.maderaOscura, 0.22); caja(g, u0 + 4, u0 + 8, v1 - 2.5, v1 - 2.46, 0.25, mat.oro, 0.8); persona(g, u0 + 6, v1 - 3.8, 0x141412);   // recepción
    for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) { const u = u0 + 2.2 + j * 3.2, v = v0 + 3 + i * 2.6;                                                      // puestos
      mesa(g, u, v, 1.6, 0.8); pantalla(g, u, v + 0.22, 0.6, 0.36, 1.26, 0); silla(g, u, v - 0.7, -1); }
    persona(g, u0 + 2.2, v0 + 4.9, 0xc39a52); persona(g, u0 + 5.4, v0 + 2.3, 0xf1efe6);
    mesa(g, u1 - 3, v0 + 4.5, 1.4, 3.8, mat.maderaOscura); for (let k = 0; k < 4; k++) { const u = u1 - 3, v = v0 + 3.2 + k * 0.85; caja(g, u - 1.25, u - 0.8, v - 0.23, v + 0.23, 0.5, mat.negro, 0.22); caja(g, u + 0.8, u + 1.25, v - 0.23, v + 0.23, 0.5, mat.negro, 0.22); }
    pantalla(g, u0 + 0.2, v0 + 6, 2.6, 1.4, 1.9, Math.PI / 2, pantallaCampo());
    caja(g, u1 - 4.2, u1 - 1.2, v1 - 6.4, v1 - 5.5, 0.45, mat.crema, 0.22); caja(g, u1 - 4.2, u1 - 1.2, v1 - 5.6, v1 - 5.4, 0.85, mat.crema, 0.22); caja(g, u1 - 3.3, u1 - 2.1, v1 - 8, v1 - 7.3, 0.4, mat.maderaOscura, 0.22);
    planta(g, u0 + 0.7, v1 - 0.8); planta(g, u1 - 0.8, v1 - 0.8); planta(g, u1 - 0.8, v0 + 0.8);
  }
  function vestuarios(g, u0, u1, v0, v1) {
    modulo(g, u0, u1, v0, v1, mat.gres);
    caja(g, u0 + 0.2, u0 + 0.7, v0 + 0.6, v1 - 0.6, 1.9, mat.acero, 0.22); caja(g, u0 + 1.2, u0 + 1.7, v0 + 0.8, v1 - 0.8, 0.45, mat.maderaClara, 0.22);
    caja(g, u0 + 5.5, u0 + 6.5, v0 + 2, v1 - 2, 0.45, mat.maderaClara, 0.22); caja(g, u1 - 2.4, u1 - 1.9, v0 + 0.8, v1 - 0.8, 0.45, mat.maderaClara, 0.22);
  }
  function salud(g, u0, u1, v0, v1) {
    modulo(g, u0, u1, v0, v1);
    [v0 + 6.4, v0 + 12, v0 + 17.4].forEach(v => { const m = new T.Mesh(new T.PlaneGeometry(u1 - u0 - 2.6, 2.6), mat.cristal); m.position.set(u0 + (u1 - u0 - 2.6) / 2, 1.5, -v); g.add(m); caja(g, u0, u1 - 2.6, v - 0.05, v + 0.05, 0.12, mat.maderaOscura, 2.8); });
    pantalla(g, (u0 + u1) / 2, v0 + 0.22, 4.4, 2.3, 1.7, Math.PI, pantallaCampo());                                                      // sala de análisis
    for (let f = 0; f < 2; f++) for (let k = 0; k < 5; k++) silla(g, u0 + 2 + k * 1.7, v0 + 3 + f * 1.5, 1, mat.maderaOscura);
    mesa(g, u1 - 2, v0 + 5.3, 1.5, 0.7); pantalla(g, u1 - 2, v0 + 5.1, 0.6, 0.36, 1.26, 0); persona(g, u1 - 2, v0 + 5.9, 0x141412);
    caja(g, u0 + 1.5, u0 + 4, v0 + 8, v0 + 9, 0.3, mat.negro, 0.22); caja(g, u0 + 1.9, u0 + 3.2, v0 + 8.1, v0 + 8.9, 1.0, mat.crema, 0.5); caja(g, u0 + 3.5, u0 + 3.6, v0 + 8.1, v0 + 8.9, 1.5, mat.acero, 0.22);   // cinta antigravedad
    caja(gCompleta, u0 + 6.5, u0 + 7.4, v0 + 8.2, v0 + 9.2, 0.55, mat.negro, 0.22); caja(gCompleta, u0 + 6.5, u0 + 7.4, v0 + 9.1, v0 + 9.3, 1.1, mat.negro, 0.22); caja(gCompleta, u0 + 7.6, u0 + 8.1, v0 + 8.4, v0 + 9, 1.3, mat.acero, 0.22);  // isocinético
    persona(g, u0 + 2.6, v0 + 8.5, 0xc39a52, 0.55);
    for (let k = 0; k < 4; k++) { camilla(g, u0 + 1.6 + k * 2.5, v0 + 14.6); caja(g, u0 + 2.5 + k * 2.5, u0 + 2.9 + k * 2.5, v0 + 15.2, v0 + 15.6, 0.9, mat.acero, 0.22); }                 // fisioterapia, cuatro camillas
    persona(g, u0 + 2.4, v0 + 14.2, 0xf1efe6); persona(g, u0 + 7.4, v0 + 14.9, 0xf1efe6);
    const crio = sombra(new T.Mesh(new T.CylinderGeometry(0.75, 0.75, 2.2, 20), mat.acero)); crio.position.set(u0 + 1.6, 1.32, -(v0 + 19.5)); gCompleta.add(crio);          // crioterapia
    const aro = new T.Mesh(new T.CylinderGeometry(0.78, 0.78, 0.12, 20), new T.MeshBasicMaterial({ color: 0x8fe0f5 })); aro.position.set(u0 + 1.6, 2.3, -(v0 + 19.5)); gCompleta.add(aro);
    for (let k = 0; k < 3; k++) { mesa(g, u0 + 4.6 + k * 2.3, v0 + 20.3, 1.4, 0.7); silla(g, u0 + 4.6 + k * 2.3, v0 + 19.6, -1); }                                  // despachos
  }
  function gimnasio(grupo, u0, u1, v0, v1) {
    const cx = (u0 + u1) / 2, alto = 3.6;
    plano(grupo, u0, u1, v0, v1, mat.goma, 0.22);                                              // suelo técnico por zonas
    plano(grupo, cx + 1.4, u1, v0, v1, mat.azul, 0.23); plano(grupo, u0, cx - 3.4, v0 + 13, v1, mat.granate, 0.23);
    const c = document.createElement('canvas'); c.width = 64; c.height = 512; const x = c.getContext('2d');
    x.fillStyle = '#3f9a4f'; x.fillRect(0, 0, 64, 512); x.strokeStyle = '#fff'; x.lineWidth = 3; x.strokeRect(2, 2, 60, 508);
    for (let i = 1; i < 25; i++) { x.beginPath(); x.moveTo(8, i * 20.5); x.lineTo(56, i * 20.5); x.stroke(); }
    const pista = new T.Mesh(new T.PlaneGeometry(2.6, v1 - v0 - 1), new T.MeshLambertMaterial({ map: new T.CanvasTexture(c) }));
    pista.rotation.x = -Math.PI / 2; pista.position.set(cx - 1, 0.25, -(v0 + v1) / 2); grupo.add(pista);
    for (let v = v0; v <= v1 + 0.01; v += (v1 - v0) / 5) [u0, u1].forEach(u => caja(grupo, u - 0.14, u + 0.14, v - 0.14, v + 0.14, alto, mat.madera, 0.2));
    [[u0, v0, u0, v1], [u1, v0, u1, v1], [u0, v0, u1, v0], [u0, v1, u1, v1]].forEach(l => {            // paños de cristal
      const largo = Math.hypot(l[2] - l[0], l[3] - l[1]), m = new T.Mesh(new T.PlaneGeometry(largo, 2.5), mat.cristal);
      m.position.set((l[0] + l[2]) / 2, 1.5, -(l[1] + l[3]) / 2); if (l[0] === l[2]) m.rotation.y = Math.PI / 2; grupo.add(m);
      const z = new T.Mesh(new T.PlaneGeometry(largo, 0.9), mat.maderaClara); z.position.set((l[0] + l[2]) / 2, 3.25, -(l[1] + l[3]) / 2); if (l[0] === l[2]) z.rotation.y = Math.PI / 2; grupo.add(z);
    });
    cubierta(grupo, u0, u1, v0, v1, alto + 0.2, 1.7, mat.maderaClara);
    for (let v = v0 + 2; v < v1; v += 2.6) caja(grupo, u0, u1, v - 0.1, v + 0.1, 0.3, mat.maderaClara, alto - 0.1);   // vigas
    for (let i = 0; i < 4; i++) {                                                               // racks
      const v = v0 + 4 + i * 2.6, u = u0 + 2.4;
      [[u - 0.9, v - 0.6], [u + 0.9, v - 0.6], [u - 0.9, v + 0.6], [u + 0.9, v + 0.6]].forEach(q => caja(grupo, q[0] - 0.05, q[0] + 0.05, q[1] - 0.05, q[1] + 0.05, 2.5, mat.negro, 0.25));
      caja(grupo, u - 0.95, u + 0.95, v - 0.65, v - 0.55, 0.08, mat.negro, 2.7); caja(grupo, u - 0.95, u + 0.95, v + 0.55, v + 0.65, 0.08, mat.negro, 2.7);
      caja(grupo, u - 1.1, u + 1.1, v - 0.03, v + 0.03, 0.06, mat.acero, 1.45);
      [u - 1.05, u + 1.05].forEach(q => { const d = new T.Mesh(new T.CylinderGeometry(0.23, 0.23, 0.08, 16), i % 2 ? mat.oro : mat.tartan); d.rotation.z = Math.PI / 2; d.position.set(q, 1.48, -v); grupo.add(d); });
    }
    for (let i = 0; i < 6; i++) { const v = v0 + 15 + i * 1.3;                                  // bicicletas
      caja(grupo, u0 + 1.2, u0 + 2.3, v - 0.2, v + 0.2, 0.55, mat.negro, 0.5); caja(grupo, u0 + 2.2, u0 + 2.32, v - 0.25, v + 0.25, 0.7, mat.negro, 0.7); }
    for (let i = 0; i < 4; i++) { const v = v0 + 3 + i * 5.2;                                   // máquinas y bancos
      caja(grupo, u1 - 3, u1 - 1.2, v - 0.5, v + 0.5, 1.5, mat.acero, 0.25); caja(grupo, u1 - 2.8, u1 - 1.4, v + 1.4, v + 1.9, 0.5, mat.negro, 0.25); }
    caja(grupo, u1 - 0.9, u1 - 0.4, v0 + 1, v1 - 1, 0.9, mat.negro, 0.25);                       // mancuernero
    for (let i = 0; i < 3; i++) { const v = v1 - 2 - i * 1.5; caja(grupo, cx + 2, cx + 4, v - 0.4, v + 0.4, 0.25, mat.negro, 0.25); caja(grupo, cx + 3.8, cx + 3.95, v - 0.4, v + 0.4, 1.2, mat.acero, 0.25); }   // cintas de correr
    persona(grupo, u0 + 2.4, v0 + 5.3, 0xc39a52, 0.25); persona(grupo, cx - 1, v0 + 9, 0xf1efe6, 0.25); persona(grupo, cx + 3, v1 - 2, 0x9a3b45, 0.5); persona(grupo, u1 - 2.2, v0 + 9.6, 0x141412, 0.25);
  }
  function recuperacion(grupo, u0, u1, v0, v1) {
    modulo(grupo, u0, u1, v0, v1);
    const dentro_ = sombra(new T.Mesh(new T.BoxGeometry(u1 - u0 - 0.3, 2.7, v1 - v0 - 0.3), mat.blanco), false); dentro_.position.set((u0 + u1) / 2, 1.6, -(v0 + v1) / 2); grupo.add(dentro_);
    plano(grupo, u0 + 0.15, u1 - 0.15, v0 + 0.15, v1 - 0.15, mat.gres, 0.27);
    function vaso(a, b, c, d, color) { plano(grupo, a, b, c, d, mat.piscina, 0.29); const w = new T.Mesh(new T.PlaneGeometry(b - a - 0.5, d - c - 0.5), new T.MeshBasicMaterial({ color, transparent: true, opacity: 0.82 })); w.rotation.x = -Math.PI / 2; w.position.set((a + b) / 2, 0.31, -(c + d) / 2); grupo.add(w); }
    vaso(u0 + 5, u1 - 1, v0 + 4.5, v1 - 1.2, 0x2f8f9a); vaso(u0 + 1, u0 + 4, v0 + 7, v1 - 1.2, 0x7fd0e0);
    caja(grupo, u1 - 1.1, u1 - 0.7, (v0 + v1) / 2 + 1, (v0 + v1) / 2 + 2, 1.1, mat.acero, 0.3);                // cañón de cascada
    [[u0 + 5.6, v0 + 4.5], [u0 + 6.2, v0 + 4.5]].forEach(q => caja(grupo, q[0] - 0.03, q[0] + 0.03, q[1] - 0.03, q[1] + 0.03, 1.1, mat.acero, 0.3));
    [0, 1].forEach(i => caja(grupo, u0 + 1 + i * 2.6, u0 + 3 + i * 2.6, v0 + 1, v0 + 1.8, 0.7, mat.crema, 0.3));   // camillas
  }
  oficinas(fase1, D.modulos[0][1], D.modulos[0][2], D.modulos[0][3], D.modulos[0][4]);
  vestuarios(fase1, D.modulos[1][1], D.modulos[1][2], D.modulos[1][3], D.modulos[1][4]);
  gimnasio(fase1, D.modulos[2][1], D.modulos[2][2], D.modulos[2][3], D.modulos[2][4]);
  recuperacion(gCompleta, D.modulos[3][1], D.modulos[3][2], D.modulos[3][3], D.modulos[3][4]);
  plano(gViable, D.modulos[3][1], D.modulos[3][2], D.modulos[3][3], D.modulos[3][4], mat.tarima, 0.12);
  D.modulos2.forEach((m, i) => (i ? modulo : vestuarios)(fase2, m[1], m[2], m[3], m[4]));
  salud(fase1, D.modulos[5][1], D.modulos[5][2], D.modulos[5][3], D.modulos[5][4]);
  // zona nórdica exterior: saunas de madera, baños fríos y tina caliente sobre tarima, entre pinos
  (function (g, u0, u1, v0, v1) {
    plano(g, u0, u1, v0, v1, mat.tarima, 0.24);
    function sauna(a, b) {
      caja(g, a, a + 3.4, b, b + 2.6, 2.3, mat.maderaOscura, 0.25); cubierta(g, a, a + 3.4, b, b + 2.6, 2.55, 0.9, mat.teja);
      const w = new T.Mesh(new T.PlaneGeometry(1.8, 1.5), mat.vidrio); w.rotation.y = Math.PI / 2; w.position.set(a + 3.43, 1.35, -(b + 1.3)); g.add(w);
      caja(g, a + 2.9, a + 3.1, b + 0.3, b + 0.5, 1.2, mat.negro, 2.9);
    }
    sauna(u0 + 0.6, v1 - 3.4); sauna(u0 + 0.6, v0 + 0.8);
    const tina = sombra(new T.Mesh(new T.CylinderGeometry(1.1, 1.0, 1.0, 20), mat.maderaOscura)); tina.position.set(u1 - 2.4, 0.75, -(v1 - 2.6)); g.add(tina);
    const agua = new T.Mesh(new T.CircleGeometry(0.98, 20), new T.MeshBasicMaterial({ color: 0x6fc3d3 })); agua.rotation.x = -Math.PI / 2; agua.position.set(u1 - 2.4, 1.27, -(v1 - 2.6)); g.add(agua);
    [0, 1].forEach(i => { const a = u1 - 3.4, b = v0 + 1.2 + i * 2.2;
      caja(g, a, a + 2, b, b + 1.1, 0.8, mat.maderaOscura, 0.25); const w = new T.Mesh(new T.PlaneGeometry(1.8, 0.9), new T.MeshBasicMaterial({ color: 0x9fe0ee })); w.rotation.x = -Math.PI / 2; w.position.set(a + 1, 1.07, -(b + 0.55)); g.add(w); });
    for (let i = 0; i < 3; i++) { const a = u0 + 4.6 + i * 1.1; caja(g, a, a + 0.7, v1 - 6.4, v1 - 4.5, 0.3, mat.maderaClara, 0.3); caja(g, a, a + 0.7, v1 - 4.9, v1 - 4.5, 0.35, mat.maderaClara, 0.55); }
    const fuego = sombra(new T.Mesh(new T.CylinderGeometry(0.55, 0.4, 0.5, 14), mat.negro)); fuego.position.set(u0 + 6.2, 0.5, -(v0 + 3.2)); g.add(fuego);
    const llama = new T.Mesh(new T.ConeGeometry(0.3, 0.7, 8), new T.MeshBasicMaterial({ color: 0xffa23a })); llama.position.set(u0 + 6.2, 1.05, -(v0 + 3.2)); g.add(llama);
    persona(g, u1 - 2.4, v1 - 4.4, 0xf1efe6, 0.25);
    [[u0 + 5.2, v0 + 6], [u0 + 5.9, v0 + 6.6], [u0 + 5, v0 + 7.1]].forEach(q => { const r = sombra(new T.Mesh(new T.DodecahedronGeometry(0.45), mat.piedra)); r.position.set(q[0], 0.5, -q[1]); g.add(r); });
    [[u0 - 1.5, v0 + 1], [u0 - 1.8, v0 + 6], [u0 - 1.4, v1 - 1], [u0 + 3, v1 + 1.6], [u1 - 1, v1 + 1.8], [u0 + 4.6, v0 - 1.6], [u1 - 0.5, v0 - 1.8], [u0 + 5.5, v0 + 4]].forEach((q, i) => {
      const h = 5 + (i % 3); const t = sombra(new T.Mesh(new T.CylinderGeometry(0.14, 0.2, h * 0.4, 6), mat.maderaOscura)); t.position.set(q[0], h * 0.2, -q[1]); g.add(t);
      const c = sombra(new T.Mesh(new T.ConeGeometry(1.3, h * 0.8, 8), mat.pino)); c.position.set(q[0], h * 0.4 + h * 0.4, -q[1]); g.add(c); });
  })(fase1, D.modulos[4][1], D.modulos[4][2], D.modulos[4][3], D.modulos[4][4]);
  // rótulo dorado de marca y pérgola de entrada en las oficinas
  (function () {
    const o = D.modulos[0];
    caja(fase1, o[1] + 1, o[2] - 1, o[4] + 0.02, o[4] + 0.1, 0.8, mat.oro, 2.0);
    caja(fase1, o[1] + 2, o[2] - 2, o[4], o[4] + 4, 0.14, mat.tejado, 3.0);
    [[o[1] + 2.2, o[4] + 3.8], [o[2] - 2.2, o[4] + 3.8]].forEach(p => caja(fase1, p[0] - 0.08, p[0] + 0.08, p[1] - 0.08, p[1] + 0.08, 3, mat.negro, 0));
  })();

  // ---- grada móvil ----
  function grada(grupo, g, haciaNorte, cruzada) {
    const [u0, u1, v0, v1] = g, filas = 5;
    for (let i = 0; i < filas; i++) {
      const f = i / filas, f2 = (i + 1) / filas;
      if (cruzada) caja(grupo, u1 - (u1 - u0) * f2, u1 - (u1 - u0) * f, v0, v1, 0.45 + i * 0.42, i % 2 ? mat.oro : mat.negro, 0.15);
      else {
        const a = haciaNorte ? v1 - (v1 - v0) * f2 : v0 + (v1 - v0) * f, b = haciaNorte ? v1 - (v1 - v0) * f : v0 + (v1 - v0) * f2;
        caja(grupo, u0, u1, a, b, 0.45 + i * 0.42, i % 2 ? mat.oro : mat.negro, 0.15);
      }
    }
  }
  grada(fase1, D.grada1, true, false);
  // la segunda grada no cabe junto al fútbol 7: la grada móvil del campo 1 se traslada cuando hace falta

  // ---- torres de luz móviles ----
  function torre(grupo, u, v) {
    caja(grupo, u - 1.3, u + 1.3, v - 0.8, v + 0.8, 1, mat.negro, 0.15);
    const p = sombra(new T.Mesh(new T.CylinderGeometry(0.14, 0.2, 15, 8), mat.acero)); p.position.set(u, 8.4, -v); grupo.add(p);
    const c = new T.Mesh(new T.BoxGeometry(3, 0.9, 0.5), mat.negro); c.position.set(u, 16, -v); grupo.add(c);
    const f = new T.Mesh(new T.BoxGeometry(2.7, 0.7, 0.1), mat.foco); f.position.set(u, 16, -v); f.scale.z = 6; grupo.add(f);
  }
  D.torres1.forEach(t => torre(fase1, t[0], t[1]));
  D.torres2.forEach(t => torre(fase2, t[0], t[1]));

  function arbol(grupo, u, v, tam, material) {
    const t = new T.Mesh(new T.CylinderGeometry(0.18, 0.25, tam * 0.9, 6), mat.tronco); t.position.set(u, tam * 0.45, -v); grupo.add(t);
    const c = sombra(new T.Mesh(new T.SphereGeometry(tam * 0.62, 8, 6), material)); c.position.set(u, tam * 1.05, -v); c.scale.y = 0.8; grupo.add(c);
  }
  // ---- aparcamiento con la flota ----
  function vehiculo(grupo, u, v, giro, color, furgo) {
    const g = new T.Group(), largo = furgo ? 5.4 : 4.4, alto = furgo ? 2 : 1.05;
    const cuerpo = sombra(new T.Mesh(new T.BoxGeometry(1.9, alto, largo), M(color))); cuerpo.position.y = 0.35 + alto / 2; g.add(cuerpo);
    if (!furgo) { const cab = new T.Mesh(new T.BoxGeometry(1.7, 0.6, 2.2), mat.vidrio); cab.position.set(0, 1.7, -0.2); g.add(cab); }
    else { const b = new T.Mesh(new T.BoxGeometry(1.93, 0.22, largo + 0.02), mat.oro); b.position.y = 1.25; g.add(b);
           const l = new T.Mesh(new T.BoxGeometry(1.7, 0.7, 0.05), mat.vidrio); l.position.set(0, 1.85, largo / 2 + 0.01); g.add(l); }
    g.position.set(u, 0.12, -v); g.rotation.y = giro; grupo.add(g);
  }
  (function () {
    const [u0, u1, v0, v1] = D.aparcamiento, w = u1 - u0, h = v1 - v0;
    const tex = lienzoTex(640, 600, (x, W, H) => { x.fillStyle = '#b9b19b'; x.fillRect(0, 0, W, H); ruido(x, W, H, 9000, 0.09);
      x.fillStyle = '#8f8a7c'; x.fillRect(0, H * 0.22, W, H * 0.56); ruido(x, W, H, 5000, 0.06);
      x.strokeStyle = 'rgba(255,255,255,.85)'; x.lineWidth = 2.5;
      for (let i = 0; i <= 10; i++) { const px = (1.45 + i * 3.1) / w * W; x.beginPath(); x.moveTo(px, 4); x.lineTo(px, H * 0.2); x.moveTo(px, H * 0.8); x.lineTo(px, H - 4); x.stroke(); } });
    tex.repeat.set(1, 1); plano(fase1, u0, u1, v0, v1, MT(tex), 0.1);
    caja(fase1, u0 - 0.15, u1 + 0.15, v0 - 0.15, v0, 0.18, mat.maderaOscura, 0.1); caja(fase1, u0 - 0.15, u0, v0, v1, 0.18, mat.maderaOscura, 0.1);
    const colores = [0xe8e8e4, 0x1c1c1c, 0x7c8388, 0xf5f5f2, 0x2c3b4a, 0x9a2f25, 0xd9d9d4];
    for (let i = 0; i < 9; i++) vehiculo(fase1, u0 + 3 + i * 3.1, v1 - 3.2, 0, colores[i % 7], false);
    for (let i = 0; i < 4; i++) vehiculo(fase1, u0 + 3 + i * 3.1, v0 + 3.4, Math.PI, 0x161614, true);
    for (let i = 5; i < 10; i++) vehiculo(fase1, u0 + 3 + i * 3.1, v0 + 3.2, Math.PI, colores[(i + 3) % 7], false);
    for (let i = 0; i < 5; i++) { arbol(fase1, u0 + 2 + i * 7, v1 + 1.6, 3.4, mat.arbol); const b = u0 + 4 + i * 6;                       // sombra y balizas
      caja(fase1, b - 0.06, b + 0.06, v0 + 13.94, v0 + 14.06, 0.9, mat.negro, 0.1); caja(fase1, b - 0.09, b + 0.09, v0 + 13.91, v0 + 14.09, 0.12, mat.foco, 1.0); }
    poligono(fase1, [[76, 62], [82, 62], [82, 88], [88, 98.4], [79, 97.6], [76, 88]], MT(texGrano('#b9b19b', 3000, 0.09)), 0.09);          // vial de acceso
  })();

  // ---- agua: depósito, bombeo y punto de entrega ----
  (function () {
    const [u, v, r] = D.deposito;
    const d = sombra(new T.Mesh(new T.CylinderGeometry(r, r, 3, 40), mat.acero)); d.position.set(u, 1.6, -v); fase1.add(d);
    const a = new T.Mesh(new T.CircleGeometry(r - 0.25, 40), mat.agua); a.rotation.x = -Math.PI / 2; a.position.set(u, 3.02, -v); fase1.add(a);
    caja(fase1, u + r + 1, u + r + 4, v - 1.5, v + 1.5, 2.4, mat.crema, 0.1);
    caja(fase1, D.pear[0] - 1.6, D.pear[0] + 1.6, D.pear[1] - 1.2, D.pear[1] + 1.2, 2.5, M(0xd87b3a), 0.1);
    const tubo = new T.BufferGeometry().setFromPoints([[D.pear[0], D.pear[1]], [40, 32], [u, v]].map(p => new T.Vector3(p[0], 0.3, -p[1])));
    const linea = new T.Line(tubo, new T.LineDashedMaterial({ color: 0x3aa7c9, dashSize: 3, gapSize: 2 })); linea.computeLineDistances(); fase1.add(linea);
  })();

  // ---- línea de alta tensión y franja libre ----
  (function () {
    poligono(escena, D.franja, mat.franja, 0.22);
    contorno(escena, D.franja, 0xff6b5e);
    const alto = 26, puntas = [];
    D.linea.forEach(p => {
      const g = new T.Group(), m = new T.LineBasicMaterial({ color: 0x4d4d4d });
      const pts = [];
      [[-3, -3], [3, -3], [3, 3], [-3, 3]].forEach(b => { pts.push(new T.Vector3(b[0], 0, b[1]), new T.Vector3(b[0] * 0.2, alto, b[1] * 0.2)); });
      for (let h = 4; h < alto; h += 4.5) { const k = 1 - 0.8 * h / alto, s = 3 * k;
        [[-s, -s, s, -s], [s, -s, s, s], [s, s, -s, s], [-s, s, -s, -s], [-s, -s, s, s]].forEach(e => pts.push(new T.Vector3(e[0], h, e[1]), new T.Vector3(e[2], h + (e === 4 ? 4 : 0), e[3]))); }
      [alto - 2, alto - 6].forEach(h => pts.push(new T.Vector3(-7, h, 0), new T.Vector3(7, h, 0)));
      g.add(new T.LineSegments(new T.BufferGeometry().setFromPoints(pts), m));
      const d = new T.Vector3(D.linea[2][0] - D.linea[0][0], 0, -(D.linea[2][1] - D.linea[0][1]));
      g.rotation.y = Math.atan2(d.x, d.z); g.position.set(p[0], 0, -p[1]); escena.add(g);
      puntas.push(g);
    });
    [-7, 7, -5.5, 5.5].forEach((lado, i) => {
      for (let k = 0; k < D.linea.length - 1; k++) {
        const h = alto - (i < 2 ? 2 : 6), a = D.linea[k], b = D.linea[k + 1], n = new T.Vector3(-(b[1] - a[1]), 0, -(b[0] - a[0])).normalize().multiplyScalar(lado);
        const A = new T.Vector3(a[0], h, -a[1]).add(n), B = new T.Vector3(b[0], h, -b[1]).add(n), Mi = A.clone().add(B).multiplyScalar(0.5); Mi.y -= 5;
        const curva = new T.QuadraticBezierCurve3(A, Mi, B);
        escena.add(new T.Line(new T.BufferGeometry().setFromPoints(curva.getPoints(24)), new T.LineBasicMaterial({ color: 0x3a3a3a })));
      }
    });
  })();

  // ---- vallado, arbolado y olivar ----
  // muro perimetral completo, con entrada en el camino norte
  const ANILLO = [D.norte[0], D.norte[1]].concat(D.sur.slice(1, 5), D.norte.slice(2));
  mat.seto = MT(texGrano('#3d6a38', 6000, 0.12)); mat.cipres = M(0x2f5a34);
  mat.mallaFina = new T.MeshBasicMaterial({ color: 0x1a1a18, transparent: true, opacity: 0.22, side: T.DoubleSide, depthWrite: false });
  function muro(grupo, pts, iPuerta, verde) {
    const tramo = (p, q) => { const dx = q[0] - p[0], dz = -(q[1] - p[1]), l = Math.hypot(dx, dz); if (l < 0.4) return null;
      const m = sombra(new T.Mesh(new T.BoxGeometry(l, verde ? 1.1 : 2.2, verde ? 0.9 : 0.28), verde ? mat.seto : mat.estuco)); m.position.set((p[0] + q[0]) / 2, verde ? 0.55 : 1.1, -(p[1] + q[1]) / 2); m.rotation.y = -Math.atan2(dz, dx); grupo.add(m);
      const c = new T.Mesh(new T.BoxGeometry(l + 0.1, 0.1, 0.44), mat.piedra); c.position.set(m.position.x, 2.25, m.position.z); c.rotation.y = m.rotation.y; if (!verde) grupo.add(c);
      else {                                                                        // valla transparente, postes y cipreses columnares espaciados
        const v = new T.Mesh(new T.PlaneGeometry(l, 2.5), mat.mallaFina); v.position.set(m.position.x, 1.25, m.position.z); v.rotation.y = m.rotation.y; grupo.add(v);
        const r = new T.Mesh(new T.BoxGeometry(l, 0.05, 0.05), mat.negro); r.position.set(m.position.x, 2.5, m.position.z); r.rotation.y = m.rotation.y; grupo.add(r);
        const np = Math.max(1, Math.round(l / 3)), ux = (q[0] - p[0]) / l, uv = (q[1] - p[1]) / l;
        for (let k = 0; k < np; k++) { const a = p[0] + ux * k * l / np, b = p[1] + uv * k * l / np; caja(grupo, a - 0.04, a + 0.04, b - 0.04, b + 0.04, 2.5, mat.negro, 0); }
        for (let d = 4; d < l; d += 8) { const a = p[0] + ux * d, b = p[1] + uv * d; const c2 = sombra(new T.Mesh(new T.ConeGeometry(0.55, 4.2, 8), mat.cipres)); c2.position.set(a, 2.5, -b); grupo.add(c2); caja(grupo, a - 0.07, a + 0.07, b - 0.07, b + 0.07, 0.5, mat.maderaOscura, 0); }
        caja(grupo, p[0] - 0.08, p[0] + 0.08, p[1] - 0.08, p[1] + 0.08, 4.5, mat.negro, 0); caja(grupo, p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, 0.25, mat.acero, 4.4); }   // cámara perimetral
      return m; };
    for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length];
      if (i !== iPuerta) { tramo(a, b); continue; }
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]), P = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], t0 = 0.5 - 4.5 / l, t1 = 0.5 + 4.5 / l;
      tramo(a, P(t0)); tramo(P(t1), b);
      [P(t0), P(t1)].forEach(q => caja(grupo, q[0] - 0.5, q[0] + 0.5, q[1] - 0.5, q[1] + 0.5, 3.2, mat.piedra, 0));
      const giro = -Math.atan2(-(b[1] - a[1]), b[0] - a[0]), c = P(t0 - 4.2 / l);
      const cartel = new T.Mesh(new T.BoxGeometry(6.4, 1.3, 0.36), MT(lienzoTex(1024, 208, (x, W, H) => { x.fillStyle = '#0d0d0d'; x.fillRect(0, 0, W, H); x.fillStyle = '#c39a52'; x.fillRect(0, H - 14, W, 14);
        x.font = '700 64px Archivo, Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('MAGNO FOOTBALL CENTER', W / 2, H / 2 - 6); })));
      cartel.material.map.repeat.set(1, 1); cartel.position.set(c[0], 1.35, -c[1]); cartel.rotation.y = giro; grupo.add(cartel);
      const hoja = P(t1 + 2.3 / l), reja = new T.Mesh(new T.BoxGeometry(4.4, 1.9, 0.08), M(0x1a1a18)); reja.position.set(hoja[0], 1.05, -hoja[1] + 0.3); reja.rotation.y = giro; grupo.add(reja);
    }
  }
  // caseta de control del vigilante nocturno, junto a la entrada
  modulo(fase1, 90, 95, 88.5, 93.5); mesa(fase1, 93.6, 91, 0.8, 2.4); pantalla(fase1, 93.9, 91, 1.6, 0.5, 1.5, -Math.PI / 2); silla(fase1, 92.8, 91, 1); persona(fase1, 92.2, 92.4, 0x141412);
  muro(gCompleta, ANILLO, 12); muro(gViable1, D.norte, 8, true); muro(gViable2, ANILLO, 12, true);
  poligono(escena, [[40, 93.5], [150, 98.6], [150, 108], [40, 106]], mat.asfalto, 0.06);                                          // camino de acceso norte
  (function () {
    const libre = (u, v) => { const f = D.franja; return !(u > 100 && u < 138 && v > -58 && v < 0) && !dentro([u, v], f); };
    for (let u = 100; u < 205; u += 8.5) for (let v = -94; v < -6; v += 8.5)            // olivar de la parcela sur (solo fase 1)
      if (dentro([u, v], D.sur) && libre(u, v)) arbol(soloFase1, u + (v % 3), v, 2.6, mat.olivo);
    for (let u = 8; u < 96; u += 9) for (let v = -92; v < 16; v += 9)                   // arbolado de la zona oeste
      if ((dentro([u, v], D.sur) || dentro([u, v], D.norte)) && libre(u, v) && !(u > 40 && v > 4)) arbol(escena, u, v, 2.8, mat.olivo);
    for (let u = 100; u < 204; u += 7) arbol(fase1, u, 90.6, 4.2, mat.arbol);            // pantalla verde al norte del campo 1
  })();

  // ---- rótulos ----
  const rotulos = [];
  function rotulo(grupo, texto, u, v, y, ancho) {
    const c = document.createElement('canvas'); c.width = 512; c.height = 112; const x = c.getContext('2d');
    x.fillStyle = 'rgba(13,13,13,.86)'; x.fillRect(0, 0, 512, 112); x.fillStyle = '#c39a52'; x.fillRect(0, 104, 512, 8);
    x.fillStyle = '#edeee6'; x.font = '600 44px Archivo, Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(texto, 256, 52);
    const s = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(c), depthTest: false, transparent: true, sizeAttenuation: false }));
    const k = (ancho || 26) / 26 * 0.13; s.scale.set(k, k * 112 / 512, 1); s.position.set(u, y, -v); s.renderOrder = 5; grupo.add(s); rotulos.push(s); return s;
  }
  rotulo(fase1, 'Campo 1', 150, 54, 9); rotulo(fase1, 'Oficinas Magno', 88, 78, 10, 30); rotulo(fase1, 'Flota y aparcamiento', 60, 73, 8, 34);
  rotulo(fase1, 'Depósito de riego', 57, 25, 9, 30); rotulo(fase1, 'Salud y rendimiento', 74, 26, 8, 30);
  // dron sobre el campo
  (function () { const g = new T.Group(); g.add(new T.Mesh(new T.BoxGeometry(1.2, 0.3, 1.2), mat.negro)); [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(q => { const h = new T.Mesh(new T.CylinderGeometry(0.7, 0.7, 0.05, 12), mat.acero); h.position.set(q[0], 0.25, q[1]); g.add(h); }); g.position.set(150, 22, -54); fase1.add(g); rotulo(fase1, 'Dron y cámaras', 150, 54, 26, 30); })(); rotulo(fase1, 'Gimnasio', 88, 38, 9); rotulo(fase1, 'Control y seguridad', 92.5, 91, 6.5, 30); rotulo(gF7, 'Fútbol 7', 119, -29, 8); rotulo(gViable, 'Zona de calentamiento · opción', 130, 7.5, 6, 40); rotulo(gCompleta, 'Recuperación', 74, 44, 8); rotulo(gViable, 'Etapa posterior · piscina', 74, 44, 6, 34); rotulo(fase1, 'Sauna y baños', 61, 44, 7); rotulo(fase1, 'Grada móvil', 151, 16, 7); rotulo(escena, 'Línea de alta tensión', 55, -20, 32, 34);
  rotulo(fase2, 'Campo 2', 172, -45, 9); rotulo(soloFase1, 'Fase 2 · parcela sur', 165, -50, 12, 34); rotulo(escena, 'Marbella Football Center', 262, 20, 16, 42);

  // ---- cámara: órbita con el dedo o el ratón, y recorrido guiado ----
  const PARADAS = [
    { n: 'Vista general', p: [-30, 120, 215], t: [112, 0, -6], d: 'Dos parcelas, 39.571 m², cerradas por un muro perimetral. La franja roja es la línea de alta tensión: queda libre.' },
    { n: 'Entrada', p: [93, 3.4, -113], t: [80, 2, -93], d: 'Acceso por el camino norte, con muro perimetral, puerta corredera y rótulo de Magno Football Center.' },
    { n: 'Seguridad', p: [106, 7.5, -110], t: [90, 1.5, -93], d: 'Valla transparente de 2,5 m, seto bajo espinoso y cipreses espaciados: el centro se ve desde fuera y nadie se cuela. Cámaras perimetrales y vigilante todas las noches.', version: 'viable' },
    { n: 'Aparcamiento', p: [38, 13, -104], t: [62, 1, -72], d: 'Aparcamiento de grava estabilizada con plazas marcadas, arbolado y balizas. Furgonetas de Magno y coches de alquiler.' },
    { n: 'Sede Magno', p: [58, 9, -112], t: [86, 2, -66], d: 'Oficinas de Magno y vestuarios en módulos de madera desmontables, junto al campo.' },
    { n: 'Oficinas por dentro', p: [93, 1.75, -71], t: [85, 1.2, -80.5], d: 'Recepción, seis puestos de trabajo, sala de reuniones y zona de espera: concierge, villas, coches y marketing.' },
    { n: 'Gimnasio por dentro', p: [88.5, 2.1, -27.2], t: [87.6, 1.5, -47], d: 'Gimnasio de madera y cristal con pista de sprint, jaulas, bicicletas, cintas y máquinas, con vistas al campo.' },
    { n: 'Fisioterapia', p: [79.2, 1.75, -26.2], t: [71, 1, -30.5], d: 'Cuatro camillas a la vez, crioterapia de cuerpo entero y readaptación con cinta antigravedad.' },
    { n: 'Sala de análisis', p: [78.6, 1.75, -20.4], t: [73, 1.5, -15], d: 'Diez plazas ante la pantalla grande para revisar partidos y entrenamientos grabados con cámaras y dron.' },
    { n: 'Recuperación', p: [69.2, 2.2, -39.2], t: [76.5, 0.4, -46.5], d: 'Piscina y vaso de contraste en un pabellón de madera. En la versión viable pasa a una etapa posterior.', version: 'completa' },
    { n: 'Spa nórdico', p: [51, 7, -33], t: [61.5, 1, -45], d: 'Saunas de madera, baños fríos, tina caliente y fuego al aire libre, entre pinos, como en Suecia y Noruega.' },
    { n: 'Campo 1', p: [103, 6, -4], t: [160, 0, -58], d: 'Césped natural sobre arena, 105 × 68 m, divisible en dos de fútbol 7. Cuatro torres de luz móviles.' },
    { n: 'A pie de campo', p: [96.5, 1.8, -54], t: [150, 1.2, -54], d: 'La vista del jugador al salir del vestuario.' },
    { n: 'Fútbol 7', p: [76, 30, 86], t: [122, 0, 22], d: 'Fútbol 7 de césped natural de 50 × 30 m en la parcela sur: el club calienta aquí y entrena o juega en el fútbol 11. Convive con el segundo campo de la fase 2.', version: 'completa' },
    { n: 'Grada', p: [150, 5, -52], t: [151, 2, -15], d: 'Grada móvil de 250 plazas en la banda sur.' },
    { n: 'Riego', p: [36, 9, -2], t: [57, 2, -25], d: 'Agua regenerada: toma en el camino oeste, depósito desmontable y bombeo.' },
    { n: 'Línea eléctrica', p: [-14, 46, 96], t: [70, 8, 30], d: 'Bajo la línea no hay campos ni módulos. La anchura de la franja la fija la compañía.' },
    { n: 'Fase 2', p: [286, 96, 136], t: [158, 0, 14], d: 'Segundo campo en la parcela sur, con sus vestuarios y una segunda grada, dentro del mismo muro.', fase: 2 },
    { n: 'Campo 2', p: [128, 7, 20], t: [172, 0, 50], d: 'El segundo campo, también de césped natural sobre arena, con vestuarios propios.', fase: 2 },
  ];
  const objetivo = new T.Vector3(), esf = new T.Spherical();
  let animacion = null, auto = true, parada = 0, espera = 0, visible = true;
  function colocar() { camara.position.setFromSpherical(esf).add(objetivo); camara.lookAt(objetivo); }
  function irA(i, inmediato) {
    parada = (i + PARADAS.length) % PARADAS.length;
    const s = PARADAS[parada]; if (s.version) ponerVersion(s.version); ponerFase(s.fase || (parada === 0 ? faseActual : 1));
    const p1 = new T.Vector3(...s.p), t1 = new T.Vector3(...s.t);
    if (inmediato) { objetivo.copy(t1); esf.setFromVector3(p1.sub(t1)); colocar(); animacion = null; }
    else animacion = { p0: camara.position.clone(), t0: objetivo.clone(), p1, t1, k: 0 };
    espera = 0; pintarUI(); pintar();
  }
  let faseActual = 1, viable = false;
  function ponerVersion(v) {
    viable = v === 'viable'; gCompleta.visible = !viable; gViable.visible = viable; ponerFase(faseActual);
    document.querySelectorAll('[data-version]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.version === v)));
  }
  function ponerFase(f) {
    faseActual = f; fase2.visible = f === 2; soloFase1.visible = f === 1; gViable1.visible = viable && f === 1; gViable2.visible = viable && f === 2; gF7.visible = !viable;
    document.querySelectorAll('[data-fase]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.fase === f)));
  }
  const barra = document.getElementById('paradas');
  function pintarUI() {
    document.querySelectorAll('[data-parada]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.parada === parada)));
    const act = barra.children[parada]; if (act) barra.scrollLeft = act.offsetLeft - barra.offsetLeft - (barra.clientWidth - act.offsetWidth) / 2;
    const s = PARADAS[parada]; document.getElementById('pie-parada').textContent = s.n; document.getElementById('pie-texto').textContent = s.d;
    document.getElementById('auto').textContent = auto ? 'Pausar recorrido' : 'Reanudar recorrido';
  }
  PARADAS.forEach((s, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = s.n; b.dataset.parada = i; b.addEventListener('click', () => { auto = false; irA(i); }); barra.appendChild(b); });
  document.querySelectorAll('[data-fase]').forEach(b => b.addEventListener('click', () => { auto = false; ponerFase(+b.dataset.fase); pintarUI(); pintar(); }));
  document.querySelectorAll('[data-version]').forEach(b => b.addEventListener('click', () => { auto = false; ponerVersion(b.dataset.version); pintarUI(); pintar(); }));
  document.getElementById('auto').addEventListener('click', () => { auto = !auto; espera = 0; pintarUI(); bucle(); });

  const dedos = new Map(); let pellizco = 0;
  lienzo.addEventListener('pointerdown', e => { dedos.set(e.pointerId, [e.clientX, e.clientY]); lienzo.setPointerCapture(e.pointerId); auto = false; animacion = null; pintarUI(); });
  lienzo.addEventListener('pointermove', e => {
    if (!dedos.has(e.pointerId)) return;
    const a = dedos.get(e.pointerId), dx = e.clientX - a[0], dy = e.clientY - a[1]; dedos.set(e.pointerId, [e.clientX, e.clientY]);
    if (dedos.size === 1) { esf.theta -= dx * 0.005; esf.phi = Math.min(1.5, Math.max(0.12, esf.phi - dy * 0.005)); }
    else { const p = [...dedos.values()], d = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]); if (pellizco) esf.radius = Math.min(700, Math.max(18, esf.radius * pellizco / d)); pellizco = d; }
    colocar(); pintar();
  });
  const soltar = e => { dedos.delete(e.pointerId); pellizco = 0; };
  lienzo.addEventListener('pointerup', soltar); lienzo.addEventListener('pointercancel', soltar);
  lienzo.addEventListener('wheel', e => { if (!e.ctrlKey && !e.shiftKey) return; e.preventDefault(); esf.radius = Math.min(700, Math.max(18, esf.radius * (1 + e.deltaY * 0.0012))); colocar(); pintar(); }, { passive: false });
  document.getElementById('acercar').addEventListener('click', () => { auto = false; esf.radius = Math.max(18, esf.radius * 0.8); colocar(); pintarUI(); pintar(); });
  document.getElementById('alejar').addEventListener('click', () => { auto = false; esf.radius = Math.min(700, esf.radius * 1.25); colocar(); pintarUI(); pintar(); });

  function medir() {
    const w = lienzo.clientWidth, h = lienzo.clientHeight; if (!w || !h) return;
    renderer.setSize(w, h, false); camara.aspect = w / h; camara.fov = w < h ? 58 : 42; camara.updateProjectionMatrix(); pintar();
  }
  function pintar() { const lejos_ = camara.position.y > 7; rotulos.forEach(r => { r.visible = lejos_; }); renderer.render(escena, camara); }
  let ultimo = 0, corriendo = false;
  const quieto = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function bucle(t) {
    if (!visible || (!auto && !animacion)) { corriendo = false; return; }
    corriendo = true; requestAnimationFrame(bucle);
    const dt = Math.min(0.05, ((t || 0) - ultimo) / 1000 || 0.016); ultimo = t || 0;
    if (animacion) {
      const a = animacion; a.k = Math.min(1, a.k + dt / 3.2); const e = a.k < 0.5 ? 2 * a.k * a.k : 1 - Math.pow(-2 * a.k + 2, 2) / 2;
      objetivo.lerpVectors(a.t0, a.t1, e); const p = new T.Vector3().lerpVectors(a.p0, a.p1, e); p.y += Math.sin(Math.PI * e) * 14;
      esf.setFromVector3(p.sub(objetivo)); colocar(); if (a.k >= 1) animacion = null;
    } else if (auto) { esf.theta += dt * 0.035; colocar(); espera += dt; if (espera > 5.5) irA(parada + 1); }
    pintar();
  }
  const arrancar = () => { if (!corriendo && visible && (auto || animacion)) { ultimo = performance.now(); requestAnimationFrame(bucle); } };
  const ir0 = irA; irA = function (i, inm) { ir0(i, inm); arrancar(); };
  new IntersectionObserver(es => { visible = es[0].isIntersecting; arrancar(); }, { threshold: 0.05 }).observe(lienzo);
  window.addEventListener('resize', medir);
  if (quieto) auto = false;
  ponerVersion('completa'); ponerFase(1); medir(); irA(0, true); pintarUI(); arrancar();
  window.__escena = { irA, ponerFase, ponerVersion, pintar, pausa: () => { auto = false; } };
})();
