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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;


const VIEWS={xg30:["by_state","xg_per30",x=>x.toFixed(3),"xG por 30 minutos de exposición según diferencial: partido roto (+2) arriba, −2 abajo."],
 shots30:["by_state","shots_per30",x=>x.toFixed(2),"Tiros por 30 minutos según diferencial: el −1 es el estado de más volumen."],
 quality:["by_state","xg_per_shot",x=>x.toFixed(3),"Calidad media del tiro (xG/tiro) según diferencial: liderando se elige mejor."],
 phase:["by_phase","xg_per30",x=>x.toFixed(3),"xG por 30 minutos por fase: la prórroga (0.342) no cae frente al 75–90+."]};
function render(){const v=document.querySelector('input[name="em-view"]:checked').value;
 const [src,key,fmt,note]=VIEWS[v];
 bars("#em-bars",DATA[src],key,fmt,r=>r.group,r=>`${r.shots} tiros · ${r.minutes} min-equipo · ${r.goals} goles`);
 document.querySelector("#em-view-note").textContent=note;}
function renderTable(rows){document.querySelector("#em-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.group}</td><td class="num">${r.minutes}</td>
 <td class="num">${r.shots_per30}</td><td class="num">${r.xg_per30}</td>
 <td class="num">${r.xg_per_shot}</td><td class="num">${r.goals}</td></tr>`).join("");}
fetch("../data/wc2022_game_state.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#em-table",d.by_state,renderTable,"xg_per30");
 document.querySelectorAll('input[name="em-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#em-view-note").textContent="No se pudieron cargar los datos.";});
