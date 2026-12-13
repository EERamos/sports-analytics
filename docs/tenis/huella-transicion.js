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

function render(){const v=document.querySelector('input[name="ht-view"]:checked').value;
 const rows={within:DATA.within_surface,gap:DATA.gap_persistence,league:DATA.league}[v];
 const key=v==="league"?"ace_pct":"r";
 bars("#ht-bars",rows,key,x=>v==="league"?pct(x,2):x.toFixed(3),r=>r.group,
  r=>v==="league"?"jugador-año="+num(r.player_years)+" · hold "+pct(r.hold_pct,2)
    :"pares="+num(r.pairs)+(r.mean_abs_change_pp!=null?" · |Δ| "+r.mean_abs_change_pp.toFixed(2)+" pp":" · brecha "+r.gap_mean_pp.toFixed(2)+" pp"));
 document.querySelector("#ht-view-note").textContent={
  within:"Ace año a año: Hard r=0.887, Clay 0.838, Grass 0.829.",
  gap:"Brecha Hard-Clay de ace: +2.57 pp de media, persistencia r=0.368.",
  league:"Ace medio jugador-año: Grass 10.34%, Hard 8.62%, Clay 5.58%."}[v];}
function renderTable(rows){document.querySelector("#ht-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.year} a ${r.next_year}</td><td class="num">${r.ace_gap_pp.toFixed(2)}</td><td class="num">${r.ace_gap_next_pp.toFixed(2)}</td><td class="num">${r.ace_gap_change_pp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_style_surface_transition.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ht-table",DATA.examples,renderTable,"ace_gap_change_pp");
 document.querySelectorAll('input[name="ht-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ht-view-note").textContent="No se pudieron cargar los datos.";});
