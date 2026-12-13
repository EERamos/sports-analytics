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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;

const VIEWS={deciles:"Goles menos xG por decil de xG (143 tiros cada uno, sin penales); sub: goles contra esperado y z.",
 body:"Goles menos xG por parte del cuerpo (sin penales).",
 tech:"Goles menos xG por técnica (sin penales); n pequeño abajo."};
function render(){const v=document.querySelector('input[name="cx-view"]:checked').value;
 const rows=v==="deciles"?DATA.deciles_nonpen:v==="body"?DATA.by_body:DATA.by_technique;
 bars("#cx-bars",rows,"obs_minus_exp",x=>sgn(x,1),r=>r.group,
  r=>`${r.shots} tiros · ${r.goals} goles vs ${r.xg.toFixed(1)} xG · z=${sgn(r.z)}`);
 document.querySelector("#cx-view-note").textContent=VIEWS[v];}
function renderTable(rows){document.querySelector("#cx-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.shots}</td>
 <td class="num">${r.goals}</td><td class="num">${r.xg.toFixed(2)}</td>
 <td class="num">${sgn(r.obs_minus_exp)}</td>
 <td class="num">${sgn(r.resid_per_shot_shrunk,4)}</td></tr>`).join("");}
fetch("../data/wc2022_xg_calibration.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cx-table",d.teams,renderTable,"resid_per_shot_shrunk");
 document.querySelectorAll('input[name="cx-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cx-view-note").textContent="No se pudieron cargar los datos.";});
