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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="dm-view"]:checked').value;
 if(v==="diff"){const labels={perdiendo_9mas:"Perdiendo 9+",perdiendo_1_8:"Perdiendo 1–8",
   empatado:"Empatado",ganando:"Ganando"};
  bars("#dm-bars",DATA.by_diff_q4,"epa_per_play",x=>sgn(x,3),r=>labels[r.group],
   r=>`${r.plays.toLocaleString("es")} jugadas · pase ${pct(r.pass_rate)} · turnover ${pct(r.turnover_rate)}`);
  document.querySelector("#dm-view-note").textContent="EPA por jugada en Q4 (últimos 120 s) según marcador del equipo en ataque. Ganando se compra reloj.";return;}
 if(v==="timeouts"){bars("#dm-bars",DATA.by_timeouts_drill,"epa_per_play",x=>sgn(x,3),
   r=>r.timeouts+" timeouts",r=>`${r.plays.toLocaleString("es")} jugadas · pase ${pct(r.pass_rate)} · turnover ${pct(r.turnover_rate)}`);
  document.querySelector("#dm-view-note").textContent="Drill Q4 perdiendo por 1–8, por timeouts propios restantes.";return;}
 bars("#dm-bars",DATA.by_clock_drill,"epa_per_play",x=>sgn(x,3),r=>r.bin+" s",
  r=>`${r.plays.toLocaleString("es")} jugadas · pase ${pct(r.pass_rate)} · turnover ${pct(r.turnover_rate)}`);
 document.querySelector("#dm-view-note").textContent="Drill Q4 perdiendo por 1–8, por segundos restantes: el último medio minuto se desploma.";}
function renderTable(rows){document.querySelector("#dm-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.qb}</td><td class="num">${r.plays}</td>
 <td class="num">${sgn(r.epa_per_play,3)}</td><td class="num">${pct(r.success_rate)}</td>
 <td class="num">${pct(r.turnover_rate)}</td><td class="num">${pct(r.td_rate)}</td></tr>`).join("");}
fetch("../data/nfl_two_minute.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#dm-table",d.qb_drill_min60,renderTable,"epa_per_play");
 document.querySelectorAll('input[name="dm-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#dm-view-note").textContent="No se pudieron cargar los datos.";});
