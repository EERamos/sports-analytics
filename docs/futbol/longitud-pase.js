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

function render(){const v=document.querySelector('input[name="lp-view"]:checked').value;
 const rows={length:DATA.by_length,origen:DATA.by_origin,ctx:DATA.by_context}[v];
 bars("#lp-bars",rows,"xt_per_attempt",x=>x.toFixed(4),r=>r.group,
  r=>"n="+num(r.n)+" · acierto "+pct(r.complete_pct,2)+" · "+r.length_mean.toFixed(1)+" m");
 document.querySelector("#lp-view-note").textContent={
  length:"30+ m: 62.21% y xT 0.0047; 10–15 m: 91.24% y 0.0009; 0–5 m: 39.91%.",
  origen:"Largo desde x 100–121: xT 0.0260 y acierto 34.02% (centro).",
  ctx:"Largo de reinicio xT 0.0108; en juego abierto 0.0035; bajo presión 0.0012."}[v];}
function renderTable(rows){document.querySelector("#lp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.long_share,2)}</td><td class="num">${pct(r.short_share,2)}</td><td class="num">${pct(r.complete_pct,2)}</td><td class="num">${r.xt_per_attempt.toFixed(4)}</td><td class="num">${r.mean_length.toFixed(1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_length.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#lp-table",DATA.teams,renderTable,"long_share");
 document.querySelectorAll('input[name="lp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#lp-view-note").textContent="No se pudieron cargar los datos.";});
