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

function render(){const v=document.querySelector('input[name="ds-view"]:checked').value;
 if(v==="conteos"){bars("#ds-bars",DATA.counts.slice(0,4),"ev",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · bat speed "+r.bat_speed.toFixed(2)+" · xwOBA "+r.xwoba.toFixed(3));}
 else if(v==="tipos"){bars("#ds-bars",DATA.types,"ev_drop",x=>x.toFixed(2),r=>r.name,r=>"EV 2 strikes "+r.ev_two.toFixed(2)+" · duro "+pct(r.hard_two));}
 else{bars("#ds-bars",DATA.groups,"ev",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · bat speed "+r.bat_speed.toFixed(2)+" · xwOBA "+r.xwoba.toFixed(3));}
 document.querySelector("#ds-view-note").textContent=v==="conteos"?"0-2 es el fondo (86.10 mph); 3-2 recupera a 89.54 mph.":v==="tipos"?"Mayor caída contra splitter (-1.62 mph); cutter casi nada (-0.09).":"EV con 2 strikes 87.62 mph, -1.15 contra menos de dos; condicional a contacto.";}
function renderTable(rows){document.querySelector("#ds-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.n_two)}</td><td class="num">${r.ev_early.toFixed(2)}</td><td class="num">${r.ev_two.toFixed(2)}</td><td class="num">${r.ev_drop.toFixed(2)}</td><td class="num">${r.bat_speed_drop.toFixed(2)}</td><td class="num">${r.xwoba_two.toFixed(3)}</td><td class="num">${pct(r.hard_two)}</td></tr>`).join("");}
fetch("../data/mlb_two_strike_ev.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ds-table",DATA.types,renderTable,"n_two");
 document.querySelectorAll('input[name="ds-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ds-view-note").textContent="No se pudieron cargar los datos.";});
