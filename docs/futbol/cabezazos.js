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

function render(){const v=document.querySelector('input[name="cb-view"]:checked').value;
 const rows=v==="tecnica"?DATA.techniques:v==="distancia"?DATA.distances:DATA.origins;
 bars("#cb-bars",rows,"xg_per_shot",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · "+r.goals+" goles · al arco "+pct(r.on_target_rate));
 document.querySelector("#cb-view-note").textContent=v==="tecnica"?"Inswinging 0.122 xG/tiro (n=25) contra outswinging 0.072 (n=45); 1 gol en cada grupo.":v==="distancia"?"Menos de 6 unidades: 0.287 xG/tiro; 11-16.5: 0.051 xG pero 8 goles.":"Centro abierto 0.106 xG y 17 goles; córner 0.089 xG y 2 goles. Altura: High 228, Low 5.";}
function renderTable(rows){document.querySelector("#cb-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n)}</td><td class="num">${r.xg_per_shot.toFixed(3)}</td><td class="num">${r.xg.toFixed(2)}</td><td class="num">${r.goals}</td><td class="num">${pct(r.on_target_rate)}</td><td class="num">${r.per_match.toFixed(2)}</td></tr>`).join("");}
fetch("../data/wc2022_headed.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cb-table",DATA.teams,renderTable,"xg_per_shot");
 document.querySelectorAll('input[name="cb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cb-view-note").textContent="No se pudieron cargar los datos.";});
