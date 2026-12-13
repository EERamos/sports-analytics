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

function render(){const v=document.querySelector('input[name="cq-view"]:checked').value;
 const rows=v==="bandas"?DATA.by_prev_dropbacks:v==="acumulado"?DATA.by_cum3:DATA.rest_x_load;
 bars("#cq-bars",rows,"diff_vs_season",x=>(x>=0?"+":"")+x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · sig. "+r.next_dropbacks.toFixed(1)+" dropbacks");
 document.querySelector("#cq-view-note").textContent=v==="bandas"?"Tras 45+: -0.001 contra su media; tras <25: +0.036.":v==="acumulado"?"125+ en 3: +0.004 y 38.8 dropbacks siguientes.":"Descanso corto tras 40+ (n=82): -0.025.";}
function renderTable(rows){document.querySelector("#cq-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.games_after_40plus}</td><td class="num">${r.next_dropbacks.toFixed(1)}</td><td class="num">${r.next_epa_per_db.toFixed(3)}</td><td class="num">${r.diff_vs_season.toFixed(3)}</td></tr>`).join("");}
fetch("../data/nfl_qb_workload.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cq-table",DATA.players,renderTable,"diff_vs_season");
 document.querySelectorAll('input[name="cq-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cq-view-note").textContent="No se pudieron cargar los datos.";});
