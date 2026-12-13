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

function render(){const v=document.querySelector('input[name="ct-view"]:checked').value;
 const rows=v==="acumulado"?DATA.by_cum3:v==="descanso"?DATA.rest_x_load:DATA.by_prev_targets;
 bars("#ct-bars",rows,"diff_vs_season",x=>(x>=0?"+":"")+x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · "+r.next_targets.toFixed(1)+" targets sig. · EPA/target "+r.next_epa_per_target.toFixed(3));
 document.querySelector("#ct-view-note").textContent=v==="acumulado"?"27+ en 3 partidos: 8.3 siguientes, +0.021 contra su media.":v==="descanso"?"Descanso corto tras 8+ (n=46): +0.071. Muestra chica, selección.":"Tras 10+ targets: +0.045 contra su media; tras 0–3: −0.001.";}
function renderTable(rows){document.querySelector("#ct-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.games_after_8plus}</td><td class="num">${r.next_targets.toFixed(1)}</td><td class="num">${r.next_epa_per_target.toFixed(3)}</td><td class="num">${(r.diff_vs_season>=0?"+":"")+r.diff_vs_season.toFixed(3)}</td></tr>`).join("");}
fetch("../data/nfl_te_workload.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ct-table",DATA.players,renderTable,"games_after_8plus");
 document.querySelectorAll('input[name="ct-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ct-view-note").textContent="No se pudieron cargar los datos.";});
