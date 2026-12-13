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

function render(){const v=document.querySelector('input[name="ha-view"]:checked').value;
 if(v==="tipos"){document.querySelector("#ha-bars-title").textContent="|HAA| medio por tipo (grados)";
  bars("#ha-bars",DATA.type_means,"abs_haa_mean",x=>x.toFixed(2)+"°",r=>r.group,r=>"n="+num(r.n)+" · velo "+r.velo_mean.toFixed(1)+" · plate_x "+r.plate_x_mean.toFixed(2));
  document.querySelector("#ha-view-note").textContent="ST 4.03° cruza más de lado; SI 0.81° y CH 0.83°, los más rectos.";return;}
 document.querySelector("#ha-bars-title").textContent="xwOBA al contacto";
 const rows={familia:DATA.by_family_quartile,lado:DATA.ff_side_x_haa,mano:DATA.by_hand}[v];
 bars("#ha-bars",rows,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · |HAA| "+r.abs_haa_mean.toFixed(2)+"° · plate_x "+r.plate_x_mean.toFixed(2));
 document.querySelector("#ha-view-note").textContent={
  familia:"Recta Q4 de lado 0.356 contra Q1 0.377; rompiente 0.332 contra 0.365; cambio al revés 0.343 contra 0.322.",
  lado:"FF al borde de lado 0.317–0.318; al centro de lado 0.403.",
  mano:"LHP contra LHB 0.346 (más blando); RHP contra LHB 0.372."}[v];}
function renderTable(rows){document.querySelector("#ha-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.bip}</td><td class="num">${r.ff_abs_haa.toFixed(2)}°</td><td class="num">${r.ff_velo.toFixed(1)}</td><td class="num">${r.xwoba.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_haa_proxy.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ha-table",DATA.pitchers_widest_ff,renderTable,"ff_abs_haa");
 document.querySelectorAll('input[name="ha-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ha-view-note").textContent="No se pudieron cargar los datos.";});
