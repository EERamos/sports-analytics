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
function render(){const v=document.querySelector('input[name="eb-view"]:checked').value;
 const rows=v==="angulo"?DATA.by_arm_angle:v==="familia-ext"?DATA.extension_x_family:v==="familia-ang"?DATA.arm_x_family:DATA.by_extension;
 bars("#eb-bars",rows,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct,2));
 document.querySelector("#eb-view-note").textContent=v==="angulo"?"Ángulo bajo y alto: xwOBA 0.358 y 0.358. Plano.":v==="familia-ext"?"Recta por extensión 0.362–0.374 sin orden. Condicional a contacto.":v==="familia-ang"?"Rompiente bajo 0.335 contra 35–50° 0.362.":"Extensión 6.5+ ft 0.361; 5.5–6.0 ft 0.360. Solo <5.5 ft daña más, con selección.";}
function renderTable(rows){document.querySelector("#eb-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.n)}</td><td class="num">${r.mean_ext_ft.toFixed(2)}</td><td class="num">${r.mean_arm_deg.toFixed(1)}</td><td class="num">${r.xwoba.toFixed(3)}</td><td class="num">${pct(r.hr_pct,2)}</td></tr>`).join("");}
fetch("../data/mlb_extension_arm_angle.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eb-table",DATA.pitchers,renderTable,"mean_ext_ft");
 document.querySelectorAll('input[name="eb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eb-view-note").textContent="No se pudieron cargar los datos.";});
