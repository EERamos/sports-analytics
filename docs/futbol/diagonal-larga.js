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

function render(){const v=document.querySelector('input[name="dl-view"]:checked').value;
 const rows={comp:DATA.comparison,dir:DATA.by_direction,origen:DATA.by_origin,reinicio:DATA.by_restart}[v];
 bars("#dl-bars",rows,"xt_per_attempt",x=>x.toFixed(4),r=>r.group,
  r=>"n="+num(r.n)+" · acierto "+pct(r.complete_pct,2)+" · Δx "+r.dx_mean.toFixed(1));
 document.querySelector("#dl-view-note").textContent={
  comp:"Diagonal xT 0.0040 por intento contra 0.0064 del switch y 0.0031 del largo no diagonal.",
  dir:"Adelante 43.31% de acierto y xT 0.0055; atrás 99.18% y −0.0032. Sin diagonal lateral posible.",
  origen:"Desde x 70–100: xT 0.0122 por intento; desde x <40: 0.0023.",
  reinicio:"Reinicio xT 0.0075 contra 0.0032 en juego abierto."}[v];}
function renderTable(rows){document.querySelector("#dl-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.n}</td><td class="num">${r.diagonals_per_match.toFixed(2)}</td><td class="num">${pct(r.complete_pct,2)}</td><td class="num">${r.xt_per_attempt.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_diagonal_long_full.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#dl-table",DATA.teams,renderTable,"n");
 document.querySelectorAll('input[name="dl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#dl-view-note").textContent="No se pudieron cargar los datos.";});
