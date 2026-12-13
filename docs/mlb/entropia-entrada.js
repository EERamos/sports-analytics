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

function render(){const v=document.querySelector('input[name="ee-view"]:checked').value;
 if(v==="delta"){bars("#ee-bars",DATA.by_delta,"delta_mean",x=>(x>=0?"+":"")+x.toFixed(3),r=>r.group,
   r=>r.pitchers+" lanzadores · ΔxwOBA "+(r.xwoba_delta>=0?"+":"")+r.xwoba_delta.toFixed(3));}
 else{const rows=v==="inning"?DATA.by_inning:DATA.league;
  bars("#ee-bars",rows,"entropy_bits",x=>x.toFixed(3)+" bits",r=>r.group,
   r=>"BIP "+num(r.bip)+" · "+r.top_type+" "+pct(r.top_share,1)+" · xwOBA "+r.xwoba.toFixed(3));}
 document.querySelector("#ee-view-note").textContent={
  inning:"1ª entrada 2.773 bits (la estrecha); 9ª 2.867; sin tendencia.",
  phase:"Temprana 2.824, media 2.851, tardía 2.846 bits: fases planas.",
  delta:"Solo 14 lanzadores con Δ: ruido declarado, persistencia r=0.821."}[v];}
function renderTable(rows){document.querySelector("#ee-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.bip_1_9)}</td><td class="num">${r.entropy_early==null?"—":r.entropy_early.toFixed(3)}</td><td class="num">${r.entropy_late==null?"—":r.entropy_late.toFixed(3)}</td><td class="num">${r.delta_late_early==null?"—":(r.delta_late_early>=0?"+":"")+r.delta_late_early.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_inning.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ee-table",DATA.pitchers,renderTable,"delta_late_early");
 document.querySelectorAll('input[name="ee-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ee-view-note").textContent="No se pudieron cargar los datos.";});
