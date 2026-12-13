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
 if(v==="corr"){bars("#ha-bars",DATA.correlations,"r",x=>x.toFixed(3),r=>r.group,r=>r.players+" jugadores");}
 else if(v==="surf"){bars("#ha-bars",DATA.by_surface,"hold_pct",x=>pct(x,2),r=>r.group,
   r=>"n="+num(r.matches)+" · ace "+pct(r.ace_pct,2)+" · resto "+pct(r.return_won_pct,2));}
 else{bars("#ha-bars",DATA.league,v==="ace"?"ace_pct":"hold_pct",x=>pct(x,2),r=>r.group,
   r=>"n="+num(r.matches)+" partidos · ace "+pct(r.ace_pct,2)+" · resto "+pct(r.return_won_pct,2));}
 document.querySelector("#ha-view-note").textContent={
  hold:"Hold 74.55% (<180) → 85.07% (196+), escalera limpia.",
  ace:"Ace 4.58% (<180) → 13.94% (196+).",
  corr:"Altura-ace r=0.697; altura-resto r=-0.323 (315 jugadores).",
  surf:"Hold por superficie y cohorte: la escalera se repite."}[v];}
function renderTable(rows){document.querySelector("#ha-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.height_cm.toFixed(0)}</td><td class="num">${num(r.matches)}</td><td class="num">${pct(r.ace_pct,2)}</td><td class="num">${pct(r.hold_pct,2)}</td><td class="num">${pct(r.return_won_pct,2)}</td></tr>`).join("");}
fetch("../data/atp_style_height_cohorts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ha-table",DATA.players,renderTable,"height_cm");
 document.querySelectorAll('input[name="ha-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ha-view-note").textContent="No se pudieron cargar los datos.";});
