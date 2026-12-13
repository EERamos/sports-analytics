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

function render(){const v=document.querySelector('input[name="eo-view"]:checked').value;
 const cfg={league:[DATA.league,"entropy_bits",x=>x.toFixed(3)],
  cross:[DATA.by_cross,"entropy_bits",x=>x.toFixed(3)],
  delta:[DATA.by_delta,"delta_mean",x=>x.toFixed(3)]}[v];
 bars("#eo-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="delta"?("lanzadores "+r.pitchers+" · entropía 0 outs "+r.entropy_outs0.toFixed(3)+" · 2 outs "+r.entropy_outs2.toFixed(3))
   :("BIP "+num(r.bip)+" · tipos efectivos "+r.effective_types.toFixed(2)+" · top "+r.top_type+" "+pct(r.top_share,1)+" · xwOBA "+r.xwoba.toFixed(3)));
 document.querySelector("#eo-view-note").textContent={
  league:"0 outs 2.834 bits, 1 out 2.873, 2 outs 2.857 (BIP-condicional).",
  cross:"Con corredores siempre abre (2.879-2.902); el pico de 1 out es composición de bases.",
  delta:"80 de 135 lanzadores abren con 2 outs; 55 estrechan. Persistencia r=0.942."}[v];}
function renderTable(rows){document.querySelector("#eo-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.bip)}</td><td class="num">${r.entropy_outs0.toFixed(3)}</td><td class="num">${r.entropy_outs2.toFixed(3)}</td><td class="num">${r.delta_2_minus_0.toFixed(3)}</td><td class="num">${r.xwoba_outs2.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_outs.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eo-view-table",DATA.pitchers,renderTable,"delta_2_minus_0");
 document.querySelectorAll('input[name="eo-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eo-view-note").textContent="No se pudieron cargar los datos.";});
