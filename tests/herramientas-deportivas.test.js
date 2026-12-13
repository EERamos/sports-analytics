/* Pruebas de la lógica real de docs/herramientas/herramientas.js
   Ejecutar: node --test tests/herramientas-deportivas.test.js */
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const H = require('../docs/herramientas/herramientas.js');

const cerca = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;

/* 1 · Momios */
test('momios: +150 = 2.50 = 3/2 y probabilidad implícita 40%', () => {
  assert.equal(H.americanoADecimal(150), 2.5);
  assert.equal(H.decimalAAmericano(2.5), 150);
  assert.equal(H.fraccionalADecimal(3, 2), 2.5);
  assert.deepEqual(H.decimalAFraccional(2.5), { num: 3, den: 2 });
  assert.ok(cerca(H.probabilidadImplicita(2.5), 0.4));
});
test('momios: favorito -110 y -200 convierten ida y vuelta', () => {
  assert.ok(cerca(H.americanoADecimal(-110), 1 + 100 / 110));
  assert.equal(H.decimalAAmericano(H.americanoADecimal(-110)), -110);
  assert.equal(H.americanoADecimal(-200), 1.5);
  assert.deepEqual(H.decimalAFraccional(1.91), { num: 10, den: 11 });
  assert.equal(H.americanoADecimal(-50), null); // fuera de rango americano
  assert.equal(H.probabilidadImplicita(1), null);
});
test('momios: overround 1X2 del ejemplo 2.10/3.30/3.40 y probabilidades justas', () => {
  const ds = [2.10, 3.30, 3.40];
  const esperado = 1 / 2.10 + 1 / 3.30 + 1 / 3.40 - 1;
  assert.ok(cerca(H.overround(ds), esperado));
  assert.ok(H.overround(ds) > 0.07 && H.overround(ds) < 0.08); // ≈ +7,3%
  const justas = H.probabilidadesJustas(ds);
  assert.ok(cerca(justas.reduce((s, p) => s + p, 0), 1));
  assert.ok(justas[0] > justas[1] && justas[1] > justas[2]);
  assert.ok(cerca(H.overround([2, 4, 4]), 0)); // precios justos, sin margen
});
test('momios: pago con apuesta de ejemplo', () => {
  assert.deepEqual(H.pago(2.5, 100), { total: 250, ganancia: 150 });
  assert.equal(H.pago(1, 100), null);
});

/* 2 · Escenarios de clasificación */
test('clasificación: ejemplo 38 pts, quedan 6, metas 52/42', () => {
  assert.equal(H.puntosMaximos(38, 6), 56);
  assert.equal(H.puntosNecesarios(38, 52), 14);
  assert.equal(H.puntosNecesarios(38, 42), 4);
  assert.equal(H.estadoMeta(38, 6, 52), 'vivo');
});
test('clasificación: caminos mínimos para 14 puntos en 6 partidos', () => {
  const caminos = H.combinacionesParaMeta(14, 6);
  assert.ok(caminos.length > 0);
  for (const c of caminos) {
    assert.ok(c.puntos >= 14, JSON.stringify(c));
    assert.ok(c.ganados + c.empatados <= 6, JSON.stringify(c));
  }
  // 4 victorias y 2 empates = 14 exactos, sin perder ninguno.
  assert.ok(caminos.some(c => c.ganados === 4 && c.empatados === 2 && c.puntos === 14));
  // Para salvarse bastan 4 puntos: 1 victoria y 1 empate.
  assert.ok(H.combinacionesParaMeta(4, 6).some(c => c.ganados === 1 && c.empatados === 1));
});
test('clasificación: asegurado, imposible y próximo partido', () => {
  assert.equal(H.estadoMeta(55, 4, 52), 'asegurado');
  assert.equal(H.estadoMeta(40, 3, 52), 'imposible'); // máximo 49
  assert.deepEqual(H.escenarioProximoPartido(38, 6, 52, 'gana'),
    { puntos: 41, restantes: 5, necesarios: 11, estado: 'vivo' });
  assert.equal(H.escenarioProximoPartido(50, 1, 52, 'empata').estado, 'imposible');
  assert.equal(H.escenarioProximoPartido(50, 1, 52, 'gana').estado, 'asegurado');
});

/* 3 · Comparador radar */
test('radar: valores se limitan a 0–100 y promedio', () => {
  assert.equal(H.limitar0100(120), 100);
  assert.equal(H.limitar0100(-5), 0);
  assert.equal(H.promedio([80, 60, 100]), 80);
});
test('radar: geometría — 100 arriba, 0 en el centro, 6 puntos', () => {
  const arriba = H.puntoRadar(280, 250, 165, 100, 0, 6);
  assert.ok(cerca(arriba.x, 280, 1e-9) && cerca(arriba.y, 85, 1e-9));
  const centro = H.puntoRadar(280, 250, 165, 0, 3, 6);
  assert.ok(cerca(centro.x, 280) && cerca(centro.y, 250));
  assert.equal(H.poligonoRadar(280, 250, 165, [88, 82, 64, 79, 32, 71]).split(' ').length, 6);
});
test('radar: ganadores por métrica del ejemplo', () => {
  const g = H.ganadoresPorMetrica([88, 82, 64, 79, 32, 71], [58, 66, 87, 72, 68, 74]);
  assert.deepEqual(g, ['A', 'A', 'B', 'A', 'B', 'B']);
  assert.deepEqual(H.ganadoresPorMetrica([70, 70], [70, 60]), ['empate', 'A']);
});

/* 4 · Ritmo */
test('ritmo: 5:00/km = 12 km/h, ida y vuelta', () => {
  assert.equal(H.ritmoAVelocidad(300), 12);
  assert.equal(H.velocidadARitmo(12), 300);
  assert.equal(H.parsearTiempo('5:00'), 300);
  assert.equal(H.formatearTiempo(300), '5:00');
});
test('ritmo: tiempos 5k/10k/21k/42k a 5:00/km', () => {
  assert.equal(H.formatearTiempo(H.tiempoParaDistancia(300, 5)), '25:00');
  assert.equal(H.formatearTiempo(H.tiempoParaDistancia(300, 10)), '50:00');
  assert.equal(H.formatearTiempo(H.tiempoParaDistancia(300, 21.0975)), '1:45:29');
  assert.equal(H.formatearTiempo(H.tiempoParaDistancia(300, 42.195)), '3:30:59');
});
test('ritmo: meta inversa, parseo y parciales', () => {
  assert.equal(H.ritmoParaTiempo(H.parsearTiempo('50:00'), 10), 300);
  assert.equal(H.parsearTiempo('3:30:59'), 3 * 3600 + 30 * 60 + 59);
  assert.equal(H.parsearTiempo('5:75'), null);
  const splits = H.parciales(300, 10);
  assert.equal(splits.length, 10);
  assert.equal(splits[9].segundos, 3000);
  const medio = H.parciales(300, 21.0975);
  assert.equal(medio.length, 22); // 21 km + meta fraccionaria
  assert.ok(cerca(medio[21].km, 21.0975));
});

/* 5 · Tabla de posiciones */
const ejemplo = () => ([
  { nombre: 'Águilas (ejemplo)', ganados: 8, empatados: 3, perdidos: 2, golesFavor: 24, golesContra: 13 },
  { nombre: 'Tigres (ejemplo)', ganados: 8, empatados: 2, perdidos: 3, golesFavor: 21, golesContra: 14 },
  { nombre: 'Rayados (ejemplo)', ganados: 7, empatados: 4, perdidos: 2, golesFavor: 19, golesContra: 12 }
]);
test('tabla: puntos y orden del ejemplo', () => {
  assert.equal(H.puntosEquipo(ejemplo()[0]), 27);
  const ordenada = H.ordenarTabla(ejemplo());
  assert.deepEqual(ordenada.map(f => f.nombre),
    ['Águilas (ejemplo)', 'Tigres (ejemplo)', 'Rayados (ejemplo)']);
  assert.equal(ordenada[0].jugados, 13);
  assert.equal(ordenada[0].diferencia, 11);
  assert.equal(ordenada[0].posicion, 1);
});
test('tabla: desempate por diferencia de goles y luego goles a favor', () => {
  const equipos = [
    { nombre: 'B', ganados: 5, empatados: 0, perdidos: 0, golesFavor: 10, golesContra: 5 },
    { nombre: 'A', ganados: 5, empatados: 0, perdidos: 0, golesFavor: 12, golesContra: 5 },
    { nombre: 'C', ganados: 5, empatados: 0, perdidos: 0, golesFavor: 12, golesContra: 2 }
  ];
  assert.deepEqual(H.ordenarTabla(equipos).map(f => f.nombre), ['C', 'A', 'B']);
});
test('tabla: aplicar resultado suma puntos sin mutar el original', () => {
  const equipos = ejemplo();
  const despues = H.aplicarResultado(equipos, 2, 0, 3, 0); // Rayados golea a Águilas
  assert.equal(H.puntosEquipo(despues[2]), 28);
  assert.equal(H.ordenarTabla(despues)[0].nombre, 'Rayados (ejemplo)');
  assert.equal(H.puntosEquipo(equipos[2]), 25); // original intacto
  const empate = H.aplicarResultado(equipos, 0, 1, 1, 1);
  assert.equal(H.puntosEquipo(empate[0]), 28);
  assert.equal(H.puntosEquipo(empate[1]), 27);
});
