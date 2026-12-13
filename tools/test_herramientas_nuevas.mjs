// Tests de las herramientas deportivas nuevas (docs/herramientas/).
// Extrae el bloque /*CALC-BEGIN*/.../*CALC-END*/ de cada página: el código
// probado es exactamente el que se publica. Uso: node tools/test_herramientas_nuevas.mjs
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const root = join(dirname(fileURLToPath(import.meta.url)), "..");
function loadCalc(page, names) {
  const html = readFileSync(join(root, "docs/herramientas", page), "utf8");
  const m = html.match(/\/\*CALC-BEGIN\*\/([\s\S]*?)\/\*CALC-END\*\//);
  if (!m) throw new Error(`sin bloque CALC en ${page}`);
  for (const s of ["Copiar enlace", "URLSearchParams"])
    if (!html.includes(s)) throw new Error(`${page}: falta "${s}"`);
  return new Function(`${m[1]}; return { ${names.join(",")} };`)();
}
let ok = 0, fail = 0;
const eq = (n, got, want, tol = 0.5) => {
  const good = Math.abs(got - want) <= tol;
  console.log(`${good ? "ok  " : "FAIL"} ${n}: ${got} (esperado ~${want})`);
  good ? ok++ : fail++;
};

// xG puntos esperados: 1.8 vs 1.1
let r = loadCalc("xg-puntos-esperados.html", ["calcXpts"]).calcXpts(1.8, 1.1, 10, 20);
eq("xPts probabilidades suman 100", r.gana + r.empata + r.pierde, 100, 0.01);
eq("xPts P(ganar) ~55%", r.gana, 55, 2); eq("xPts por partido ~1.9", r.xpts, 1.9, 0.1);
eq("xPts proyección", r.proyeccion, 20 + r.xpts * 10, 0.01);
r = loadCalc("xg-puntos-esperados.html", ["calcXpts"]).calcXpts(1.3, 1.3, 10, 0);
eq("xPts simétrico gana=pierde", r.gana - r.pierde, 0, 0.01);

// Elo selecciones: 1850 vs 1700, neutral, K=40, empate base 25%
r = loadCalc("elo-selecciones.html", ["calcEloSel"]).calcEloSel(1850, 1700, 0, 40, 25);
eq("Elo esperado ~70.3%", r.esperado, 70.3, 0.2);
eq("Elo probabilidades suman 100", r.pA + r.pEmpate + r.pB, 100, 0.01);
eq("Elo si gana A suma ~12", r.escenarios[0][1][2], 11.9, 0.3);
eq("Elo si pierde A cede ~28", r.escenarios[2][1][2], -28.1, 0.3);
eq("Elo suma cero", r.escenarios[0][1][0] + r.escenarios[0][1][1], 3550, 0.01);

// Natación/ciclismo: 2:00/100m, 1500m; 30 km/h, 40 km
r = loadCalc("conversor-natacion-ciclismo.html", ["calcTri"]).calcTri(120, 1500, 30, 40);
eq("nado 1500m = 1800s", r.tNat, 1800, 0); eq("velocidad nado 3 km/h", r.velNat, 3, 0.001);
eq("bici 40km = 4800s", r.tBici, 4800, 0); eq("total nado+bici", r.total, 6600, 0);

// IMC atleta: 75 kg, 175 cm, 31 años, hombre, moderado
r = loadCalc("imc-atleta.html", ["calcImc"]).calcImc(75, 175, 31, "h", 1.55);
eq("IMC 24.5", r.imc, 24.49, 0.01); eq("rango saludable máx ~76", r.max, 76.3, 0.2);
eq("TMB Mifflin", r.tmb, 10 * 75 + 6.25 * 175 - 5 * 31 + 5, 0.01);
console.log(`ok   categoría: ${r.categoria}`); if (r.categoria !== "Saludable") fail++; else ok++;

// Bracket: 55/50/45
r = loadCalc("bracket-simulador.html", ["calcBracket"]).calcBracket(55, 50, 45);
eq("bracket campeón 12.375%", r.campeon, 12.375, 0.001);
eq("bracket final 27.5%", r.fin, 27.5, 0.001); eq("bracket 1 de ~8.1", r.unoDe, 8.08, 0.01);

// Parlay: 1.91/1.85/2.10, probs 55/58/50, $100
r = loadCalc("probabilidad-parlay.html", ["calcParlay"]).calcParlay(1.91, 55, 1.85, 58, 2.10, 50, 100);
eq("parlay cuota combinada 7.42", r.combinada, 7.42, 0.01);
eq("parlay implícita 13.5%", r.implicita, 13.5, 0.1);
eq("parlay tu prob 15.95%", r.tuya, 15.95, 0.01);
eq("parlay EV positivo con esas probs", r.ev > 0 ? 1 : 0, 1, 0);
r = loadCalc("probabilidad-parlay.html", ["calcParlay"]).calcParlay(1.91, 50, 1.85, 50, 2.10, 50, 100);
eq("parlay EV negativo con probs bajas", r.ev < 0 ? 1 : 0, 1, 0);

console.log(`\n${ok} ok, ${fail} fallos`);
process.exit(fail ? 1 : 0);
