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

function render(){const v=document.querySelector('input[name="md-view"]:checked').value;
 const rows=v==="tipo"?DATA.by_type_quartile:DATA.by_family_quartile;
 bars("#md-bars",rows,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · mov "+r.movement_mean.toFixed(1)+" pies · "+r.velo_mean.toFixed(1)+" mph");
 document.querySelector("#md-view-note").textContent=v==="tipo"?"ST Q1 0.367 contra Q4 0.325; FF HR% 4.29% → 6.16%.":"Rompiente 0.366 → 0.339; recta 0.372 → 0.367; cambio 0.346 → 0.327.";}
function renderTable(rows){document.querySelector("#md-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.bip}</td><td class="num">${r.ff_movement.toFixed(1)}</td><td class="num">${r.ff_velo.toFixed(1)}</td><td class="num">${r.xwoba.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_movement.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#md-table",DATA.pitchers_top_movement,renderTable,"ff_movement");
 document.querySelectorAll('input[name="md-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#md-view-note").textContent="No se pudieron cargar los datos.";});
