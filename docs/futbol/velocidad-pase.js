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
function render(){const v=document.querySelector('input[name="vp-view"]:checked').value;
 const rows={speed:DATA.by_speed,mid:DATA.by_speed_mid_length,height:DATA.by_height,ctx:DATA.by_context}[v];
 bars("#vp-bars",rows,"xt_per_attempt",x=>x.toFixed(4),r=>r.group,
  r=>"n="+num(r.n)+" · acierto "+pct(r.complete_pct,2)+" · "+r.speed_mean.toFixed(2)+" m/s");
 document.querySelector("#vp-view-note").textContent={
  speed:"15+ m/s: 74.79% y xT 0.0039; duración mediana ~1.3 s en todas las bandas.",
  mid:"10–20 m: 11–15 m/s completa 94.25%; 5–8 m/s solo 81.78%.",
  height:"Pase alto: 16.47 m/s, 37.9 m, acierto 44.18%, xT 0.0064.",
  ctx:"Reinicio xT 0.0041; bajo presión 0.0003 y acierto 70.84%."}[v];}
function renderTable(rows){document.querySelector("#vp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n)}</td><td class="num">${r.speed_mean.toFixed(2)}</td><td class="num">${r.speed_med.toFixed(2)}</td><td class="num">${pct(r.fast_share,2)}</td><td class="num">${pct(r.complete_pct,2)}</td><td class="num">${r.length_mean.toFixed(1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_speed.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#vp-table",DATA.teams,renderTable,"speed_mean");
 document.querySelectorAll('input[name="vp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#vp-view-note").textContent="No se pudieron cargar los datos.";});
