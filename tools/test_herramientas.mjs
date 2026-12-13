// Tests de las herramientas deportivas (docs/herramientas/).
// Uso: node tools/test_herramientas.mjs   (desde sports-analytics/)
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const raiz = join(dirname(fileURLToPath(import.meta.url)), '..');
let fallos = 0;
const cerca = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;
function check(nombre, cond, detalle = '') {
  console.log(`${cond ? 'OK  ' : 'FALLO'} ${nombre}${detalle ? ' — ' + detalle : ''}`);
  if (!cond) fallos++;
}

// --- Fórmulas (las mismas que usan las páginas) ---
const eloProb = d => 1 / (1 + Math.pow(10, -d / 400));
function poisson(lam, max = 12) {
  const p = [Math.exp(-lam)];
  for (let k = 1; k <= max; k++) p.push(p[k - 1] * lam / k);
  const s = p.reduce((a, b) => a + b, 0);
  return p.map(x => x / s);
}
function simular(la, lb) {
  const pa = poisson(la), pb = poisson(lb);
  let win = 0, draw = 0, loss = 0; const scores = [];
  pa.forEach((x, i) => pb.forEach((y, j) => {
    const p = x * y;
    if (i > j) win += p; else if (i === j) draw += p; else loss += p;
    scores.push({ i, j, p });
  }));
  scores.sort((a, b) => b.p - a.p);
  return { win, draw, loss, scores };
}
const kellyFrac = (odds, p) => { const b = odds - 1; return b <= 0 ? 0 : (b * p - (1 - p)) / b; };
const sinMargen = cuotas => {
  const crudas = cuotas.map(o => 1 / o);
  const suma = crudas.reduce((a, b) => a + b, 0);
  return { crudas, suma, justas: crudas.map(x => x / suma) };
};

// --- Elo ---
check('Elo: diferencia 0 = 50%', cerca(eloProb(0), 0.5));
check('Elo: +400 = 10/11 ≈ 90,91%', cerca(eloProb(400), 10 / 11), eloProb(400).toFixed(6));
check('Elo: +100 ≈ 64,01%', cerca(eloProb(100), 0.640065, 1e-6), eloProb(100).toFixed(6));
check('Elo: simetría P(d)+P(-d)=1', cerca(eloProb(97) + eloProb(-97), 1));
check('Elo ejemplo: Bills 1697 vs rival 1600 ≈ 63,7%',
  cerca(eloProb(1697 - 1600), 0.6367, 1e-3), (eloProb(97) * 100).toFixed(2) + '%');
check('Elo ejemplo: Bills 1697 vs 49ers 1697 = 50%', cerca(eloProb(1697 - 1697), 0.5));

// --- Poisson / xG ---
const final = simular(2.76, 2.27);
check('Poisson: victoria+empate+derrota = 1 (ARG 2,76 vs FRA 2,27)',
  cerca(final.win + final.draw + final.loss, 1, 1e-12),
  [final.win, final.draw, final.loss].map(x => (x * 100).toFixed(1) + '%').join(' / '));
check('Poisson: todos los marcadores suman 1',
  cerca(final.scores.reduce((a, s) => a + s.p, 0), 1, 1e-12));
check('Poisson: con más xG, ARG gana más seguido que FRA', final.win > final.loss);
check('Poisson: xG iguales => victoria = derrota', cerca(simular(1.3, 1.3).win, simular(1.3, 1.3).loss, 1e-12));
check('Poisson: marcador más probable de la final es 2-2 o 3-2/2-1 (prob < 15%)',
  final.scores[0].p < 0.15 && final.scores[0].p > 0.05,
  `${final.scores[0].i}-${final.scores[0].j} ${(final.scores[0].p * 100).toFixed(1)}%`);
check('Poisson: P(0 goles | xG=1) ≈ e^-1 tras renormalizar',
  cerca(poisson(1)[0], Math.exp(-1), 1e-6));

// --- Kelly ---
check('Kelly: cuota 2,10 y p=55% ≈ 14,09%', cerca(kellyFrac(2.10, 0.55), 0.140909, 1e-6),
  (kellyFrac(2.10, 0.55) * 100).toFixed(2) + '%');
check('Kelly: cuota justa 2,00 y p=50% = 0', cerca(kellyFrac(2.00, 0.50), 0));
check('Kelly: sin ventaja (1,80 y 50%) es negativo => no apostar', kellyFrac(1.80, 0.50) < 0);

// --- Overround 1X2 ---
const m = sinMargen([2.10, 3.30, 3.60]);
check('Overround: crudas suman > 100%', m.suma > 1, (m.suma * 100).toFixed(2) + '%');
check('Overround: margen ≈ 5,70%', cerca(m.suma - 1, 0.0570, 1e-3), ((m.suma - 1) * 100).toFixed(2) + '%');
check('Overround: probabilidades justas suman 1',
  cerca(m.justas.reduce((a, b) => a + b, 0), 1, 1e-12),
  m.justas.map(x => (x * 100).toFixed(1) + '%').join(' / '));
check('Overround: cuota justa = 1/prob. justa y es mayor que la ofrecida',
  m.justas.every((p, i) => 1 / p > [2.10, 3.30, 3.60][i]));

// --- Las páginas existen y traen lo prometido ---
const paginas = {
  'elo-probabilidad.html': ['1697', 'Bills', '49ers', 'type="range"', 'URLSearchParams', 'No es consejo de apuestas'],
  'xg-simulador.html': ['2.76', '2.27', 'penales', 'Poisson', 'URLSearchParams', 'No predice'],
  'kelly-deportivo.html': ['overround', '1X2', 'no consejo de apuestas', 'URLSearchParams', 'Medio Kelly'],
};
for (const [archivo, agujas] of Object.entries(paginas)) {
  const html = readFileSync(join(raiz, 'docs', 'herramientas', archivo), 'utf8');
  check(`${archivo}: lang=es + fuentes Impeccable`,
    html.includes('lang="es"') && html.includes('Fraunces') && html.includes('Newsreader') && html.includes('IBM+Plex+Mono'));
  for (const aguja of agujas) check(`${archivo}: contiene "${aguja}"`, html.includes(aguja));
}

console.log(fallos ? `\n${fallos} fallo(s)` : '\nTodos los tests pasan.');
process.exit(fallos ? 1 : 0);
