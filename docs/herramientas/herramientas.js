/* Herramientas deportivas — lógica pura compartida por las 5 calculadoras.
   Sin dependencias. En el navegador expone window.Herramientas;
   en Node se importa con require() para las pruebas (tests/). */
(function (global) {
  'use strict';

  /* ---------- 1 · Momios ---------- */
  // Decimal: cuánto te devuelven en total por cada 1 apostado (incluye tu dinero).
  function americanoADecimal(a) {
    a = Number(a);
    if (!isFinite(a) || Math.abs(a) < 100) return null;
    return a > 0 ? 1 + a / 100 : 1 + 100 / Math.abs(a);
  }
  function decimalAAmericano(d) {
    d = Number(d);
    if (!isFinite(d) || d <= 1) return null;
    return d >= 2 ? Math.round((d - 1) * 100) : -Math.round(100 / (d - 1));
  }
  function fraccionalADecimal(num, den) {
    num = Number(num); den = Number(den);
    if (!isFinite(num) || !isFinite(den) || num <= 0 || den <= 0) return null;
    return 1 + num / den;
  }
  // Aproxima (decimal - 1) como fracción sencilla, p. ej. 2.50 -> 3/2, 1.91 -> 10/11.
  function decimalAFraccional(d, maxDen) {
    d = Number(d); maxDen = maxDen || 100;
    if (!isFinite(d) || d <= 1) return null;
    var x = d - 1, mejor = { num: 1, den: 1 }, mejorError = Infinity;
    for (var den = 1; den <= maxDen; den++) {
      var num = Math.max(1, Math.round(x * den));
      var error = Math.abs(num / den - x);
      // Fracción sencilla primero: 10/11 vale más que el exacto 91/100.
      if (error <= 0.005) { mejor = { num: num, den: den }; break; }
      if (error < mejorError - 1e-12) { mejorError = error; mejor = { num: num, den: den }; }
    }
    var g = mcd(mejor.num, mejor.den);
    return { num: mejor.num / g, den: mejor.den / g };
  }
  function mcd(a, b) { return b === 0 ? a : mcd(b, a % b); }
  function probabilidadImplicita(decimal) {
    decimal = Number(decimal);
    if (!isFinite(decimal) || decimal <= 1) return null;
    return 1 / decimal;
  }
  // Overround: cuánto suman de más las probabilidades implícitas (el margen de la casa).
  function overround(decimales) {
    var suma = 0;
    for (var i = 0; i < decimales.length; i++) {
      var p = probabilidadImplicita(decimales[i]);
      if (p === null) return null;
      suma += p;
    }
    return suma - 1;
  }
  // Probabilidades "justas": las implícitas reescaladas para que sumen 100%.
  function probabilidadesJustas(decimales) {
    var ps = decimales.map(probabilidadImplicita);
    if (ps.indexOf(null) >= 0) return null;
    var suma = ps.reduce(function (s, p) { return s + p; }, 0);
    return ps.map(function (p) { return p / suma; });
  }
  function pago(decimal, apuesta) {
    decimal = Number(decimal); apuesta = Number(apuesta);
    if (!isFinite(decimal) || decimal <= 1 || !isFinite(apuesta) || apuesta < 0) return null;
    return { total: decimal * apuesta, ganancia: (decimal - 1) * apuesta };
  }

  /* ---------- 2 · Escenarios de clasificación ---------- */
  function puntosMaximos(puntos, restantes) {
    return Number(puntos) + 3 * Number(restantes);
  }
  function puntosNecesarios(puntos, meta) {
    return Math.max(0, Number(meta) - Number(puntos));
  }
  function estadoMeta(puntos, restantes, meta) {
    if (Number(puntos) >= Number(meta)) return 'asegurado';
    if (puntosMaximos(puntos, restantes) < Number(meta)) return 'imposible';
    return 'vivo';
  }
  // Caminos cortos para juntar `necesarios` puntos en `restantes` partidos:
  // combinaciones (ganados, empatados) que alcanzan la meta sin partidos de sobra.
  function combinacionesParaMeta(necesarios, restantes) {
    necesarios = Number(necesarios); restantes = Number(restantes);
    if (necesarios <= 0) return [{ ganados: 0, empatados: 0, puntos: 0 }];
    var caminos = [];
    for (var g = 0; g <= restantes; g++) {
      for (var e = 0; e <= restantes - g; e++) {
        var pts = 3 * g + e;
        if (pts < necesarios) continue;
        // Sin sobras: quitando un empate (o una victoria si no hay empates) ya no alcanza.
        var sinSobra = e > 0 ? pts - 1 < necesarios : pts - 3 < necesarios;
        if (sinSobra) caminos.push({ ganados: g, empatados: e, puntos: pts });
      }
    }
    return caminos.sort(function (a, b) {
      return (a.ganados + a.empatados) - (b.ganados + b.empatados) || b.ganados - a.ganados;
    });
  }
  function escenarioProximoPartido(puntos, restantes, meta, resultado) {
    var suma = resultado === 'gana' ? 3 : resultado === 'empata' ? 1 : 0;
    var nuevos = Number(puntos) + suma;
    var quedan = Math.max(0, Number(restantes) - 1);
    return {
      puntos: nuevos,
      restantes: quedan,
      necesarios: puntosNecesarios(nuevos, meta),
      estado: estadoMeta(nuevos, quedan, meta)
    };
  }

  /* ---------- 3 · Comparador radar ---------- */
  function limitar0100(v) {
    v = Number(v);
    if (!isFinite(v)) return 0;
    return Math.max(0, Math.min(100, v));
  }
  function puntoRadar(cx, cy, radio, valor, indice, total) {
    var angulo = -Math.PI / 2 + (2 * Math.PI * indice) / total;
    var r = (radio * limitar0100(valor)) / 100;
    return { x: cx + r * Math.cos(angulo), y: cy + r * Math.sin(angulo) };
  }
  function poligonoRadar(cx, cy, radio, valores) {
    return valores.map(function (v, i) {
      var p = puntoRadar(cx, cy, radio, v, i, valores.length);
      return p.x.toFixed(1) + ',' + p.y.toFixed(1);
    }).join(' ');
  }
  function promedio(valores) {
    if (!valores.length) return 0;
    return valores.reduce(function (s, v) { return s + limitar0100(v); }, 0) / valores.length;
  }
  // 'A', 'B' o 'empate' por métrica.
  function ganadoresPorMetrica(a, b) {
    return a.map(function (v, i) {
      var d = limitar0100(v) - limitar0100(b[i]);
      return d > 0 ? 'A' : d < 0 ? 'B' : 'empate';
    });
  }

  /* ---------- 4 · Ritmo ---------- */
  function ritmoAVelocidad(segPorKm) {
    segPorKm = Number(segPorKm);
    if (!isFinite(segPorKm) || segPorKm <= 0) return null;
    return 3600 / segPorKm; // km/h
  }
  function velocidadARitmo(kmh) {
    kmh = Number(kmh);
    if (!isFinite(kmh) || kmh <= 0) return null;
    return 3600 / kmh; // segundos por km
  }
  function tiempoParaDistancia(segPorKm, km) {
    if (ritmoAVelocidad(segPorKm) === null || !(Number(km) > 0)) return null;
    return Number(segPorKm) * Number(km); // segundos totales
  }
  function ritmoParaTiempo(segundosTotales, km) {
    if (!(Number(segundosTotales) > 0) || !(Number(km) > 0)) return null;
    return Number(segundosTotales) / Number(km);
  }
  // Acepta "5:00", "50:00" y "3:30:59". Devuelve segundos o null.
  function parsearTiempo(texto) {
    if (typeof texto !== 'string') return null;
    var partes = texto.trim().split(':');
    if (partes.length < 2 || partes.length > 3) return null;
    var nums = partes.map(Number);
    if (nums.some(function (n) { return !isFinite(n) || n < 0; })) return null;
    if (nums.slice(1).some(function (n) { return n >= 60; })) return null;
    return nums.reduce(function (s, n) { return s * 60 + n; }, 0);
  }
  function formatearTiempo(segundos) {
    if (!isFinite(segundos) || segundos < 0) return '—';
    var total = Math.round(segundos);
    var h = Math.floor(total / 3600), m = Math.floor((total % 3600) / 60), s = total % 60;
    var mm = h > 0 ? String(m).padStart(2, '0') : String(m);
    return (h > 0 ? h + ':' : '') + mm + ':' + String(s).padStart(2, '0');
  }
  // Parciales acumulados cada km (el último puede ser fracción, p. ej. 21.0975).
  function parciales(segPorKm, km) {
    if (tiempoParaDistancia(segPorKm, km) === null) return null;
    var lista = [];
    for (var k = 1; k < km; k++) lista.push({ km: k, segundos: segPorKm * k });
    lista.push({ km: Number(km), segundos: segPorKm * km });
    return lista;
  }

  /* ---------- 5 · Tabla de posiciones ---------- */
  function puntosEquipo(equipo) {
    return 3 * (Number(equipo.ganados) || 0) + (Number(equipo.empatados) || 0);
  }
  function filaTabla(equipo) {
    var g = Number(equipo.ganados) || 0, e = Number(equipo.empatados) || 0, p = Number(equipo.perdidos) || 0;
    var gf = Number(equipo.golesFavor) || 0, gc = Number(equipo.golesContra) || 0;
    return {
      nombre: String(equipo.nombre || 'Equipo'),
      jugados: g + e + p, ganados: g, empatados: e, perdidos: p,
      golesFavor: gf, golesContra: gc, diferencia: gf - gc,
      puntos: puntosEquipo(equipo)
    };
  }
  // Orden: puntos, diferencia de goles, goles a favor, nombre. No muta la entrada.
  function ordenarTabla(equipos) {
    return equipos.map(filaTabla).sort(function (a, b) {
      return b.puntos - a.puntos || b.diferencia - a.diferencia ||
        b.golesFavor - a.golesFavor || a.nombre.localeCompare(b.nombre, 'es');
    }).map(function (fila, i) { fila.posicion = i + 1; return fila; });
  }
  // Devuelve una copia de los equipos con el resultado ya sumado.
  function aplicarResultado(equipos, indiceLocal, indiceVisitante, golesLocal, golesVisitante) {
    var copia = equipos.map(function (e) { return Object.assign({}, e); });
    var local = copia[indiceLocal], visitante = copia[indiceVisitante];
    if (!local || !visitante || indiceLocal === indiceVisitante) return copia;
    golesLocal = Math.max(0, Math.floor(Number(golesLocal) || 0));
    golesVisitante = Math.max(0, Math.floor(Number(golesVisitante) || 0));
    local.golesFavor = (Number(local.golesFavor) || 0) + golesLocal;
    local.golesContra = (Number(local.golesContra) || 0) + golesVisitante;
    visitante.golesFavor = (Number(visitante.golesFavor) || 0) + golesVisitante;
    visitante.golesContra = (Number(visitante.golesContra) || 0) + golesLocal;
    if (golesLocal > golesVisitante) { local.ganados++; visitante.perdidos++; }
    else if (golesLocal < golesVisitante) { visitante.ganados++; local.perdidos++; }
    else { local.empatados++; visitante.empatados++; }
    return copia;
  }

  var api = {
    americanoADecimal: americanoADecimal, decimalAAmericano: decimalAAmericano,
    fraccionalADecimal: fraccionalADecimal, decimalAFraccional: decimalAFraccional,
    probabilidadImplicita: probabilidadImplicita, overround: overround,
    probabilidadesJustas: probabilidadesJustas, pago: pago,
    puntosMaximos: puntosMaximos, puntosNecesarios: puntosNecesarios,
    estadoMeta: estadoMeta, combinacionesParaMeta: combinacionesParaMeta,
    escenarioProximoPartido: escenarioProximoPartido,
    limitar0100: limitar0100, puntoRadar: puntoRadar, poligonoRadar: poligonoRadar,
    promedio: promedio, ganadoresPorMetrica: ganadoresPorMetrica,
    ritmoAVelocidad: ritmoAVelocidad, velocidadARitmo: velocidadARitmo,
    tiempoParaDistancia: tiempoParaDistancia, ritmoParaTiempo: ritmoParaTiempo,
    parsearTiempo: parsearTiempo, formatearTiempo: formatearTiempo, parciales: parciales,
    puntosEquipo: puntosEquipo, filaTabla: filaTabla, ordenarTabla: ordenarTabla,
    aplicarResultado: aplicarResultado
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  global.Herramientas = api;
})(typeof window !== 'undefined' ? window : globalThis);
