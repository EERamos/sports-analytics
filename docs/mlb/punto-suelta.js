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
function render(){const v=document.querySelector('input[name="ps-view"]:checked').value;
 if(v==="centroides"){bars("#ps-bars",DATA.centroid_gap_groups,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · mediana "+r.median_gap_ft+" ft");}
 else if(v==="celdas"){bars("#ps-bars",DATA.cells_most_consistent,"radial_ft",x=>x.toFixed(3)+" ft",r=>r.name+" · "+r.type,r=>"n="+num(r.n)+" · xwOBA "+r.xwoba);}
 else if(v==="lanzadores"){bars("#ps-bars",DATA.pitchers.slice(0,15),"radial_ft",x=>x.toFixed(3)+" ft",r=>r.name,r=>"n="+num(r.n)+" · xwOBA "+r.xwoba);}
 else{bars("#ps-bars",DATA.dispersion_quartiles,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · EV "+r.ev_mean+" · HR "+pct(r.hr_pct,2));}
 document.querySelector("#ps-view-note").textContent=v==="centroides"?"Cercanos 0.367 contra lejanos 0.369 xwOBA: el centroide no separa.":v==="celdas"?"Kelly CH 0.098 ft; Rogers SI 0.125 ft con xwOBA 0.288.":v==="lanzadores"?"Kelly 0.137 ft y xwOBA 0.415: consistencia no es calidad.":"Q1 0.362 contra Q4 0.366 xwOBA al contacto. Tunneling no observable.";}
function renderTable(rows){document.querySelector("#ps-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.n)}</td><td class="num">${r.radial_ft.toFixed(3)}</td><td class="num">${r.xwoba.toFixed(3)}</td><td class="num">${pct(r.hr_pct,2)}</td><td class="num">${r.ext_mean.toFixed(2)}</td></tr>`).join("");}
fetch("../data/mlb_release_consistency.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ps-table",DATA.pitchers,renderTable,"xwoba");
 document.querySelectorAll('input[name="ps-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ps-view-note").textContent="No se pudieron cargar los datos.";});
