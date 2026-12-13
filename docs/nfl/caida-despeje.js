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

function render(){const v=document.querySelector('input[name="cd-view"]:checked').value;
 const cfg={landing:[DATA.by_landing,"final_yardline100_mean",x=>x.toFixed(1)],
  origin:[DATA.by_origin,"final_yardline100_mean",x=>x.toFixed(1)],
  year:[DATA.by_year,"final_yardline100_mean",x=>x.toFixed(1)]}[v];
 bars("#cd-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>("n="+num(r.n)+" · fair catch "+pct(r.fair_catch_pct,1)+" · retorno "+r.return_yards_mean.toFixed(2)+" yd · TB "+pct(r.touchback_pct,1)));
 document.querySelector("#cd-view-note").textContent={
  landing:"Caída 1-5: posición final 6.5. Endzone: 79.3 (TB 98.98%). Sin hang time en 372 columnas.",
  origin:"Misma caída, distinto origen: caída 11-20 desde medio campo deja 15.8; desde campo propio, 22.3.",
  year:"Posición final por año entre 28.1 y 29.1: estable; el bruto sube de 45.9 a 47.7."}[v];}
function renderTable(rows){document.querySelector("#cd-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.punter}</td><td class="num">${num(r.punts)}</td><td class="num">${r.landing_mean.toFixed(1)}</td><td class="num">${pct(r.inside20_pct,1)}</td><td class="num">${pct(r.touchback_pct,1)}</td><td class="num">${r.final_yardline100_mean.toFixed(1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_proxy.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cd-view-table",DATA.punters,renderTable,"inside20_pct");
 document.querySelectorAll('input[name="cd-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cd-view-note").textContent="No se pudieron cargar los datos.";});
