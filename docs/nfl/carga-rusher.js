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
function render(){const v=document.querySelector('input[name="cr-view"]:checked').value;
 const rows={prev:DATA.by_prev_pressure,cum:DATA.by_cum3,grupo:DATA.by_group,desc:DATA.rest_x_load}[v];
 bars("#cr-bars",rows,"next_pressure",x=>x.toFixed(2),r=>r.group,
  r=>"n="+num(r.n)+" · sacks "+r.next_sacks.toFixed(2)+" · hits "+r.next_hits.toFixed(2)+" · EPA/cr "+r.next_epa_per_credit.toFixed(3));
 document.querySelector("#cr-view-note").textContent={
  prev:"Tras 4+: 2.37 siguientes y 32.60% repite 3+.",
  cum:"Acumulado 10+ en 3: 2.64 siguientes, sin castigo.",
  grupo:"DB tras presión: 1.56 siguientes, 6.13% repite 3+.",
  desc:"Descanso corto tras 3+: 2.65 siguientes (n=113)."}[v];}
function renderTable(rows){document.querySelector("#cr-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name} <span class="bar-team">${r.group}</span></td><td class="num">${r.games_after_3plus}</td><td class="num">${r.next_pressure.toFixed(2)}</td><td class="num">${pct(r.share_next_3plus,2)}</td><td class="num">${r.diff_vs_season.toFixed(3)}</td></tr>`).join("");}
fetch("../data/nfl_pass_rusher_workload.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cr-table",DATA.players,renderTable,"next_pressure");
 document.querySelectorAll('input[name="cr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cr-view-note").textContent="No se pudieron cargar los datos.";});
