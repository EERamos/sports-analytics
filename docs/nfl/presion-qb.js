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

const VIEWS={state:"EPA por dropback según estado: limpio, golpeado sin sack, sack.",
 down:"Tasa golpe+sack por down: la obviedad del pase se paga."};
function render(){const v=document.querySelector('input[name="pq-view"]:checked').value;
 if(v==="state")bars("#pq-bars",DATA.by_state,"epa_per",x=>sgn(x,3),r=>r.group,
  r=>`${r.n} dropbacks · ${pct(r.share)} · completos ${pct(r.comp_pct)} · INT ${pct(r.int_rate,2)}`);
 else bars("#pq-bars",DATA.by_down,"hit_sack_rate",x=>pct(x),r=>r.group,
  r=>`${r.n} dropbacks · EPA limpio ${sgn(r.epa_clean,3)} · golpeado ${sgn(r.epa_hit,3)}`);
 document.querySelector("#pq-view-note").textContent=VIEWS[v];}
function renderTable(rows){document.querySelector("#pq-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.qb}</td><td class="num">${r.dropbacks}</td><td class="num">${pct(r.hit_sack_rate)}</td>
 <td class="num">${sgn(r.epa_clean,3)}</td><td class="num">${sgn(r.epa_hit,3)}</td>
 <td class="num">${sgn(r.hit_residual_shrunk,3)}</td></tr>`).join("");}
fetch("../data/nfl_qb_pressure.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pq-table",d.qbs,renderTable,"hit_residual_shrunk");
 document.querySelectorAll('input[name="pq-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pq-view-note").textContent="No se pudieron cargar los datos.";});
