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
function render(){const v=document.querySelector('input[name="cb-view"]:checked').value;
 const rows=v==="estilo"?DATA.by_style_quartile:v==="superficie"?DATA.surface_x_height:v==="mano"?DATA.by_hand:DATA.by_height;
 bars("#cb-bars",rows,"conversion_pct",x=>pct(x,2),r=>r.group,r=>"BP="+num(r.break_points)+" · brecha +"+r.bp_gap_pp.toFixed(2)+" pp");
 document.querySelector("#cb-view-note").textContent=v==="estilo"?"Q4 resto al segundo convierte 41.00%; Q1 36.15%. Cuartil en muestra.":v==="superficie"?"Arcilla y bajo: 40.49%. Hierba y alto: 35.80%.":v==="mano"?"Zurdo 39.04% (brecha +2.93); diestro 38.85% (+2.54).":"Bajo 39.56% contra alto 37.77% de conversión.";}
function renderTable(rows){document.querySelector("#cb-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.break_points)}</td><td class="num">${pct(r.conversion_pct,2)}</td><td class="num">${pct(r.return_won_pct,2)}</td><td class="num">${r.bp_gap_pp>0?"+":""}${r.bp_gap_pp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_bp_conversion_style.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cb-table",DATA.players,renderTable,"bp_gap_pp");
 document.querySelectorAll('input[name="cb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cb-view-note").textContent="No se pudieron cargar los datos.";});
