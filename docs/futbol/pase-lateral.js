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

function render(){const v=document.querySelector('input[name="pl-view"]:checked').value;
 const rows={comp:DATA.comparison,width:DATA.by_width,dir:DATA.by_direction,origen:DATA.by_origin,ctx:DATA.by_context}[v];
 bars("#pl-bars",rows,"xt_per_attempt",x=>x.toFixed(4),r=>r.group,
  r=>"n="+num(r.n)+" · acierto "+pct(r.complete_pct,2)+" · |Δy| "+r.absdy_mean.toFixed(1));
 document.querySelector("#pl-view-note").textContent={
  comp:"Lateral 53.32% de los pases, xT 0.0023; adelante dominante 0.0032.",
  width:"Ancho |Δy|≥20: xT 0.0043; corto |Δy|<5 acierta 51.15%.",
  dir:"Hacia el centro 0.0044; hacia la banda −0.0002.",
  origen:"Desde x 100–121: xT 0.0167 y tiro 28.12% (centro/cutback).",
  ctx:"Bajo presión: 77.50% completo y xT 0.0006."}[v];}
function renderTable(rows){document.querySelector("#pl-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.lateral_share_of_all,2)}</td><td class="num">${pct(r.complete_pct,2)}</td><td class="num">${r.xt_per_attempt.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_lateral_pass_full.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pl-table",DATA.teams,renderTable,"lateral_share_of_all");
 document.querySelectorAll('input[name="pl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pl-view-note").textContent="No se pudieron cargar los datos.";});
