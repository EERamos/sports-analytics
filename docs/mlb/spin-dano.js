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

function render(){const v=document.querySelector('input[name="sd-view"]:checked').value;
 const rows=v==="tipo"?DATA.by_type_quartile:DATA.by_family_quartile;
 bars("#sd-bars",rows,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · spin "+num(r.spin_mean)+" rpm · "+r.velo_mean.toFixed(1)+" mph");
 document.querySelector("#sd-view-note").textContent=v==="tipo"?"Por tipo: FF Q1 0.386 contra Q4 0.380; SL HR% 5.29% → 4.24%.":"Recta 0.372 → 0.368; rompiente 0.355 → 0.353; cambio 0.331 → 0.338.";}
function renderTable(rows){document.querySelector("#sd-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.bip}</td><td class="num">${num(r.ff_spin)}</td><td class="num">${r.ff_velo.toFixed(1)}</td><td class="num">${r.xwoba.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_spin_damage.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sd-table",DATA.pitchers_top_spin,renderTable,"ff_spin");
 document.querySelectorAll('input[name="sd-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sd-view-note").textContent="No se pudieron cargar los datos.";});
