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
function render(){const v=document.querySelector('input[name="he-view"]:checked').value;
 if(v==="persist"){bars("#he-bars",DATA.persistence,"r",x=>x.toFixed(3),r=>r.group,
  r=>r.players+" jugadores · mín "+num(r.min_pts)+" pts");}
 else{bars("#he-bars",DATA.by_surface,"hold_pct",x=>pct(x,2),r=>r.group+" · hold",
  r=>num(r.matches)+" partidos · ace "+pct(r.ace_pct,2)+" · resto "+pct(r.return_won_pct,2));}
 document.querySelector("#he-view-note").textContent=v==="persist"?
  "Ace% r=0.942 dura–arcilla; BP salvados 0.517. Sin campo de revés en 49 columnas.":
  "Hold: hierba 83.29%, dura 80.20%, arcilla 76.14%.";}
function renderTable(rows){document.querySelector("#he-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${pct(r.ace_hard,2)}</td><td class="num">${pct(r.ace_clay,2)}</td><td class="num">${r.ace_gap_pp.toFixed(2)}</td><td class="num">${r.return_gap_pp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_style_fingerprint.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#he-table",DATA.players,renderTable,"ace_gap_pp");
 document.querySelectorAll('input[name="he-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#he-view-note").textContent="No se pudieron cargar los datos.";});
