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

const VIEWS={ratio:["obs_exp_shrunk",x=>x.toFixed(2),"HR observados/esperados por contacto (encogido, prior 20)."],
 dist:["mean_dist",x=>x.toFixed(1),"Distancia media del jonrón (ft) por parque."],
 resid:["dist_resid_ft",x=>sgn(x,1),"Residuo de distancia (ft) contra la celda EV×ángulo."],
 rate:["hr_per_100bip",x=>x.toFixed(2),"Jonrones por 100 bolas en juego, sin ajuste."]};
function render(){const v=document.querySelector('input[name="hr-view"]:checked').value;
 const [key,fmt,note]=VIEWS[v];
 const rows=DATA.parks.slice().sort((a,b)=>b[key]-a[key]);
 bars("#hr-bars",rows,key,fmt,r=>r.park,
  r=>`${r.hr} HR · esp ${r.exp_hr} · ${r.mean_dist} ft`);
 document.querySelector("#hr-view-note").textContent=note;}
function renderTable(rows){document.querySelector("#hr-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.park}</td><td class="num">${r.hr}</td>
 <td class="num">${r.exp_hr}</td><td class="num">${r.obs_exp_shrunk.toFixed(2)}</td>
 <td class="num">${r.mean_dist}</td><td class="num">${sgn(r.dist_resid_ft,1)}</td></tr>`).join("");}
fetch("../data/mlb_hr_parks.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hr-table",d.parks,renderTable,"obs_exp_shrunk");
 document.querySelectorAll('input[name="hr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hr-view-note").textContent="No se pudieron cargar los datos.";});
