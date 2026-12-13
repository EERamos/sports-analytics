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

function render(){const v=document.querySelector('input[name="pf-view"]:checked').value;
 const rows=v==="origen"?DATA.by_origin:v==="longitud"?DATA.by_length:DATA.comparison;
 bars("#pf-bars",rows,"xg_per_100_attempts",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · completo "+pct(r.complete_pct)+" · fuera de juego "+pct(r.offside_pct));
 document.querySelector("#pf-view-note").textContent=v==="origen"?"Origen 80–100: 5.72 xG/100 intentos; x<60: 1.57.":v==="longitud"?"Corto (<12): 10.00; largo (22+): 2.49.":"Filtrado 3.75 contra 0.53 del otro pase desde x≥80.";}
function renderTable(rows){document.querySelector("#pf-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.n}</td><td class="num">${pct(r.complete_pct)}</td><td class="num">${pct(r.offside_pct)}</td><td class="num">${r.xg_per_100_attempts.toFixed(2)}</td></tr>`).join("");}
fetch("../data/wc2022_through_ball.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pf-table",DATA.teams,renderTable,"n");
 document.querySelectorAll('input[name="pf-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pf-view-note").textContent="No se pudieron cargar los datos.";});
