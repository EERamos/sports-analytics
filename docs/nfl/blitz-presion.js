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

function render(){const v=document.querySelector('input[name="bp-view"]:checked').value;
 if(v==="rush"){bars("#bp-bars",DATA.pressure_by_rush,"pressure_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · EPA "+r.epa);}
 else if(v==="throw"){bars("#bp-bars",DATA.blitz_x_state,"throwaway_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · EPA "+r.epa);}
 else{bars("#bp-bars",DATA.blitz_x_state,"epa",x=>(x>0?"+":"")+x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · éxito "+pct(r.success_pct));}
 document.querySelector("#bp-view-note").textContent=v==="rush"?"Presión (golpe+sack): 10.92% con ≤3 rushers, 22.67% con 6+.":v==="throw"?"Golpeado: throwaway ~11.8-12.0% con o sin blitz.":"Blitz limpio +0.193/+0.190 EPA; blitz sack -1.455/-1.514. Sin man/zone observable.";}
function renderTable(rows){document.querySelector("#bp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.n_blitz_clean)}</td><td class="num">${r.epa_blitz_clean.toFixed(3)}</td><td class="num">${r.epa_blitz_pressure.toFixed(3)}</td><td class="num">${r.diff_shrunk.toFixed(3)}</td></tr>`).join("");}
fetch("../data/nfl_blitz_pressure.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#bp-table",DATA.qbs,renderTable,"epa_blitz_clean");
 document.querySelectorAll('input[name="bp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#bp-view-note").textContent="No se pudieron cargar los datos.";});
