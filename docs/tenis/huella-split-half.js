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

function render(){const v=document.querySelector('input[name="hs-view"]:checked').value;
 const rows=DATA.persistence.filter(r=>r.surface===v);
 bars("#hs-bars",rows,"r",x=>x.toFixed(3),r=>r.metric,
  r=>r.players+" jugadores · mín. "+num(r.min_pts_half)+" pts/mitad");
 document.querySelector("#hs-view-note").textContent={
  Dura:"Ace r=0.957; BP salvados r=0.382 (271 jugadores).",
  Arcilla:"Ace r=0.943; BP salvados r=0.069 (222 jugadores).",
  Hierba:"Ace r=0.920; resto r=0.444 (185, mínimo menor)."}[v];}
function renderTable(rows){document.querySelector("#hs-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.matches)}</td><td class="num">${pct(r.ace_a,2)}</td><td class="num">${pct(r.ace_b,2)}</td><td class="num">${r.ace_gap_pp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_style_split_half.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hs-table",DATA.players,renderTable,"ace_gap_pp");
 document.querySelectorAll('input[name="hs-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hs-view-note").textContent="No se pudieron cargar los datos.";});
