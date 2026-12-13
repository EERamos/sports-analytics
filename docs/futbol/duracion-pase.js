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
function render(){const v=document.querySelector('input[name="dp-view"]:checked').value;
 const rows={dur:DATA.by_duration,mid:DATA.by_duration_mid_length,long:DATA.by_duration_long_length,ctx:DATA.by_context}[v];
 bars("#dp-bars",rows,"complete_pct",x=>pct(x,2),r=>r.group,
  r=>"n="+num(r.n)+" · "+r.length_mean.toFixed(1)+" m · xT "+r.xt_per_attempt.toFixed(4));
 document.querySelector("#dp-view-note").textContent={
  dur:"1–1.5 s completa 90.84%; 3+ s solo 44.05% (54.1 m).",
  mid:"10–20 m: 1–1.5 s 93.70%; 2–3 s 76.41%.",
  long:"20–30 m: 1–1.5 s 89.72%; 3+ s 63.33%.",
  ctx:"Reinicio xT 0.0041; bajo presión acierto 70.84%."}[v];}
function renderTable(rows){document.querySelector("#dp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n)}</td><td class="num">${r.duration_med.toFixed(2)}</td><td class="num">${pct(r.slow_share,2)}</td><td class="num">${pct(r.complete_pct,2)}</td><td class="num">${r.length_mean.toFixed(1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_duration.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#dp-table",DATA.teams,renderTable,"slow_share");
 document.querySelectorAll('input[name="dp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#dp-view-note").textContent="No se pudieron cargar los datos.";});
