"""Hace las páginas de docs/videos/ con los resultado.json de esta carpeta. Uso: python videos/construir.py"""
import html
import json
from pathlib import Path

from plantilla import bloque, e, kpis, lede, metodo, pagina, tabla

R = Path(__file__).resolve().parent
SAL = R.parent / "docs" / "videos"
REPO = "https://github.com/EERamos/sports-analytics/tree/main/videos/"
lee = lambda c: json.loads((R / c / "resultado.json").read_text(encoding="utf-8"))

# ---------- 1. Final femenil
f = lee("01-final-femenil")
fu = " · ".join(f'<a href="{html.escape(u)}">{e(n)}</a>' for n, u in f["fuentes"].items())
A = f["asistencia"]
pagina("final-femenil.html", "Doce goles y un 5-5", "La final de la Liga MX Femenil del Apertura 2026, gol por gol: América 7-5 Rayadas en el global y récord de asistencia de la liga.",
       "Futbol · Liga MX Femenil · Apertura 2026",
       lede("Doce goles y un 5-5", "La final se juega a dos partidos y se suman los goles. Rayadas empezó ganando dos a cero, el América anotó cinco seguidos y Rayadas volvió a empatar. Se definió en los últimos minutos.",
            "América 7, Rayadas 5. Hubo dos remontadas: la del América en la ida y la de Rayadas en la vuelta, que alcanzó para empatar.")
       + kpis([("Global", "7 a 5", "América campeón"), ("Goles", f["goles"], "en dos partidos"), ("Asistencia de la vuelta", f'{A["vuelta"]:,}', "récord de la Liga MX Femenil"), ("Récord anterior", f'{A["record_anterior"]:,}', A["record_anterior_partido"])])
       + bloque("El global, gol por gol", "Va el orden de los goles y no el minuto: las crónicas difieren hasta en tres minutos.",
                tabla("Marcador global después de cada gol (América-Rayadas)", ["Partido", "Anota", "Equipo", "Global"], [[p["partido"].capitalize(), p["anota"], p["equipo"], f'{p["global_america"]}-{p["global_rayadas"]}'] for p in f["pasos"]], (3,)))
       + metodo([f"<strong>Fuentes:</strong> {fu}. Son hechos de prensa, citados con su medio; Wikipedia, CC BY-SA 4.0. No pudimos abrir el acta oficial de la liga.",
                 "<strong>El récord es de la liga, no del país:</strong> la final del Mundial femenil de 1971, sin aval de la FIFA, juntó a unas 110,000 personas en el mismo estadio.",
                 "<strong>Sin goles esperados:</strong> no hay datos de tiros de esta final con una licencia que permita usarlos.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}01-final-femenil">datos y cálculo</a>.']))

# ---------- 19. La cancha más difícil
c = lee("19-cancha-mas-dificil")
T = {t["torneo"]: t for t in c["torneos"]}
lib, pre = T["Copa Libertadores"], T["Premier League"]
barras = "".join(f'<div class="bar-row"><span class="bar-name">{e(t["torneo"])}</span><span class="bar-track"><span class="bar-fill" style="left:0;width:{t["gana_casa"] / 60 * 100:.1f}%"></span></span><span class="bar-val">{t["gana_casa"]}%</span></div>' for t in c["torneos"])
pagina("cancha-mas-dificil.html", "La cancha más difícil", "Cuánto gana el equipo de casa en once torneos de Europa y Latinoamérica: la Copa Libertadores es la única donde gana más de la mitad.",
       "Futbol · Europa y Latinoamérica · hasta 2026",
       lede("En la Libertadores, la casa pesa más", f'Contamos {c["partidos"]:,} partidos de once torneos para ver cuántas veces gana el equipo de casa. En casi todos anda entre 43 y 48 de cada cien.',
            f'La Copa Libertadores es la única, de los once torneos, donde el de casa gana más de la mitad: {lib["gana_casa"]}%. El visitante gana {lib["gana_visita"]}%; en la Premier, {pre["gana_visita"]}%.')
       + kpis([("Libertadores", f'{lib["gana_casa"]}%', "gana el de casa"), ("Premier League", f'{pre["gana_casa"]}%', "gana el de casa"), ("Liga MX", f'{T["Liga MX"]["gana_casa"]}%', "gana el de casa"), ("Partidos", f'{c["partidos"]:,}', "once torneos")])
       + bloque("Cuánto gana el de casa", "De cada cien partidos, los que gana el equipo local.", f"<div>{barras}</div>")
       + bloque("La tabla completa", "Gana casa, empate y gana visita suman cien, salvo por el redondeo.", tabla("Resultado según quién juega en casa", ["Torneo", "Desde", "Hasta", "Partidos", "Gana casa %", "Empate %", "Gana visita %"],
                [[t["torneo"], t["desde"], t["hasta"], f'{t["partidos"]:,}', t["gana_casa"], t["empate"], t["gana_visita"]] for t in c["torneos"]], (3, 4, 5, 6)))
       + metodo(['<strong>Datos:</strong> <a href="https://github.com/openfootball">openfootball</a>, dominio público (CC0), con la versión fijada. Solo temporadas terminadas, aunque a algunas les faltan partidos.',
                 "<strong>Qué partidos cuentan:</strong> resultado a los 90 minutos. En las copas quedan fuera los que se decidieron en prórroga o penales. Una final en cancha neutral cuenta como del equipo que aparece primero.",
                 "<strong>No dice por qué.</strong> La altura, los viajes y la tribuna pueden pesar, pero aquí no se separan. En una copa, además, hay equipos más disparejos que en una liga.",
                 "<strong>No todos los torneos cubren los mismos años;</strong> Colombia tiene solo tres.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}19-cancha-mas-dificil">calculo.py y resultado.json</a>.']))

# ---------- 21. El líder en Navidad
n = lee("21-lider-navidad")
P, B = n["ligas"]["Premier League"], n["ligas"]["Bundesliga"]
det = lambda L: [[x["temporada"], x["lider"], x["campeon"], "Sí" if x["lider"] == x["campeon"] else "No", x["ultimo"], "Sí" if x["ultimo_descendio"] else "No"] for x in reversed(L["detalle"])]
CAB = ["Temporada", "Líder en Navidad", "Campeón", "¿El mismo?", "Último en Navidad", "¿Descendió?"]
pagina("lider-navidad.html", "El líder en Navidad", f'En {P["temporadas"]} temporadas de la Premier, el líder del 24 de diciembre fue campeón {P["lider_campeon"]} veces; el último descendió {P["ultimo_descendio"]}.',
       "Futbol · Premier League y Bundesliga · hasta 2025-26",
       lede("Ir primero en Navidad no te hace campeón", f'Rehicimos la tabla de la Premier al 24 de diciembre en {P["temporadas"]} temporadas. El líder fue campeón {P["lider_campeon"]} veces, poco más de la mitad.',
            f'El que casi no se salva es el último: {P["ultimo_descendio"]} de {P["temporadas"]} descendieron. En Alemania, el líder fue campeón {B["lider_campeon"]} de {B["temporadas"]} veces.')
       + kpis([("Líder campeón, Premier", f'{P["lider_campeon"]} de {P["temporadas"]}', "1992-93 a 2025-26"), ("Último que descendió", f'{P["ultimo_descendio"]} de {P["temporadas"]}', "Premier"), ("Líder campeón, Bundesliga", f'{B["lider_campeon"]} de {B["temporadas"]}', "2010-11 a 2025-26")])
       + bloque("Premier League, temporada por temporada", "La tabla al 24 de diciembre contra la tabla final.", tabla("Premier League: líder y último en Navidad", CAB, det(P)))
       + bloque("Bundesliga", "El mismo ejercicio, con menos temporadas.", tabla("Bundesliga: líder y último en Navidad", CAB, det(B)))
       + metodo(['<strong>Datos:</strong> <a href="https://github.com/openfootball">openfootball</a>, dominio público (CC0), con la versión fijada.',
                 "<strong>Cómo:</strong> se suman los partidos jugados hasta el 24 de diciembre. Hay equipos con partidos pendientes, así que el líder puede haber jugado más que el segundo.",
                 "<strong>Desempate:</strong> diferencia de goles y luego goles a favor. No se aplican sanciones de puntos.",
                 "<strong>«Descendió»</strong> quiere decir que no jugó en primera la temporada siguiente.",
                 "<strong>Son pocas temporadas:</strong> sirven para describir el pasado, no para decir quién será campeón este año.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}21-lider-navidad">calculo.py y resultado.json</a>.']))

# ---------- 40. El chico contra el grande
g = lee("40-chico-grande")
M = g["modelo"]
fila = lambda n, m: [n, f'{m["goles_fuerte"]:g} a {m["goles_debil"]:g}', m["gana_fuerte"], m["empate"], m["gana_debil"]]
pagina("chico-contra-grande.html", "Por qué el chico le gana al grande", "Un modelo sencillo de por qué hay tantas sorpresas en el futbol: caen pocos goles y uno solo pesa muchísimo.",
       "Futbol · cinco ligas de Europa · modelo propio",
       lede("El chico gana porque hay pocos goles", f'En {g["partidos"]:,} partidos de las cinco grandes ligas de Europa cayeron {g["goles_por_partido"]} goles por partido. El {g["empate_o_por_un_gol_pct"]}% terminó empatado o por un gol.',
            f'En un modelo donde el grande mete el doble, el chico gana {M["normal"]["gana_debil"]} de cada cien. Con diez veces más goles, ganaría solo {M["diez_veces_mas_goles"]["gana_debil"]}.')
       + kpis([("Goles por partido", g["goles_por_partido"], "promedio de cinco ligas"), ("Gana el chico", f'{M["normal"]["gana_debil"]}%', "modelo, 2 goles contra 1"), ("Con diez veces más goles", f'{M["diez_veces_mas_goles"]["gana_debil"]}%', "modelo, 20 contra 10"), ("Con la mitad", f'{M["cerrado"]["debil_gana_o_empata"]}%', "el chico gana o empata")])
       + bloque("Tres partidos imaginarios", "En los tres, el grande mete el doble. Solo cambia cuántos goles caen.",
                tabla("Qué pasa de cada cien partidos, según el modelo", ["Partido", "Goles en promedio", "Gana el grande", "Empate", "Gana el chico"], [fila("Normal", M["normal"]), fila("Con diez veces más goles", M["diez_veces_mas_goles"]), fila("Cerrado, con la mitad", M["cerrado"])], (2, 3, 4)))
       + bloque("Qué cambia para el entrenador", f'Un partido cerrado no le da más triunfos al chico: le da más empates. Gana o empata {M["cerrado"]["debil_gana_o_empata"]} de cada cien, contra {M["normal"]["debil_gana_o_empata"]} en el normal.')
       + bloque("Los goles de verdad", "Promedio por partido en cada liga.", tabla("Goles por partido, temporadas terminadas hasta 2025-26", ["Liga", "Partidos", "Goles por partido"], [[k, f'{v["partidos"]:,}', v["goles_por_partido"]] for k, v in sorted(g["ligas"].items(), key=lambda kv: -kv[1]["goles_por_partido"])], (1, 2)))
       + metodo(['<strong>Datos:</strong> los goles son de <a href="https://github.com/openfootball">openfootball</a>, dominio público (CC0). Los porcentajes de quién gana son de un modelo nuestro, no de partidos reales.',
                 "<strong>El modelo:</strong> supone que los goles caen al azar, con un promedio fijo para cada equipo (distribución de Poisson).",
                 "<strong>Lo que no ve:</strong> en la cancha un gol cambia cómo juegan los dos. El modelo no lo toma en cuenta.",
                 "<strong>El 2 a 1 es un ejemplo.</strong> No describe a ningún equipo.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}40-chico-grande">calculo.py y resultado.json</a>.']))

# ---------- 41. Primera y diez
d = lee("41-primera-y-diez")
K = d["con_intentos"]
pagina("primera-y-diez.html", "¿Qué significa «primera y diez»?", "La regla básica del futbol americano, y qué tan seguido se avanzan diez yardas con tres, cuatro o cinco intentos.",
       "NFL · 2021 a 2025 · modelo propio con jugadas reales",
       lede("Cuatro intentos para diez yardas", "Es la regla que mueve todo el futbol americano: tienes cuatro oportunidades para avanzar diez yardas. Si llegas, vuelves a empezar. Si no, el balón es del rival.",
            f'Armamos series con jugadas reales de la NFL. Con tres intentos se logra {K["3"]} de cada cien veces; con cuatro, {K["4"]}. En la vida real es {d["renuevan_de_verdad"]}, porque en la cuarta muchos patean.')
       + kpis([("Con tres intentos", f'{K["3"]}%', "modelo"), ("Con cuatro", f'{K["4"]}%', "modelo"), ("En la NFL", f'{d["renuevan_de_verdad"]}%', f'{d["series_reales"]:,} series reales'), ("Jugadas usadas", f'{d["jugadas"]:,}', "primera y diez, 2021 a 2025")])
       + bloque("Cuánto vale un intento más", "Probabilidad de avanzar diez yardas o más.", tabla("Modelo con jugadas reales de primera y diez", ["Intentos", "Lo logra %"], [[k, v] for k, v in K.items()], (1,)))
       + bloque("Cuatro series seguidas", f'Para cruzar la cancha hay que lograrlo varias veces. Cuatro seguidas salen {d["cuatro_series_seguidas"]["4"]} de cada cien veces con cuatro intentos, y {d["cuatro_series_seguidas"]["3"]} con tres.')
       + metodo(["<strong>Datos:</strong> nflverse, jugada por jugada, temporadas 2021 a 2025, CC BY 4.0.",
                 "<strong>Cómo:</strong> se combinan jugadas reales de primera y diez y se suman las yardas. Una pérdida de balón termina la serie.",
                 "<strong>Lo que supone:</strong> cada jugada es independiente y siempre se juega como en primera. En la realidad, la defensa sabe cuánto falta y en la cuarta muchas veces se patea.",
                 'Historia: el cambio de tres a cuatro intentos se aprobó en 1912 para el futbol americano universitario, según <a href="https://www.thecrimson.com/article/1912/9/25/principal-changes-in-football-rules-pthe/">The Harvard Crimson</a>. La NFL todavía no existía.',
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}41-primera-y-diez">calculo.py y resultado.json</a>.']))

# ---------- 13. El 2-0 traicionero
z = lee("13-dos-cero")
X = {r["descanso"]: r for r in z["tabla"]}
A2, A1 = X["2-0"], X["1-0"]
EQ = {"Deportivo Guadalajara": "Chivas", "CF Monterrey": "Monterrey", "UANL Tigres": "Tigres", "CF América": "América", "CF Pachuca": "Pachuca", "Club León": "León", "Puebla FC": "Puebla",
      "Chiapas FC": "Chiapas", "Club Tijuana": "Tijuana", "Monarcas Morelia": "Morelia", "Club Necaxa": "Necaxa", "Gallos Blancos": "Querétaro"}
eq = lambda n: EQ.get(n, n)
pagina("dos-cero-traicionero.html", "El 2-0 traicionero", f'En Liga MX, de {A2["partidos"]} equipos que se fueron al descanso ganando 2-0, {A2["pierde"]} perdieron. El 1-0 es mucho más frágil.',
       "Futbol · Liga MX · 2010-11 a 2024-25",
       lede("El 2-0 rara vez se pierde", f'Revisamos {z["partidos"]:,} partidos de quince temporadas de Liga MX. {A2["partidos"]} veces un equipo se fue al descanso ganando dos a cero: ganó {A2["gana"]}, empató {A2["empata"]} y perdió {A2["pierde"]}.',
            f'El que sí engaña es el uno a cero. Con esa ventaja al descanso ganó {A1["gana_pct"]}% de las veces; con dos a cero, {A2["gana_pct"]}%.')
       + kpis([("Ganó tras el 2-0", f'{A2["gana_pct"]}%', f'{A2["gana"]} de {A2["partidos"]}'), ("Perdió tras el 2-0", A2["pierde"], f'de {A2["partidos"]}'), ("Ganó tras el 1-0", f'{A1["gana_pct"]}%', f'{A1["gana"]:,} de {A1["partidos"]:,}'), ("Partidos", f'{z["partidos"]:,}', "quince temporadas")])
       + bloque("Los 12 que lo perdieron", "El marcador va desde el equipo que ganaba 2-0 al descanso.", tabla("Ganaban 2-0 al descanso y perdieron", ["Temporada", "Ganaba", "Contra", "Final"], [[k["temporada"], eq(k["ganaba"]), eq(k["rival"]), k["final"] + (", en prórroga" if k["prorroga"] else "")] for k in reversed(z["derrotas_tras_2_0"])]))
       + bloque("Todas las ventajas al descanso", "Solo los marcadores que se vieron 50 veces o más.", tabla("Qué pasó con el equipo que ganaba al descanso", ["Al descanso", "Partidos", "Ganó", "Empató", "Perdió", "Ganó %"], [[k["descanso"], f'{k["partidos"]:,}', f'{k["gana"]:,}', k["empata"], k["pierde"], k["gana_pct"]] for k in z["tabla"]], (1, 2, 3, 4, 5)))
       + metodo(['<strong>Datos:</strong> <a href="https://github.com/openfootball">openfootball</a>, dominio público (CC0), con la versión fijada. Llegan hasta mayo de 2025.',
                 "<strong>Qué cuenta:</strong> fase regular y liguilla. Incluye la prórroga y no los penales: un partido que se fue a penales cuenta como empate.",
                 "<strong>Es por partido, no por serie:</strong> en la liguilla se mira cada partido, no el global.",
                 "<strong>Lo que no prueba:</strong> quien va ganando por dos muchas veces ya era mejor. La ventaja no lo explica todo.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}13-dos-cero">calculo.py y resultado.json</a>.']))

# ---------- 42. Saques fallados
w = lee("42-saques-fallados")
SU, FU = w["saques"]
pagina("saques-fallados.html", "¿Por qué fallan tantos saques?", "La cuenta detrás del saque fuerte en voleibol: fallar más puede darte más puntos.",
       "Voleibol · modelo propio con números de ejemplo",
       lede("Fallar más puede darte más puntos", "En voleibol cada jugada da un punto: si fallas el saque, es del rival. Aun así, un saque fuerte puede convenir, porque el que entra le complica la recepción al otro.",
            f'En nuestro ejemplo, el saque fuerte falla cuatro veces más que el suave y aun así deja {FU["puntos_por_100"]:g} puntos de cada cien, contra {SU["puntos_por_100"]:g}.')
       + kpis([("Saque suave", f'{SU["puntos_por_100"]:g}', "puntos de cada cien saques"), ("Saque fuerte", f'{FU["puntos_por_100"]:g}', "puntos de cada cien saques"), ("Lo mínimo", f'{w["minimo_para_que_convenga"]}%', "de los que entran, para que convenga")])
       + bloque("La cuenta", "Son números de ejemplo, no promedios de ningún equipo.", tabla("Dos formas de sacar cien veces", ["Saque", "Falla", "Entran", "Gana de los que entran %", "Puntos"], [[s["saque"], s["falla"], s["entran"], s["gana_de_los_que_entran"], f'{s["puntos_por_100"]:g}'] for s in w["saques"]], (1, 2, 3, 4)))
       + bloque("¿Y si tu saque fuerte no incomoda tanto?", "Con veinte fallas, todo depende de cuántos puntos ganes cuando sí entra.", tabla("Saque fuerte con 20 fallas de cada cien", ["Gana de los que entran %", "Puntos", "¿Conviene?"], [[s["gana_de_los_que_entran"], f'{s["puntos_por_100"]:g}', "Sí" if s["conviene"] else "No"] for s in w["sensibilidad"]], (0, 1)))
       + metodo(['<strong>La regla:</strong> cada jugada da un punto a alguien, también un saque fallado. <a href="https://www.fivb.com/wp-content/uploads/2025/01/FIVB-Volleyball_Rules2025_2028-EN-v05.pdf">Reglamento de la FIVB 2025-2028</a>, regla 6.1.',
                 "<strong>Es un modelo nuestro con números de ejemplo.</strong> No encontramos datos abiertos con el resultado de cada tipo de saque.",
                 "<strong>No dice que siempre convenga arriesgar.</strong> Si tu saque fuerte no incomoda, solo regalas puntos.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}42-saques-fallados">calculo.py y resultado.json</a>.']))

# ---------- Cuarto down
q = lee("cuarto-down")
QT = q["total"]
FALTAN = {"1": "1 yarda", "2": "2 yardas", "3": "3 yardas", "4": "4 yardas", "5+": "5 o más"}
pagina("cuarto-down.html", "Cuarto down: ¿jugársela o patear?", f'En la NFL 2026, los equipos se la jugaron en {QT["van"]} cuartas oportunidades y lograron {QT["lo_logran"]}. Con una yarda por avanzar sale dos de cada tres veces.',
       "NFL 2026 · semanas 1 a 14",
       lede("Con una yarda, jugársela sale dos de cada tres veces", f'En la cuarta oportunidad puedes patear o jugártela. De {QT["decisiones"]:,} cuartas, los equipos se la jugaron en {QT["van"]} y lo lograron {QT["lo_logran"]} veces: {QT["lo_logran_pct"]}%.',
            f'Con una yarda por avanzar lo logran {q["filas"][0]["lo_logran_pct"]}% de las veces; con cinco o más, {q["filas"][-1]["lo_logran_pct"]}%.')
       + kpis([("Lo lograron", f'{QT["lo_logran_pct"]}%', f'{QT["lo_logran"]} de {QT["van"]}'), ("Con 1 yarda", f'{q["filas"][0]["lo_logran_pct"]}%', "lo lograron"), ("Se la jugaron", f'{QT["van_pct"]}%', f'de {QT["decisiones"]:,} cuartas'), ("Partidos", q["partidos"], "semanas 1 a 14")])
       + bloque("Según cuánto falta", "Mientras más yardas faltan, menos se la juegan. Con cuatro yardas son solo 30 intentos: ese porcentaje puede ser casualidad.", tabla("Cuarta oportunidad, NFL 2026", ["Faltan", "Cuartas", "Se la jugaron", "Se la jugaron %", "Lo lograron", "Lo lograron %"], [[FALTAN[r["faltan"]], f'{r["decisiones"]:,}', r["van"], r["van_pct"], r["lo_logran"], r["lo_logran_pct"]] for r in q["filas"]], (1, 2, 3, 4, 5)))
       + metodo([f"<strong>Datos:</strong> nflverse, jugada por jugada, CC BY 4.0. Corte: {q['corte']}. Es la misma foto de datos que usó el video; las cifras de hoy pueden cambiar unas décimas.",
                 "<strong>Lo que no prueba:</strong> los equipos escogen cuándo jugársela. No quiere decir que saldría igual si lo hicieran siempre.",
                 'El análisis largo, con un modelo de cuándo conviene y datos desde 2021, está en <a href="../nfl/cuarto-down.html">Cuarto down</a>. Usa otro periodo, por eso sus cifras son distintas.',
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}cuarto-down">calculo.py y resultado.json</a>.']))

# ---------- 22. La revancha
v = lee("22-revancha")
R1, R2, R3, R4 = v["todas"], v["misma_cancha"], v["cambia_cancha"], v["tras_ganar_por_20"]
pagina("revancha.html", "La revancha en cuatro días", f'Cuando dos equipos de la NBA se vuelven a ver en cuatro días o menos, el que ganó la primera repite {R1["pct"]}% de las veces.',
       "NBA · 1993-94 a 2025-26 · temporada regular",
       lede("Ganar por mucho no garantiza la revancha", "En enero de 2025, los Spurs le ganaron por 30 a Indiana en París. Dos días después, contra el mismo rival, perdieron por 38.",
            f'Desde 1994, {R1["de"]:,} veces dos equipos se volvieron a ver en cuatro días o menos. El que ganó la primera repitió en {R1["repite"]}: {R1["pct"]}%, casi un volado.')
       + kpis([("Repite el ganador", f'{R1["pct"]}%', f'{R1["repite"]} de {R1["de"]:,}'), ("En la misma cancha", f'{R2["pct"]}%', f'{R2["repite"]} de {R2["de"]}'), ("Si cambia la cancha", f'{R3["pct"]}%', f'{R3["repite"]} de {R3["de"]:,}'), ("Tras ganar por 20 o más", f'{R4["pct"]}%', f'{R4["repite"]} de {R4["de"]}')])
       + bloque("Qué tanto cambia el marcador", f'El que gana la primera lo hace por {v["margen_promedio"]["primera"]} puntos en promedio. En la revancha, ese mismo equipo gana por {v["margen_promedio"]["segunda"]} en promedio: casi nada.',
                tabla("¿Repite el que ganó la primera?", ["Caso", "Veces", "Repitió", "Repitió %"], [["Todas", f'{R1["de"]:,}', R1["repite"], R1["pct"]], ["Misma cancha", R2["de"], R2["repite"], R2["pct"]], ["Cambió la cancha", f'{R3["de"]:,}', R3["repite"], R3["pct"]], ["Había ganado por 20 o más", R4["de"], R4["repite"], R4["pct"]]], (1, 2, 3)))
       + metodo(["<strong>Datos:</strong> hoopR (SportsDataverse), CC BY 4.0. Temporada regular, de 1993-94 a 2025-26.",
                 "<strong>Qué cuenta:</strong> dos partidos entre los mismos equipos con cuatro días o menos de diferencia. A veces hubo otro partido en medio.",
                 "<strong>Lo que no prueba:</strong> en ocho de cada diez revanchas cambió la cancha, y eso puede explicar una parte.",
                 "<strong>No sirve para saber quién ganará</strong> un partido que no se ha jugado.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}22-revancha">calculo.py y resultado.json</a>.']))

# ---------- 20. Puntos en la Champions
h = lee("20-puntos-champions")
des = lambda n: "Directo a octavos" if n <= 8 else "Repechaje" if n <= 24 else "Fuera"
tab = lambda T: tabla(f"Champions League {T}, fase de liga", ["Lugar", "Equipo", "Puntos", "Diferencia de goles", "Destino"], [[r["lugar"], r["equipo"], r["puntos"], f'{r["diferencia"]:+d}'.replace("-", "−"), des(r["lugar"])] for r in h["temporadas"][T]], (0, 2, 3))
pagina("puntos-champions.html", "¿Con cuántos puntos pasas en la Champions?", "En las dos temporadas del formato nuevo, 16 puntos bastaron para ir directo a octavos y 12 para no quedar fuera.",
       "Futbol · Champions League · 2024-25 y 2025-26",
       lede("Con 16 vas directo; con 12 no te quedas fuera", "Son ocho partidos y una sola tabla de 36 equipos. Los primeros ocho pasan directo a octavos de final. Del nueve al veinticuatro juegan un repechaje. Los demás se van.",
            "Con 16 puntos, todos pasaron directo. Con 15, ninguno. Con 12, nadie quedó fuera. Con 11, uno sí.")
       + kpis([("Directo a octavos", 16, "puntos, en las dos temporadas"), ("Nadie quedó fuera", 12, "puntos o más"), ("El último que entró", 9, "puntos, en 2025-26")])
       + bloque("Qué pasó con cada cantidad de puntos", "Las dos temporadas juntas.", tabla("Destino según los puntos", ["Puntos", "Equipos", "Directo", "Repechaje", "Fuera"], [[r["puntos"], r["equipos"], r["directo"], r["repechaje"], r["fuera"]] for r in h["por_puntos"]], (0, 1, 2, 3, 4)))
       + bloque("Temporada 2025-26", "La tabla completa.", tab("2025-26")) + bloque("Temporada 2024-25", "La tabla completa.", tab("2024-25"))
       + metodo(['<strong>Datos:</strong> <a href="https://github.com/openfootball">openfootball</a>, dominio público (CC0), con la versión fijada. La tabla se rehizo partido por partido.',
                 "<strong>Desempate:</strong> diferencia de goles y luego goles a favor.",
                 "<strong>Son solo dos temporadas.</strong> Sirve de guía, no de garantía, y no dice nada de la tabla de este año.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}20-puntos-champions">calculo.py y resultado.json</a>.']))

# ---------- 43. La escalera del tenis
j = lee("43-escalera-tenis")
J = next(r for r in j["filas"] if r["puntos"] == 53)
pagina("escalera-tenis.html", "La escalera del 15, 30, 40", f'En un modelo sencillo, ganar 53 de cada 100 puntos da {J["a_cinco_sets"]} de cada 100 partidos a cinco sets.',
       "Tenis · modelo propio",
       lede("Ser un poquito mejor alcanza para ganar muchísimo", "Cuatro puntos hacen un juego: 15, 30, 40 y juego. Seis juegos hacen un set. En los torneos más grandes, los hombres ganan con tres sets.",
            f'Si ganas 53 de cada cien puntos, en un modelo sencillo ganas {J["juegos"]} juegos, {J["sets"]} sets y {J["a_cinco_sets"]} partidos de cada cien. Cada escalón agranda la ventaja.')
       + kpis([("Puntos", "53%", "apenas arriba de la mitad"), ("Juegos", f'{J["juegos"]}%', "modelo"), ("Sets", f'{J["sets"]}%', "modelo"), ("Partidos a cinco sets", f'{J["a_cinco_sets"]}%', f'a tres sets, {J["a_tres_sets"]}%')])
       + bloque("La escalera completa", "Busca cuántos puntos ganas y lee hacia la derecha.", tabla("De puntos a partidos, en porcentaje", ["Puntos", "Juegos", "Sets", "Partido a tres sets", "Partido a cinco sets"], [[r["puntos"], r["juegos"], r["sets"], r["a_tres_sets"], r["a_cinco_sets"]] for r in j["filas"] if r["puntos"] < 60], (0, 1, 2, 3, 4)))
       + bloque("Qué cambia por eso", "Al más débil le conviene un partido corto: hay menos escalones para que la ventaja del otro crezca.")
       + metodo(['<strong>Es un modelo nuestro, no datos de partidos.</strong> Las cuentas son exactas, con las reglas 5 y 6 de la ITF, leídas en <a href="https://assets.tenniscanada.com/production/Rules-of-the-Court-2026.pdf">Tennis Canada</a>.',
                 "<strong>Lo que supone:</strong> que todos los puntos son iguales. Con saque, cansancio y nervios, no lo son.",
                 "<strong>El último set</strong> se cuenta como los demás. En los Grand Slam, su desempate es a diez puntos; casi no cambia el resultado.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}43-escalera-tenis">calculo.py y resultado.json</a>.']))

# ---------- 44. La rodilla
a = lee("44-rodilla")
Z = a["segundos_que_se_queman"]
pagina("rodilla.html", "¿Por qué se arrodillan?", f'De 2021 a 2025, el equipo que se arrodilló al final ganó {a["ganados"]} de {a["partidos"]} partidos. La clave es una resta con el reloj.',
       "NFL · 2021 a 2025",
       lede("Se arrodillan cuando la cuenta ya sale", "Al arrodillarte, la jugada termina, pero el reloj sigue. Y tienes 40 segundos para la siguiente. Tres veces así son más de dos minutos.",
            f'Pasó en {a["partidos"]} partidos de cinco temporadas, y el que se arrodilló ganó todos. En {a["con_ventaja_de_8_o_menos"]} de ellos la ventaja era de ocho puntos o menos.')
       + kpis([("Ganados", f'{a["ganados"]} de {a["partidos"]}', "2021 a 2025"), ("Si el tiempo alcanza", f'{a["alcanza"]["pct"]}%', "se arrodilla"), ("Si no alcanza", f'{a["no_alcanza"]["pct"]}%', "se arrodilla")])
       + bloque("La resta", "Cada tiempo fuera que le queda al rival detiene el reloj y te quita 40 segundos. Sin tiempos fuera la cuenta da 128, pero la pausa de los dos minutos también detiene el reloj: por eso el tope es 120.", tabla("Cuántos segundos puedes quemar desde la primera oportunidad", ["Tiempos fuera del rival", "Segundos"], [[k, v] for k, v in Z.items()], (0, 1)))
       + metodo(["<strong>Datos:</strong> nflverse, jugada por jugada, temporadas 2021 a 2025 con playoffs, CC BY 4.0. Cálculo propio.",
                 "<strong>Qué partidos cuentan:</strong> aquellos en que el equipo que iba ganando se arrodilló con 2:30 o menos por jugar.",
                 '<strong>La regla:</strong> 40 segundos entre jugadas y tres tiempos fuera por mitad. <a href="https://static.www.nfl.com/image/upload/fl_attachment/league/tqivdkzt9mu6wdgsh1ku.pdf">Reglamento de la NFL 2026</a>, reglas 4-6-1 y 4-5-1.',
                 "<strong>Si el tiempo alcanza o no:</strong> se mide en primera oportunidad y ganando por ocho puntos o menos.",
                 "<strong>Lo que no prueba:</strong> no ganan por arrodillarse. Lo hacen cuando el partido ya está casi resuelto.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}44-rodilla">calculo.py y resultado.json</a>.']))

# ---------- 45. Golf
b = lee("45-golf-negativos")
BM = lambda n: f"{n}".replace("-", "−")
pagina("golf-negativos.html", "Ganar con números negativos", "Qué quiere decir ir menos catorce en golf, y por qué el mejor de 150 jugadores idénticos termina cerca de ahí.",
       "Golf · modelo propio",
       lede("El mejor de la semana puede no ser el mejor", "Cada hoyo tiene un par: los golpes que haría un jugador muy bueno. Si el par es cuatro y lo haces en tres, llevas menos uno. Gana quien pega menos.",
            f'Imagina 150 golfistas idénticos, todos con promedio de par. Después de {b["hoyos"]} hoyos, el mejor suele terminar en {BM(b["base"]["resultado_mediano"])}, sin ser mejor que nadie.')
       + kpis([("El mejor de 150", BM(b["base"]["resultado_mediano"]), "golpes contra el par"), ("Hoyos", b["hoyos"], "cuatro rondas"), ("Promedio de todos", "0", "exactamente par")])
       + bloque("Mientras más jugadores, más lejos llega el mejor", "Todos juegan igual de bien. Solo cambia cuántos son.", tabla("Resultado típico del ganador", ["Jugadores", "Golpes contra el par"], [[r["jugadores"], BM(r["resultado_mediano"])] for r in b["por_jugadores"]], (0, 1)))
       + bloque("¿Y si los hoyos varían más o menos?", "En el ejemplo, cada hoyo sale con un golpe menos 20 de cada 100 veces y con uno más, otras 20.", tabla("Cambia el supuesto, cambia el ganador", ["Golpe menos y golpe más, de cada 100", "Resultado típico del ganador"], [[round(100 * r["prob_golpe_menos"]), BM(r["resultado_mediano"])] for r in b["sensibilidad"]], (0, 1)))
       + metodo(["<strong>Es un modelo nuestro, no datos de torneos.</strong> No dice que menos catorce sea el promedio real de los ganadores.",
                 "<strong>Lo que supone:</strong> jugadores idénticos, hoyos independientes y sin corte a la mitad del torneo.",
                 "<strong>No quiere decir que ganar sea suerte.</strong> Los golfistas de verdad no son iguales. Dice que una sola semana prueba menos de lo que parece.",
                 '<strong>La regla:</strong> gana quien completa las rondas con menos golpes. <a href="https://www.randa.org/rog/the-rules-of-golf/rule-3">R&amp;A, regla 3.3</a>. El par se define en su <a href="https://www.randa.org/roh/appendices/appendix-f">Apéndice F</a>.',
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}45-golf-negativos">calculo.py y resultado.json</a>.']))

# ---------- 24. México en los Grand Slam
s = lee("24-mexico-grand-slam")
HU, HD, WT, WD = s["hombres"]["ultimo_triunfo"], s["hombres"]["desde_entonces"], s["mujeres_desde_2020"]["triunfos"], s["mujeres_desde_2020"]["derrotas"]
RON = lambda n: {1: "Primera", 2: "Segunda", 3: "Tercera", 4: "Cuarta"}.get(n, n)
pagina("mexico-grand-slam.html", "México en los Grand Slam", f'El último triunfo de un hombre mexicano en singles fue en {HU["anio"]}. Las mujeres ganaron {len(WT)} partidos de 2020 a 2026.',
       "Tenis · cuadro principal de singles · 1993 a 2026",
       lede("Las mujeres van por otro lado", f'El último hombre mexicano que ganó un partido de singles en un Grand Slam fue {HU["mexicano"]}, en {HU["torneo"]} de {HU["anio"]}. De ahí a 2026 hubo {len(HD)} intentos y ninguna victoria.',
            f'De 2020 a 2026, las mexicanas ganaron {len(WT)} partidos. Cinco son de Renata Zarazúa, y uno, de Fernanda Contreras.')
       + kpis([("Último triunfo, hombres", HU["anio"], f'{HU["mexicano"]}, {HU["torneo"]}'), ("Intentos desde entonces", len(HD), "ninguna victoria"), ("Triunfos, mujeres", len(WT), "de 2020 a 2026")])
       + bloque("Los triunfos de las mexicanas", "Singles, cuadro principal, de 2020 a 2026.", tabla("Partidos ganados por mexicanas", ["Año", "Torneo", "Ronda", "Ganó", "A quién"], [[x["anio"], x["torneo"], RON(x["ronda"]), x["mexicano"], x["rival"]] for x in reversed(WT)]))
       + bloque("Los intentos de los hombres", f'Después del triunfo de {HU["anio"]}.', tabla("Partidos perdidos por mexicanos", ["Año", "Torneo", "Ronda", "Jugó", "Contra"], [[x["anio"], x["torneo"], RON(x["ronda"]), x["mexicano"], x["rival"]] for x in reversed(HD)]))
       + bloque("Los partidos que perdieron ellas", "También cuentan.", tabla("Partidos perdidos por mexicanas, 2020 a 2026", ["Año", "Torneo", "Ronda", "Jugó", "Contra"], [[x["anio"], x["torneo"], RON(x["ronda"]), x["mexicano"], x["rival"]] for x in reversed(WD)]))
       + metodo(['<strong>Datos:</strong> cuadros de Grand Slam en <a href="https://en.wikipedia.org/wiki/Grand_Slam_(tennis)">Wikipedia</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Esta lista se comparte con la misma licencia.',
                 "<strong>Qué cuenta:</strong> solo el cuadro principal de singles. No cuenta dobles ni la calificación. Los hombres se cuentan desde su último triunfo; las mujeres, desde 2020.",
                 "<strong>Llega al US Open de 2026.</strong> No incluye el Abierto de Australia de 2027.",
                 "<strong>Son pocos partidos:</strong> es un conteo, no una tendencia, y no dice por qué.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}24-mexico-grand-slam">datos y cálculo</a>.']))

# ---------- 26. Serie del Caribe
c2 = lee("26-serie-del-caribe")
CA, FU2 = c2["en_casa"], c2["fuera"]
PAIS = {"MEX": "México", "DOM": "República Dominicana", "PRI": "Puerto Rico", "VEN": "Venezuela", "CUB": "Cuba", "PAN": "Panamá", "COL": "Colombia"}
pagina("serie-del-caribe.html", "México de local en la Serie del Caribe", f'México organizó diez Series del Caribe antes de ganar una en casa. Desde 1971 ganó {len(CA["titulos"])} de {CA["torneos"]} como sede.',
       "Béisbol · Serie del Caribe · 1971 a 2026",
       lede("Diez torneos en casa antes de ganar uno", f'México fue sede en {len(c2["sedes_antes_del_primero"])} Series del Caribe antes de ganar la primera en su país, en {c2["primer_titulo_en_casa"]}.',
            f'Desde 1971 ganó {len(CA["titulos"])} de {CA["torneos"]} en casa y {len(FU2["titulos"])} de {FU2["torneos"]} fuera. Es más o menos lo mismo.')
       + kpis([("Títulos en casa", f'{len(CA["titulos"])} de {CA["torneos"]}', ", ".join(map(str, CA["titulos"]))), ("Títulos fuera", f'{len(FU2["titulos"])} de {FU2["torneos"]}', "desde 1971"), ("Primero en casa", c2["primer_titulo_en_casa"], "después de diez intentos")])
       + bloque("Cuando México fue sede", "Quién se llevó el título.", tabla("Series del Caribe en México", ["Año", "Campeón"], [[x["anio"], PAIS.get(x["campeon"], x["campeon"])] for x in reversed(c2["sedes_mexico"])]))
       + bloque("¿Y los demás en su casa?", "Desde 1971. Faltan tres torneos que se jugaron en Miami.", tabla("Títulos como sede", ["País", "Veces sede", "Títulos en casa"], [["México", CA["torneos"], len(CA["titulos"])]] + [[PAIS[k], x["torneos"], x["titulos"]] for k, x in c2["otros_en_casa"].items()], (1, 2)))
       + metodo(['<strong>Datos:</strong> Wikipedia en <a href="https://es.wikipedia.org/w/index.php?oldid=176794114">español</a> e <a href="https://en.wikipedia.org/w/index.php?oldid=1392890585">inglés</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>, con las versiones fijadas. Esta lista se comparte con la misma licencia.',
                 "<strong>Por qué desde 1971:</strong> es el año en que México empezó a participar.",
                 "<strong>Son pocos torneos:</strong> no alcanza para decir que ser sede ayude o estorbe. En algunos hubo dos equipos mexicanos, y no todos tuvieron el mismo número de participantes.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}26-serie-del-caribe">datos y cálculo</a>.']))

# ---------- 27. La Selección en Estados Unidos
u = lee("27-seleccion-en-eeuu")
UE, UM = u["desde_1990"]["estados_unidos"], u["desde_1990"]["mexico"]
pagina("seleccion-en-estados-unidos.html", "La Selección juega de visita en su casa", f'Desde 1990, la Selección varonil jugó {UE["partidos"]} partidos en Estados Unidos y {UM["partidos"]} en México.',
       "Futbol · Selección varonil · hasta noviembre de 2026",
       lede("El doble de partidos allá que acá", f'Desde 1990, la Selección mexicana varonil jugó {UE["partidos"]} partidos en Estados Unidos y {UM["partidos"]} en México.',
            "En los años setenta era al revés: 7 allá y 46 acá.")
       + kpis([("En Estados Unidos", UE["partidos"], "desde 1990"), ("En México", UM["partidos"], "desde 1990"), ("Amistosos allá", u["estados_unidos_amistosos"], f'y {u["estados_unidos_oficiales"]} de torneos o eliminatorias')])
       + bloque("Década por década", "Cuándo cambió.", tabla("Partidos de la Selección varonil", ["Década", "En Estados Unidos", "En México"], [[f'{x["decada"]}' + (" (hasta 2026)" if x["decada"] == 2020 else ""), x["estados_unidos"], x["mexico"]] for x in u["decadas"]], (1, 2)))
       + bloque("Cómo le va en cada lado", "Desde 1990.", tabla("Resultados según el país", ["Dónde", "Partidos", "Ganó", "Empató", "Perdió"], [["Estados Unidos", UE["partidos"], UE["gana"], UE["empata"], UE["pierde"]], ["México", UM["partidos"], UM["gana"], UM["empata"], UM["pierde"]]], (1, 2, 3, 4)))
       + metodo([f'<strong>Datos:</strong> <a href="https://github.com/martj42/international_results">martj42/international_results</a>, dominio público (CC0), hasta el {u["corte"][8:].lstrip("0")} de noviembre de 2026. No todas las fuentes cuentan los mismos partidos.',
                 "<strong>Qué cuenta:</strong> partidos de la Selección mayor varonil, según el país donde se jugaron. Incluye los del Mundial de 1994, las Copas Oro y las Copas América de 2016 y 2024.",
                 "<strong>Los penales</strong> no cuentan: un partido que se definió así aparece como empate.",
                 "<strong>No dice por qué</strong> se juega más allá.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}27-seleccion-en-eeuu">calculo.py y resultado.json</a>.']))

# ---------- 46. Box
x46 = lee("46-menos-golpes")
G4, C4, Q4 = x46["golpes"], x46["tarjeta"], x46["gana_con_menos_pct"]
pagina("menos-golpes.html", "Ganar la pelea con menos golpes", f'En box cada asalto se califica aparte. Por eso puedes conectar {G4["tu"]} golpes contra {G4["rival"]} y ganar {C4["tu"]}-{C4["rival"]}.',
       "Box · modelo propio",
       lede("La tarjeta no cuenta golpes: cuenta asaltos", "Cada asalto se califica aparte. Lo normal es diez puntos para quien lo gana y nueve para el otro, aunque uno haya conectado bastante más.",
            f'En nuestro ejemplo, tú conectas {G4["tu"]} golpes y tu rival {G4["rival"]}. Y ganas {C4["tu"]} a {C4["rival"]}.')
       + kpis([("Tus golpes", G4["tu"], f'tu rival, {G4["rival"]}'), ("Tu tarjeta", f'{C4["tu"]}-{C4["rival"]}', "a tu favor"), ("Qué tan seguido pasa", f'{Q4["de_las_que_tienen_ganador"]}%', "modelo con dos peleadores iguales")])
       + bloque("El ejemplo, asalto por asalto", "Siete asaltos ganados por poquito y cinco perdidos por mucho.", tabla("Doce asaltos imaginarios", ["Asaltos", "Tus golpes en cada uno", "Los de tu rival", "Quién los gana"], [[7, 12, 10, "Tú"], [5, 8, 16, "Tu rival"]], (0, 1, 2)))
       + bloque("Qué cambia para el peleador", "Conviene repartir la energía y cerrar los asaltos parejos: ganar uno con mucha ventaja normalmente vale lo mismo que ganarlo por un golpe.")
       + metodo(['<strong>La regla:</strong> sistema de diez puntos por asalto. <a href="https://www.abcboxing.com/wp-content/uploads/2024/08/abc-boxing-judge-manual.pdf">Manual del juez de la ABC</a>, de Estados Unidos, junio de 2024. Cada comisión puede ajustar.',
                 f'<strong>El modelo es nuestro:</strong> dos peleadores iguales, doce asaltos y 15 golpes limpios por asalto en promedio. Gana el asalto quien conecta más; si empatan, queda 10-10, algo raro en la vida real. En el ejemplo, si un juez diera 10-8 en dos de los asaltos perdidos, la pelea quedaría empatada a 113. Si se cuentan también las peleas empatadas, el porcentaje baja a {Q4["de_todas"]}%.',
                 "<strong>Lo que no ve:</strong> los jueces también miran la calidad del golpe, la defensa y el control. Una caída, o un asalto muy dominado, cambia la cuenta.",
                 "<strong>No dice</strong> que una pelea real haya estado bien o mal calificada.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}46-menos-golpes">calculo.py y resultado.json</a>.']))

# ---------- 47. MotoGP
o = lee("47-no-se-caen")
O = {r["inclinacion"]: r for r in o["filas"]}
pagina("no-se-caen.html", "¿Por qué no se caen?", f'La física de una moto inclinada: en la misma curva, a 45 grados se va a {O[45]["velocidad_kmh"]} km/h y a 64 grados, a {O[64]["velocidad_kmh"]}.',
       "MotoGP · física, modelo propio",
       lede("La inclinación equilibra la vuelta", "Al girar, la moto tiende a irse hacia afuera. Inclinarse lo equilibra, como cuando corres en círculo y el cuerpo se te va hacia adentro.",
            f'En una curva de cien metros de radio, con 45 grados vas a {O[45]["velocidad_kmh"]} km/h. Con 64, los de MotoGP, a {O[64]["velocidad_kmh"]}. Ahí la llanta empuja de lado con el doble del peso.')
       + kpis([("A 45 grados", f'{O[45]["velocidad_kmh"]} km/h', "empuja de lado con todo el peso"), ("A 64 grados", f'{O[64]["velocidad_kmh"]} km/h', "empuja con el doble del peso")])
       + bloque("Más inclinación, más velocidad", "La misma curva, de cien metros de radio.", tabla("Inclinación y velocidad", ["Grados", "Velocidad, km/h", "Empuje de lado, en veces su peso"], [[r["inclinacion"], r["velocidad_kmh"], r["empuje_en_pesos"]] for r in o["filas"]], (0, 1, 2)))
       + bloque("Cambia la curva, cambia la velocidad", "Mientras más cerrada, más despacio.", tabla("Velocidad según el radio de la curva", ["Radio, metros", "A 45 grados, km/h", "A 64 grados, km/h"], [[r["radio_m"], r["a_45"], r["a_64"]] for r in o["otras_curvas"]], (0, 1, 2)))
       + bloque("Por qué sacan el cuerpo", "A la misma velocidad, si el piloto se cuelga hacia adentro, la moto se inclina menos y cuida el agarre.")
       + metodo(["<strong>Es física de una curva ideal, no la velocidad de una pista real.</strong> Supone un piso plano, una llanta delgada y nada de ayuda de los alerones.",
                 "<strong>La cuenta:</strong> la tangente del ángulo es la velocidad al cuadrado entre la gravedad y el radio. El peso se cancela: el ángulo no depende de los kilos.",
                 'Los grados se miden desde la vertical: cero es la moto derecha. Los 64 son el máximo que da <a href="https://www.motogp.com/en/news/2026/09/08/why-do-motogp-bikes-use-slick-tyres-the-science-behind-racing-rubber/1089039">motogp.com</a>.',
                 "<strong>No lo intentes en la calle:</strong> con menos agarre, esa inclinación termina en el suelo.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}47-no-se-caen">calculo.py y resultado.json</a>.']))

# ---------- 28. El superlíder
# Revisión exacta de cada artículo de Wikipedia en español: de ahí salieron los datos
wiki = lambda r, texto: f'<a href="https://es.wikipedia.org/w/index.php?oldid={r}">{texto}</a>'
REV = {"Apertura 2023": 176363956, "Clausura 2024": 175573377, "Apertura 2024": 176364147, "Clausura 2025": 176364021, "Apertura 2025": 176739849, "Clausura 2026": 176873953, "Apertura 2026": 176841733}
revs = lambda *ts: ", ".join(wiki(REV[k], k) for k in (ts or REV))
ADAPTA = "Los datos adaptados de Wikipedia se comparten con su misma licencia, CC BY-SA 4.0."
y = lee("28-superlider")
EQ.update({"Deportivo Toluca": "Toluca", "Pumas UNAM": "Pumas", "Atlas Guadalajara": "Atlas", "Atlético San Luis": "San Luis"})
pagina("superlider.html", "La maldición del superlíder", f'En {y["torneos"]} torneos de Liga MX, el primer lugar fue campeón {y["lider_campeon"]} veces y perdió {y["lider_pierde_final"]} finales.',
       "Futbol · Liga MX · Apertura 2010 a Apertura 2026",
       lede("No hay maldición: ganar tres series es difícil", f'En {y["torneos"]} torneos, el superlíder llegó a {y["lider_en_final"]} finales. Ganó {y["lider_campeon"]} y perdió {y["lider_pierde_final"]}.',
            "Si el título se sorteara entre los ocho de la liguilla, al primero le tocaría uno de cada ocho. Gana uno de cada cuatro.")
       + kpis([("Superlíder campeón", f'{y["lider_campeon"]} de {y["torneos"]}', "torneos"), ("Finales del superlíder", y["lider_en_final"], f'perdió {y["lider_pierde_final"]}'), ("Segundo lugar campeón", y["campeon_por_puesto"]["2"], "veces"), ("Octavo lugar campeón", y["campeon_por_puesto"]["8"], "veces")])
       + bloque("De qué lugar salió el campeón", "Puesto en la tabla de la fase regular.", tabla("Campeones según su lugar en la tabla", ["Lugar", "Títulos"], [[k, v] for k, v in y["campeon_por_puesto"].items()], (0, 1)))
       + bloque("Torneo por torneo", "Quién fue primero y quién se llevó el título.", tabla("Superlíder y campeón", ["Torneo", "Superlíder", "¿Llegó a la final?", "Campeón", "Lugar del campeón"], [[r["torneo"], eq(r["lider"]), "Sí" if r["lider_en_final"] else "No", eq(r["campeon"]), r["puesto_campeon"]] for r in reversed(y["detalle"])], (4,)))
       + metodo([f'<strong>Datos:</strong> <a href="https://github.com/openfootball">openfootball</a> (CC0) hasta el Clausura 2025; después, Wikipedia en español ({revs("Apertura 2025", "Clausura 2026", "Apertura 2026")}). La tabla se rehizo partido por partido. {ADAPTA}',
                 "<strong>Son 32 torneos y no 33:</strong> el Clausura 2020 se canceló y no tuvo campeón. Que el segundo lugar tenga más títulos que el primero puede ser casualidad: no quiere decir que convenga quedar segundo.",
                 "<strong>El formato cambió:</strong> del Apertura 2020 al Apertura 2025 hubo repechaje o play-in antes de la liguilla. En los dos torneos de 2026 pasaron directo los ocho primeros.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}28-superlider">datos y conteo</a>.']))

# ---------- 60. El último cuarto de hora
q = lee("60-ultimo-cuarto")
LQ, WQ = q["liga_mx"], q["mundial"]
pagina("ultimo-cuarto.html", "El último cuarto de hora no dura quince minutos", f'De {LQ["goles"]} goles del Clausura 2026 de Liga MX, {LQ["ultimo_con_agregado"]} cayeron después del minuto 75, y {LQ["agregado_final"]} de ellos en el tiempo agregado.',
       "Futbol · Liga MX · Clausura 2026",
       lede("El último pedazo del partido es más largo", f'Después del minuto 75 cayeron {LQ["ultimo_con_agregado"]} de los {LQ["goles"]} goles del torneo: uno de cada cuatro. Pero ese pedazo trae también el tiempo agregado.',
            f'Sin el agregado quedan {LQ["tramos"]["76 a 90"]} goles, casi los mismos que del minuto 31 al 45: {LQ["tramos"]["31 a 45"]}. Casi todo el salto del final es tiempo agregado.')
       + kpis([("Del 76 en adelante", LQ["ultimo_con_agregado"], f'de {LQ["goles"]} goles'), ("En el agregado final", LQ["agregado_final"], "uno de cada doce goles"), ("Del 76 al 90, sin agregado", LQ["tramos"]["76 a 90"], "goles"), ("De más en el último tramo", LQ["de_mas"], "contra el promedio de los otros cinco")])
       + bloque("Los goles, por pedazos de quince minutos", "El tiempo agregado va aparte. En la cifra «de más en el último tramo» sí se suma, en los dos tiempos.",
                tabla("Goles según el minuto", ["Minuto", "Liga MX, Clausura 2026", "Mundial 2026"], [[k, LQ["tramos"][k], WQ["tramos"][k]] for k in LQ["tramos"]] + [["Agregado del primer tiempo", LQ["agregado_primer_tiempo"], WQ["agregado_primer_tiempo"]], ["Agregado del final", LQ["agregado_final"], WQ["agregado_final"]], ["Total", LQ["goles"], WQ["goles"]]], (1, 2)))
       + metodo([f"<strong>Datos:</strong> Liga MX, {wiki(176823818, "Wikipedia en español")}, fase regular hasta el 26 de abril de 2026. Mundial, <a href=\"https://github.com/openfootball/worldcup.json\">openfootball</a> (CC0), sin contar prórrogas. {ADAPTA}",
                 "<strong>No descarta el cansancio.</strong> Los goles van subiendo a lo largo del partido. Lo que decimos es que el brinco del final se explica casi todo por el tiempo agregado.",
                 "<strong>Es un torneo y un Mundial.</strong> En otros, el reparto puede cambiar.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}60-ultimo-cuarto">datos y conteo</a>.']))

# ---------- 62. Dieciocho equipos iguales
i8 = lee("62-dieciocho-iguales")
nt = lambda z: f'{"Apertura" if z[0] == "A" else "Clausura"} {z[1:]}'
AH, AN = i8["ahora"], i8["antes"]
pagina("dieciocho-iguales.html", "Dieciocho equipos iguales", f'Si los 18 equipos de Liga MX fueran idénticos, el líder terminaría con unos {i8["lider_tipico"]} puntos. Cuánto pesa la suerte en la tabla.',
       "Futbol · Liga MX · Apertura 2010 a Apertura 2026 · Modelo propio",
       lede("Hasta entre iguales hay un líder", f'Jugamos {i8["ligas_jugadas"]:,} veces una liga con dieciocho equipos idénticos. El primero terminó, por lo común, con {i8["lider_tipico"]} puntos.',
            f'Es lo que hizo Chivas como líder del Apertura 2026. No dice que Chivas sea del montón: dice que {i8["lider_tipico"]} es poco para un líder. En los últimos {AH["cuantos"]} torneos, el promedio fue {AH["lider_promedio"]}.')
       + kpis([("Líder entre iguales", i8["lider_tipico"], "puntos, lo típico"), ("Último entre iguales", i8["ultimo_tipico"], "puntos, lo típico"), ("Líder real, promedio", AH["lider_promedio"], f'últimos {AH["cuantos"]} torneos'), ("Lo que explica la suerte", f'{AH["suerte_pct"]}%', f'de las diferencias; margen, {AH["margen_95"][0]} a {AH["margen_95"][1]}')])
       + bloque("La liga inventada y la de verdad", "A la izquierda, los puntos típicos de cada lugar si todos fueran iguales. A la derecha, la tabla del Apertura 2026. Los empates en puntos se rompen por diferencia de goles y goles a favor.",
                tabla("Puntos por lugar en la tabla", ["Lugar", "Todos iguales", "Apertura 2026", "Equipo"], [[n + 1, a, b[1], b[0]] for n, (a, b) in enumerate(zip(i8["puesto_tipico"], i8["tabla_apertura_2026"]))], (0, 1, 2)))
       + bloque("La suerte pesaba más antes", "Qué parte de las diferencias de puntos saldría igual con equipos idénticos.",
                tabla("Peso de la suerte en la tabla", ["Torneos", "Suerte %", "Margen de 95%", "Puntos del líder, promedio"], [[f'{nt(z["torneos"][0])} a {nt(z["torneos"][1])}', z["suerte_pct"], f'{z["margen_95"][0]} a {z["margen_95"][1]}', z["lider_promedio"]] for z in (AN, AH)], (1, 3)))
       + metodo([f'<strong>Datos:</strong> <a href="https://github.com/openfootball">openfootball</a> (CC0) hasta el Clausura 2025; después, Wikipedia en español ({revs("Apertura 2025", "Clausura 2026", "Apertura 2026")}). {i8["partidos"]:,} partidos de fase regular, sin el Clausura 2020, que se canceló. {ADAPTA}',
                 "<strong>El modelo:</strong> los mismos partidos, sorteados. El de casa gana, empata o pierde tan seguido como en la liga real. Nadie es mejor que nadie.",
                 "<strong>Qué es «la suerte» aquí:</strong> la parte de la varianza de los puntos que aparece aunque todos sean iguales.",
                 "<strong>Es un modelo sencillo:</strong> cada partido empieza de cero, sin rachas, lesiones ni cansancio.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}62-dieciocho-iguales">datos y simulación</a>.']))

# ---------- 65. El goleador
g9 = lee("65-goleador")
DM, ON = g9["doce_o_mas"], g9["ocho_o_nueve"]
fg = lambda D: [[nt(z["torneo"]), z["jugador"], z["club"], z["goles"], z["siguiente"] if z["siguiente"] is not None else "Menos de 8, o ya no jugó"] for z in reversed(D["detalle"])]
pagina("goleador.html", "¿Qué le pasa al goleador?", f'De {DM["casos"]} casos de doce goles o más en Liga MX, {DM["repiten"]} se repitieron al torneo siguiente. De {ON["casos"]} de ocho o nueve, ninguno volvió a llegar a ocho.',
       "Futbol · Liga MX · Apertura 2023 a Apertura 2026",
       lede("Después de un gran torneo, lo normal es bajar", f'Rondón metió {g9["rondon"]} goles en el Apertura 2026. En los seis torneos anteriores, nadie había pasado de {g9["maximo_antes"]}.',
            f'De los {DM["casos"]} casos de doce goles o más, {DM["repiten"]} se repitieron al torneo siguiente. De los {ON["casos"]} de ocho o nueve, ninguno volvió a llegar a ocho.')
       + kpis([("Rondón, Apertura 2026", g9["rondon"], "goles en fase regular"), ("El máximo anterior", g9["maximo_antes"], "goles, en seis torneos"), ("Repiten doce o más", f'{DM["repiten"]} de {DM["casos"]}', "al torneo siguiente"), ("Repiten ocho o más", f'{ON["repiten"]} de {ON["casos"]}', "los que venían de ocho o nueve")])
       + bloque("Los de doce goles o más", "Cuántos metió cada uno en el torneo siguiente.", tabla("Goleadores de doce o más", ["Torneo", "Jugador", "Club", "Goles", "Torneo siguiente"], fg(DM), (3,)))
       + bloque("Los de ocho o nueve", "El mismo conteo, un escalón abajo.", tabla("Goleadores de ocho o nueve", ["Torneo", "Jugador", "Club", "Goles", "Torneo siguiente"], fg(ON), (3,)))
       + metodo([f"<strong>Datos:</strong> tablas de goleo de Wikipedia en español ({revs()}), fase regular, hasta el 22 de noviembre de 2026. {ADAPTA}",
                 "<strong>Por qué pasa:</strong> un gran torneo junta talento y suerte. El talento se queda; la suerte no se guarda. Se llama regresión a la media.",
                 "<strong>Son pocos casos,</strong> y algunos ya ni jugaban en la liga al torneo siguiente. La tabla de la fuente solo trae a los primeros: de los demás sabemos que no llegaron a ocho.",
                 f'<strong>Los de diez y once:</strong> otros {g9["diez_u_once"]["en_letra"]} casos ({g9["diez_u_once"]["quienes"]}) tampoco volvieron a llegar a ocho.',
                 "<strong>No es un pronóstico</strong> de cuántos goles hará Rondón.",
                 f'<strong>Para repetirlo:</strong> <a href="{REPO}65-goleador">datos y conteo</a>.']))

# ---------- 68. ¿Dónde acaba tu equipo?
z8 = lee("68-donde-acaba")
Z, ZP = z8["equipos"], z8["prueba"]
cien = lambda n: round(100 * n / z8["veces"])
lado = lambda a, b: f"{a} a {b}"
zb = "".join(f'<div class="bar-row"><span class="bar-name">{e(x["equipo"])}</span><span class="bar-track"><span class="bar-fill" style="left:0;width:{100 * x["entre_los_ocho"] / z8["veces"]:.1f}%"></span></span><span class="bar-val">{cien(x["entre_los_ocho"])}</span></div>' for x in Z)
pagina("donde-acaba.html", "¿Dónde acaba tu equipo?", f'Jugamos el Clausura 2027 {z8["veces"]:,} veces antes de la jornada 1: en cuántas queda cada uno de los 18 equipos entre los ocho primeros.',
       "Futbol · Liga MX · Clausura 2027 · Calculado el 29 de diciembre de 2026 · Modelo propio",
       lede("¿Dónde acaba tu equipo?", f'Jugamos el Clausura 2027 en la computadora {z8["veces"]:,} veces, antes de que empezara. Aquí está en cuántas queda cada equipo entre los ocho primeros, los que van a la liguilla.',
            f'{Z[0]["equipo"]} queda entre los ocho en {cien(Z[0]["entre_los_ocho"])} de cada cien; {Z[-1]["equipo"]}, en {cien(Z[-1]["entre_los_ocho"])}. Nadie está dentro y nadie está fuera.')
       + kpis([(Z[0]["equipo"], cien(Z[0]["entre_los_ocho"]), "de cada cien, entre los ocho"), (f'{Z[0]["equipo"]}, líder', cien(Z[0]["lider"]), "de cada cien; el que más"), (Z[-1]["equipo"], cien(Z[-1]["entre_los_ocho"]), "de cada cien, entre los ocho"), ("La prueba", f'{ZP["dijo_70_o_mas"][1]} de {ZP["dijo_70_o_mas"][0]}', "veces que dio 70 o más y sí quedó entre los ocho")])
       + bloque("Busca a tu equipo", "De cada cien torneos, en cuántos queda entre los ocho primeros.", f"<div>{zb}</div>")
       + bloque("La tabla completa", "«Lo más común» es el rango de lugares donde cae en al menos ocho de cada diez torneos.", tabla("Los 18 equipos, de cada cien torneos", ["Equipo", "Entre los ocho", "Líder", "Último", "Lugar promedio", "Lo más común"],
                [[x["equipo"], cien(x["entre_los_ocho"]), cien(x["lider"]) or "Menos de 1", cien(x["ultimo"]) or "Menos de 1", x["lugar_medio"], lado(*x["ocho_de_cada_diez"])] for x in Z], (1, 2, 3, 4)))
       + bloque("¿Se le puede creer?", f'Hicimos lo mismo con {ZP["torneos"]} torneos pasados, solo con lo que se sabía antes de empezar cada uno. Un caso es un equipo en un torneo.', tabla("Lo que dijo y lo que pasó", ["Le dio, de cada cien", "Casos", "Le dio, en promedio", "Quedó entre los ocho"],
                [[lado(round(100 * x["dijo"][0]), round(100 * x["dijo"][1])), x["casos"], f'{x["promedio_dicho_pct"]}%', f'{x["paso_pct"]}%'] for x in ZP["entre_los_ocho"]], (1, 2, 3)))
       + metodo(["<strong>Qué hicimos:</strong> un modelo nuestro calcula cada partido con los goles de los últimos torneos. Después se juegan los 153 partidos del calendario, una y otra vez, y se arma la tabla. El modelo no se publica; sus resultados, sí.",
                 "<strong>Lo que no sabe:</strong> fichajes, lesiones ni técnicos nuevos.",
                 f'<strong>Qué tanto falla:</strong> en promedio, se equivocó por {ZP["lugares_de_error"]} lugares en la tabla. A los de abajo les dio más de lo que consiguieron.',
                 "<strong>No se edita.</strong> Se calculó antes de la jornada 1 y así se queda. Antes de cada jornada, lo que el modelo dice de cada partido se guarda en <a href=\"../ligamx/pronosticos.html\">su registro</a>.",
                 f'<strong>Datos:</strong> <a href="https://github.com/openfootball">openfootball</a> (CC0) hasta el Clausura 2025; después, Wikipedia en español ({revs("Apertura 2025", "Clausura 2026", "Apertura 2026")}), hasta el 22 de noviembre de 2026. Calendario: {wiki(176852890, "Clausura 2027")}. {ADAPTA}',
                 f'<strong>Para comprobarlo:</strong> <a href="{REPO}68-donde-acaba">los resultados, con su fecha</a>.']))

# ---------- índice
# En el orden en que salen los videos
VIDEOS = [("Play action: engañar para lanzar", "../nfl/play-action.html", "Por qué funciona fingir la carrera en la NFL."),
          ("La final femenil: doce goles y un 5-5", "final-femenil.html", "América 7, Rayadas 5: el global, gol por gol."),
          ("Purdy contra los demás", "../nfl/nfl.html", "Cuánto vale cada jugada de pase, mariscal por mariscal."),
          ("La final del Mundial 2022", "../futbol/xg-final.html", "Los tiros de Argentina contra Francia, uno por uno."),
          ("La cancha más difícil", "cancha-mas-dificil.html", "Cuánto gana el equipo de casa en once torneos."),
          ("El líder en Navidad", "lider-navidad.html", "Qué pasó con quien iba primero y con quien iba último."),
          ("Por qué el chico le gana al grande", "chico-contra-grande.html", "Qué pasaría si cayeran más goles."),
          ("¿Qué significa «primera y diez»?", "primera-y-diez.html", "La regla básica de la NFL y cuánto vale un intento más."),
          ("¿Dónde acaba tu equipo?", "donde-acaba.html", "El Clausura 2027 de Liga MX, jugado diez mil veces antes de empezar."),
          ("¿Qué le pasa al goleador?", "goleador.html", "Qué tan seguido se repite un gran torneo en Liga MX."),
          ("Cuarto down: ¿jugársela o patear?", "cuarto-down.html", "Qué hacen los equipos y qué les sale."),
          ("La revancha en cuatro días", "revancha.html", "Si repite el que ganó la primera, en la NBA."),
          ("¿Con cuántos puntos pasas en la Champions?", "puntos-champions.html", "Qué pasó con cada cantidad de puntos."),
          ("Dieciocho equipos iguales", "dieciocho-iguales.html", "Cuánto pesa la suerte en la tabla de Liga MX."),
          ("¿Por qué se arrodillan?", "rodilla.html", "La resta con el reloj que cierra un partido de NFL."),
          ("El último cuarto de hora no dura quince minutos", "ultimo-cuarto.html", "En qué minuto caen los goles, con el agregado aparte."),
          ("La escalera del 15, 30, 40", "escalera-tenis.html", "Cómo una ventaja chica se vuelve enorme en el tenis."),
          ("México de local en la Serie del Caribe", "serie-del-caribe.html", "Cómo le va cuando es sede."),
          ("La Selección juega de visita en su casa", "seleccion-en-estados-unidos.html", "Cuántos partidos juega en cada país."),
          ("Ganar la pelea con menos golpes", "menos-golpes.html", "Cómo se califica el box."),
          ("¿Por qué no se caen?", "no-se-caen.html", "La física de una moto inclinada."),
          ("La maldición del superlíder", "superlider.html", "De qué lugar sale el campeón de Liga MX."),
          ("¿Por uno o por dos?", "../nfl/dos-puntos.html", "Qué conviene después de un touchdown."),
          ("El 2-0 traicionero", "dos-cero-traicionero.html", "Cuántas veces se escapa en Liga MX, y a quién se le fue."),
          ("Ganar con números negativos", "golf-negativos.html", "Qué es el par y qué tanto dice una semana de golf."),
          ("México en los Grand Slam", "mexico-grand-slam.html", "Los partidos de singles, uno por uno."),
          ("¿Por qué fallan tantos saques?", "saques-fallados.html", "Por qué fallar más puede darte más puntos en voleibol.")]
pagina("index.html", "Lo del video", "El análisis detrás de cada video de Deporte con Datos: las cifras, la fuente, el método y el código para repetirlo.", "Lo del video",
       lede("Lo del video", "Aquí está la cuenta detrás de cada video: las cifras completas, de dónde salen y qué no prueban.", "Si un número te parece raro, revísalo. Cada página trae sus datos o resultados; el código, salvo si el modelo es privado.")
       + '<section><div class="analysis-index">' + "".join(f'<article class="analysis-card"><h3><a href="{u}">{e(t)}</a></h3><p>{e(d)}</p></article>' for t, u, d in VIDEOS) + "</div></section>")
print(len(list(SAL.glob("*.html"))), "páginas en docs/videos/")
