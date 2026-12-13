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
function render(){const v=document.querySelector('input[name="pa-view"]:checked').value;
 const rows={comp:DATA.comparison,depth:DATA.by_depth,origen:DATA.by_origin,ctx:DATA.by_context}[v];
 bars("#pa-bars",rows,"xt_per_attempt",x=>x.toFixed(4),r=>r.group,
  r=>"n="+num(r.n)+" · acierto "+pct(r.complete_pct,2)+" · Δx "+r.dx_mean.toFixed(1));
 document.querySelector("#pa-view-note").textContent={
  comp:"Atrás 37.66% de los pases, xT −0.0004; adelante 0.0035.",
  depth:"Leve +0.0015; fuerte (Δx≤−20) −0.0042 con 99.14% de acierto.",
  origen:"Desde x 100–121: xT +0.0095 y tiro 30.23% (cutback/reinicio).",
  ctx:"Bajo presión: 88.63% completo y xT −0.0019."}[v];}
function renderTable(rows){document.querySelector("#pa-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.back_share_of_all,2)}</td><td class="num">${pct(r.complete_pct,2)}</td><td class="num">${r.xt_per_attempt.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_backward_pass_full.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pa-table",DATA.teams,renderTable,"back_share_of_all");
 document.querySelectorAll('input[name="pa-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pa-view-note").textContent="No se pudieron cargar los datos.";});
