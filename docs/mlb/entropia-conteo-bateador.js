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
function render(){const v=document.querySelector('input[name="ec-view"]:checked').value;
 if(v==="corr"){bars("#ec-bars",DATA.correlations,"r",x=>x.toFixed(3),r=>r.group,r=>r.batters+" bateadores");}
 else if(v==="delta"){bars("#ec-bars",DATA.by_delta,"delta_mean",x=>x.toFixed(3),r=>r.group,
   r=>r.batters+" bateadores · Δ xwOBA "+r.xwoba_delta.toFixed(3));}
 else{bars("#ec-bars",DATA.league,"entropy_bits",x=>x.toFixed(3),r=>r.group,
   r=>"BIP "+num(r.bip)+" · xwOBA "+r.xwoba.toFixed(3)+" · FF "+pct(r.top_share,2));}
 document.querySelector("#ec-view-note").textContent={
  league:"Adelante 2.597 bits (xwOBA 0.382); atrás 2.968 (0.340).",
  delta:"155 bateadores con Δ < −0.10 bits; solo 1 con Δ 0.10+.",
  corr:"r adelante 0.461; atrás −0.074; persistencia 0.216."}[v];}
function renderTable(rows){document.querySelector("#ec-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.bip)}</td><td class="num">${r.entropy_ahead.toFixed(3)}</td><td class="num">${r.entropy_behind.toFixed(3)}</td><td class="num">${r.delta_ahead_behind.toFixed(3)}</td><td class="num">${r.xwoba_ahead.toFixed(3)}</td><td class="num">${r.xwoba_behind.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_batter_entropy_count.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ec-table",DATA.batters,renderTable,"delta_ahead_behind");
 document.querySelectorAll('input[name="ec-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ec-view-note").textContent="No se pudieron cargar los datos.";});
