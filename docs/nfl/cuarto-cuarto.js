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

function render(){const v=document.querySelector('input[name="cc-view"]:checked').value;
 let rows;
 if(v==="tiempo")rows=DATA.by_time;
 else if(v==="anos")rows=DATA.by_year.map(r=>({group:r.group+" perdiendo",...r.trailing}));
 else rows=DATA.by_diff.map(r=>({group:r.group,...r.q4,delta:r.pass_rate_delta}));
 bars("#cc-bars",rows,"pass_rate",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · EPA "+r.epa.toFixed(3)+(r.delta!=null?" · delta "+(r.delta>=0?"+":"")+(100*r.delta).toFixed(1)+" pp":""));
 document.querySelector("#cc-view-note").textContent=v==="tiempo"?"Menos de 2 min: perdiendo 83.0% pase, ganando 12.3%. El reloj escribe el guion.":v==="anos"?"Perdiendo en Q4: 72.0-74.9% pase cada temporada 2021-2026, sin deriva clara.":"Maximo perdiendo por 9-16 (78.9%); por 17+ baja a 75.1% (garbage time).";}
function renderTable(rows){document.querySelector("#cc-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.season}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.pass_rate)}</td><td class="num">${r.epa.toFixed(3)}</td><td class="num">${r.pass_oe.toFixed(2)}</td></tr>`).join("");}
fetch("../data/nfl_q4_pass.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cc-table",DATA.teams,renderTable,"pass_rate");
 document.querySelectorAll('input[name="cc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cc-view-note").textContent="No se pudieron cargar los datos.";});
