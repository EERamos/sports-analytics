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
const sgn=(v,d=3)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;

const MAIN=["Todo · con motion","Todo · sin motion","Pase · con motion","Pase · sin motion","Carrera · con motion","Carrera · sin motion","Pase · play-action + motion","Pase · play-action sin motion","Pase · sin engaño + motion","Pase · sin engaño sin motion"];
function render(){const v=document.querySelector('input[name="mo-view"]:checked').value;
 if(v==="year"){bars("#mo-bars",DATA.by_year,"motion_share",x=>pct(x),r=>"Temporada "+r.group,r=>r.plays.toLocaleString("es")+" jugadas");}
 else{const rows=MAIN.map(g=>DATA.groups.find(r=>r.group===g));
  bars("#mo-bars",rows,"epa_adj_context",x=>sgn(x),r=>r.group,r=>r.plays.toLocaleString("es")+" jugadas · éxito "+pct(r.success_pct));}
 document.querySelector("#mo-view-note").textContent=v==="year"?"Uso de motion por temporada: de 37.6% (2022) a 58.5% (2026).":"EPA ajustado por contexto: la ventaja del motion vive en play-action.";}
function renderTable(rows){document.querySelector("#mo-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.season}</td><td class="num">${r.plays}</td>
 <td class="num">${pct(r.motion_share)}</td><td class="num">${sgn(r.epa_adj_motion)}</td>
 <td class="num">${sgn(r.epa_adj_all)}</td></tr>`).join("");}
fetch("../data/nfl_motion.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#mo-table",d.team_season,renderTable,"motion_share");
 document.querySelectorAll('input[name="mo-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#mo-view-note").textContent="No se pudieron cargar los datos.";});
