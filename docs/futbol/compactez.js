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

const VIEWS={between:"xG por tiro por tercil de defensores entre tirador y portería: el muro manda.",
 block_x:"xG por tiro por altura media del bloque (x de defensores de campo; alta = hundido).",
 spread_y:"xG por tiro por ancho defensivo (desviación lateral): estrecho concede más.",
 nearest:"xG por tiro por distancia del defensor más cercano: selección, no causalidad.",
 gk_off_line:"xG por tiro por distancia del portero a su línea (120 − x)."};
function render(){const v=document.querySelector('input[name="co-view"]:checked').value;
 bars("#co-bars",DATA.by_metric[v],"xg_per_shot",x=>x.toFixed(3),r=>r.group,
  r=>`${r.n} tiros · media métrica ${r.metric_mean} · ${r.goals} goles`);
 document.querySelector("#co-view-note").textContent=VIEWS[v];}
function renderTable(rows){document.querySelector("#co-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.shots_faced}</td>
 <td class="num">${r.xg_per_shot.toFixed(3)}</td><td class="num">${r.between}</td>
 <td class="num">${r.block_x}</td><td class="num">${r.spread_y}</td><td class="num">${r.nearest}</td></tr>`).join("");}
fetch("../data/wc2022_defensive_compactness.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#co-table",d.teams,renderTable,"xg_per_shot");
 document.querySelectorAll('input[name="co-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#co-view-note").textContent="No se pudieron cargar los datos.";});
