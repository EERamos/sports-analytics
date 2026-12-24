"""Hace las páginas de docs/videos/ con los resultado.json de esta carpeta. Uso: python videos/construir.py"""
import html
import json
from pathlib import Path

R = Path(__file__).resolve().parent
SAL = R.parent / "docs" / "videos"
BASE = "https://eeramos.github.io/sports-analytics/videos/"
REPO = "https://github.com/EERamos/sports-analytics/tree/main/videos/"
e = lambda s: html.escape(str(s), quote=False)
lee = lambda c: json.loads((R / c / "resultado.json").read_text(encoding="utf-8"))


def tabla(titulo, cab, filas, num=()):
    th = "".join(f'<th scope="col"{" class=\"num\"" if i in num else ""}>{e(c)}</th>' for i, c in enumerate(cab))
    tr = "".join("<tr>" + "".join(f'<td{" class=\"num\"" if i in num else ""}>{e(c)}</td>' for i, c in enumerate(f)) + "</tr>\n" for f in filas)
    return f'<div class="table-scroll" tabindex="0"><table><caption class="chart-note">{e(titulo)}</caption><thead><tr>{th}</tr></thead><tbody>\n{tr}</tbody></table></div>'


def kpis(items):
    return '<dl class="kpi-strip" aria-label="Cifras clave">' + "".join(f'<div class="kpi"><dt>{e(a)}</dt><dd>{e(b)}</dd><p class="kpi-note">{e(c)}</p></div>' for a, b, c in items) + "</dl>"


def pagina(archivo, titulo, desc, linea, cuerpo):
    inicio = "" if archivo == "index.html" else ' · <a href="index.html">Lo del video</a>'
    (SAL / archivo).write_text(f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)} · Deporte con Datos</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#4A22C9">
<meta property="og:title" content="{html.escape(titulo)} · Deporte con Datos">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="article">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,700;0,800;1,800&amp;family=Barlow:ital,wght@0,500;0,600;1,500&amp;display=swap" rel="stylesheet">
<link rel="canonical" href="{BASE}{"" if archivo == "index.html" else archivo}">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../style.css">
</head>
<body>
<a class="skip-link" href="#contenido">Saltar al contenido</a>
<header class="masthead">
  <div class="mast-row"><p class="mast-name"><img class="mast-logo" src="../logo-simbolo.svg" alt="" aria-hidden="true">Deporte con Datos</p>
  <p class="mast-meta">Datos reproducibles</p></div>
  <div class="rule-double" aria-hidden="true"></div>
  <p class="dateline">{e(linea)} · <a href="../index.html">Inicio</a>{inicio}</p>
</header>
<main id="contenido">
{cuerpo}
</main>
<footer>
  <div class="rule-double" aria-hidden="true"></div>
  <p class="foot-name">Deporte con Datos</p>
  <p class="foot-note">Análisis con fines educativos; no recomendamos apuestas.</p>
</footer>
</body>
</html>
''', encoding="utf-8", newline="\n")


def lede(h1, texto, veredicto):
    return f'''<section class="lede"><h1 class="small">{e(h1)}</h1><div class="lede-grid"><p class="standfirst">{e(texto)}</p>
<aside class="verdict" aria-label="En corto"><h2>En corto</h2><p>{e(veredicto)}</p></aside></div></section>'''


def bloque(h2, texto, resto=""):
    return f'<section><div class="section-head"><h2>{e(h2)}</h2><p>{e(texto)}</p></div>{resto}</section>'


def metodo(items):
    return '<section class="method"><h2>Cómo se hizo y qué no prueba</h2><ul>' + "".join(f"<li>{x}</li>" for x in items) + "</ul></section>"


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
          ("El 2-0 traicionero", "dos-cero-traicionero.html", "Cuántas veces se escapa en Liga MX, y a quién se le fue."),
          ("¿Por qué fallan tantos saques?", "saques-fallados.html", "Por qué fallar más puede darte más puntos en voleibol."),
          ("Cuarto down: ¿jugársela o patear?", "cuarto-down.html", "Qué hacen los equipos y qué les sale."),
          ("La revancha en cuatro días", "revancha.html", "Si repite el que ganó la primera, en la NBA."),
          ("¿Con cuántos puntos pasas en la Champions?", "puntos-champions.html", "Qué pasó con cada cantidad de puntos."),
          ("La escalera del 15, 30, 40", "escalera-tenis.html", "Cómo una ventaja chica se vuelve enorme en el tenis.")]
pagina("index.html", "Lo del video", "El análisis detrás de cada video de Deporte con Datos: las cifras, la fuente, el método y el código para repetirlo.", "Lo del video",
       lede("Lo del video", "Aquí está la cuenta detrás de cada video: las cifras completas, de dónde salen y qué no prueban.", "Si un número te parece raro, puedes repetirlo. El código y los datos están en cada página.")
       + '<section><div class="analysis-index">' + "".join(f'<article class="analysis-card"><h3><a href="{u}">{e(t)}</a></h3><p>{e(d)}</p></article>' for t, u, d in VIDEOS) + "</div></section>")
print(len(list(SAL.glob("*.html"))), "páginas en docs/videos/")
