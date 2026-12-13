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

function render(){const v=document.querySelector('input[name="dq-view"]:checked').value;
 if(v==="surv"){bars("#dq-bars",DATA.survival,"share_50db_y3",x=>pct(x),r=>r.group,r=>"elegibles año 3: "+r.eligible_y3);}
 else{const lab=v==="y1"?"Año 1":"Años 1–3";const rows=DATA.groups.filter(r=>r.career===lab);
  bars("#dq-bars",rows,"epa_per_db",x=>sgn(x,3),r=>r.capital,r=>r.dropbacks.toLocaleString("es")+" db · INT "+pct(r.int_pct));}
 document.querySelector("#dq-view-note").textContent=v==="13"?"Años 1–3: top-10 −0.014, 11–32 −0.021, 106+ −0.079, no drafteado −0.240.":v==="y1"?"Año 1: 11–32 +0.006 supera al top-10 (−0.056), que hereda el peor equipo.":"Año 3 con 50+ db: top-10 66.7%, 106+ 6.3%, no drafteado 0%.";}
function renderTable(rows){document.querySelector("#dq-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.rookie}</td>
 <td class="num">${r.pick??"UDFA"}</td><td class="num">${r.dropbacks.toLocaleString("es")}</td>
 <td class="num">${sgn(r.epa_per_db,3)}</td><td class="num">${pct(r.int_pct)}</td>
 <td class="num">${pct(r.sack_pct)}</td></tr>`).join("");}
fetch("../data/nfl_rookie_qb_draft.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#dq-table",d.qbs,renderTable,"epa_per_db");
 document.querySelectorAll('input[name="dq-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#dq-view-note").textContent="No se pudieron cargar los datos.";});
