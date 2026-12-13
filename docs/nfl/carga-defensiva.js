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

function render(){const v=document.querySelector('input[name="cd-view"]:checked').value;
 const rows={prev:DATA.by_prev_tackles,cum:DATA.by_cum3,grupo:DATA.by_group,descanso:DATA.rest_x_load}[v];
 bars("#cd-bars",rows,"next_tackles",x=>x.toFixed(1),r=>r.group,
  r=>"n="+num(r.n)+" · dif. vs media "+(r.diff_vs_season>=0?"+":"")+r.diff_vs_season.toFixed(3)+" · EPA/crédito "+r.next_epa_per_credit.toFixed(3));
 document.querySelector("#cd-view-note").textContent={
  prev:"Tras 9+ tackles: 6.9 siguientes y +0.020 contra su media (n=3,296).",
  cum:"Acumulado 21+ en 3: 7.2 siguientes y +0.011 contra su media.",
  grupo:"EPA/crédito siguiente DL −0.321, LB −0.128, DB +0.380: trabajos distintos sin snaps.",
  descanso:"Descanso corto tras 9+: 7.0 siguientes, +0.004; normal: 7.1, +0.022."}[v];}
function renderTable(rows){document.querySelector("#cd-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td>${r.group}</td><td class="num">${r.games_after_9plus}</td><td class="num">${r.next_tackles.toFixed(1)}</td><td class="num">${(r.diff_vs_season>=0?"+":"")+r.diff_vs_season.toFixed(3)}</td></tr>`).join("");}
fetch("../data/nfl_defensive_workload.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cd-table",DATA.players,renderTable,"diff_vs_season");
 document.querySelectorAll('input[name="cd-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cd-view-note").textContent="No se pudieron cargar los datos.";});
