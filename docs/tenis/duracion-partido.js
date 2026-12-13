"use strict";
function bars(el,rows,key,fmt,nameFn,subFn){const vals=rows.map(r=>r[key]).filter(v=>v!=null);
 const lo=Math.min(0,...vals),hi=Math.max(0,...vals),span=hi-lo||1;
 document.querySelector(el).innerHTML=rows.map(r=>{const v=r[key];
  const left=((Math.min(0,v)-lo)/span)*100,width=(Math.abs(v)/span)*100;
  return `<div class="bar-row"><span class="bar-name">${nameFn(r)}<span class="bar-team">${subFn(r)}</span></span>
  <span class="bar-track"><span class="bar-fill${v<0?" neg":""}" style="left:${left}%;width:${width}%"></span>
  ${lo<0?`<span class="bar-zero" style="left:${((0-lo)/span)*100}%"></span>`:""}</span>
  <span class="bar-val">${fmt(v)}</span></div>`;}).join("");}
function sortable(tableSel,rows,render,defaultKey){let key=defaultKey,dir=-1;
 const draw=()=>render(rows.slice().sort((a,b)=>dir*(((a[key]??-Infinity))-((b[key]??-Infinity)))));
 document.querySelectorAll(tableSel+" th.sortable").forEach(th=>{th.addEventListener("click",()=>{
  if(key===th.dataset.key)dir*=-1;else{key=th.dataset.key;dir=-1;}draw();});});draw();}
const pct=(v,d=1)=>(100*v).toFixed(d)+"%";
const num=v=>Math.round(v).toLocaleString("es");
let DATA=null;

function render(){const v=document.querySelector('input[name="dp-view"]:checked').value;
 if(v==="superficie"){bars("#dp-bars",DATA.by_surface,"min_per_game",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · media "+r.minutes_mean+" min · juegos "+r.games_mean);}
 else if(v==="juegos"){bars("#dp-bars",DATA.by_games,"minutes_mean",x=>Math.round(x)+" min",r=>r.group,r=>"n="+num(r.n)+" · mediana "+r.minutes_median+" · >180 "+pct(r.over180_pct));}
 else if(v==="era"){bars("#dp-bars",DATA.by_era,"min_per_game",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · media "+r.minutes_mean+" min · juegos "+r.games_mean);}
 else{bars("#dp-bars",DATA.by_format.concat(DATA.by_level),"over180_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · media "+r.minutes_mean+" min · mediana "+r.minutes_median);}
 document.querySelector("#dp-view-note").textContent=v==="superficie"?"Arcilla 4.59 min/juego, hierba 4.09; pero hierba dura más en total por más juegos.":v==="juegos"?"De 65.8 min con ≤16 juegos a 210.8 con 41+: el marcador manda, con error medio de 11.3 min en Bo3.":v==="era"?"Minutos por juego 4.22 (2015-2019) a 4.61 (2023-2026*): más lento, no más juegos.":"Best-of-5 pasa de 3 horas el 31.1%; best-of-3 solo el 1.5%.";}
function renderTable(rows){document.querySelector("#dp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${r.minutes_mean}</td><td class="num">${r.minutes_median}</td><td class="num">${r.minutes_p90}</td><td class="num">${pct(r.over180_pct)}</td><td class="num">${r.min_per_game.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_match_duration.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#dp-table",DATA.by_round,renderTable,"minutes_mean");
 document.querySelectorAll('input[name="dp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#dp-view-note").textContent="No se pudieron cargar los datos.";});
