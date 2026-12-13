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

function render(){const v=document.querySelector('input[name="zr-view"]:checked').value;
 if(v==="quintiles"){bars("#zr-bars",DATA.quintiles,"epa_per_target",x=>x.toFixed(3),r=>r.group,r=>"HHI "+r.hhi.toFixed(3)+" · top-1 "+pct(r.top1_share)+" · TD "+pct(r.td_pct));}
 else if(v==="equipos"){bars("#zr-bars",DATA.teams.slice(0,15),"hhi",x=>x.toFixed(3),r=>r.team,r=>"top-1 "+pct(r.top1_share)+" · TE "+pct(r.te_share)+" · EPA "+r.epa_per_target.toFixed(3));}
 else{bars("#zr-bars",DATA.groups,"epa_per_target",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · TD "+pct(r.td_pct)+" · recepción "+pct(r.catch_pct));}
 document.querySelector("#zr-view-note").textContent=v==="quintiles"?"HHI-EPA r=-0.005: concentrar targets es neutro en promedio (2021-2025).":v==="equipos"?"HHI agregado 2021-2026; la identidad del top-1 importa más que la cuota.":"TE +0.230 EPA/target contra WR +0.125; dentro de 10, TE +0.214 contra WR +0.060.";}
function renderTable(rows){document.querySelector("#zr-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.targets}</td><td class="num">${r.hhi.toFixed(3)}</td><td class="num">${pct(r.top1_share)}</td><td class="num">${pct(r.te_share)}</td><td class="num">${pct(r.wr_share)}</td><td class="num">${r.epa_per_target.toFixed(3)}</td><td class="num">${pct(r.td_pct)}</td></tr>`).join("");}
fetch("../data/nfl_red_zone_targets.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#zr-table",DATA.teams,renderTable,"hhi");
 document.querySelectorAll('input[name="zr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#zr-view-note").textContent="No se pudieron cargar los datos.";});
