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
 const rows={angle:DATA.by_angle,recon:DATA.reconciliation,origen:DATA.by_origin,ctx:DATA.by_context}[v];
 bars("#pa-bars",rows,"xt_per_attempt",x=>x.toFixed(4),r=>r.group,
  r=>"n="+num(r.n)+" · acierto "+pct(r.complete_pct,2)+" · Δx "+r.dx_mean.toFixed(1));
 document.querySelector("#pa-view-note").textContent={
  angle:"Recto 0–15°: 59.38% y xT 0.0030; diagonal 45–60°: 81.22% y 0.0035.",
  recon:"Adelante 42,102 (61.45%); no adelante 26,413 con xT −0.0004.",
  origen:"Diagonal desde x 70–100: xT 0.0068; desde campo propio: 0.0012.",
  ctx:"Diagonal bajo presión: 59.99% completo; sin presión: 80.27%."}[v];}
function renderTable(rows){document.querySelector("#pa-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.diagonal_share_of_forward,2)}</td><td class="num">${pct(r.straight_share_of_forward,2)}</td><td class="num">${pct(r.complete_pct,2)}</td><td class="num">${r.xt_per_attempt.toFixed(4)}</td></tr>`).join("");}
fetch("../data/wc2022_forward_pass_angle.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pa-table",DATA.teams,renderTable,"diagonal_share_of_forward");
 document.querySelectorAll('input[name="pa-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pa-view-note").textContent="No se pudieron cargar los datos.";});
