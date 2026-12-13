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
function render(){const v=document.querySelector('input[name="wp-view"]:checked').value;
 if(v==="remontada"){bars("#wp-bars",DATA.comeback.filter(r=>r.group.startsWith("Inicio Q4")),"comeback_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · WP media "+pct(r.wp_mean));}
 else if(v==="ventanas"){bars("#wp-bars",DATA.by_window,"brier",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · Vegas Brier "+r.vegas_brier.toFixed(3));}
 else{bars("#wp-bars",DATA.q4_bins,"actual_home",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · predicha "+pct(r.pred_mean));}
 document.querySelector("#wp-view-note").textContent=v==="remontada"?"Inicio Q4 perdiendo por 1-3: remonta 37.9% (WP 38.2%). Por 22+: 1 de 146.":v==="ventanas"?"Brier cae de 0.216 en Q2 a 0.055 a 1 minuto. Vegas WP gana en las 7 ventanas.":"Extremos calibrados; en el medio la WP se pasa: 50-60% predice 55.1% y ocurre 47.8%.";}
function renderTable(rows){document.querySelector("#wp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.wp_mean)}</td><td class="num">${pct(r.comeback_pct)}</td></tr>`).join("");}
fetch("../data/nfl_wp_calibration.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#wp-table",DATA.comeback,renderTable,"comeback_pct");
 document.querySelectorAll('input[name="wp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#wp-view-note").textContent="No se pudieron cargar los datos.";});
