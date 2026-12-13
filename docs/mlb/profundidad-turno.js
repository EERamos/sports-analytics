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
function render(){const v=document.querySelector('input[name="pt-view"]:checked').value;
 const rows={depth:DATA.by_depth,fam:DATA.by_family_depth,mano:DATA.by_stand_depth}[v];
 bars("#pt-bars",rows,"xwoba",x=>x.toFixed(3),r=>r.group,
  r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct,2)+" · EV "+r.ev_mean.toFixed(1));
 document.querySelector("#pt-view-note").textContent={
  depth:"1er pitcheo xwOBA 0.372; 4º 0.353; 7+ 0.359. Tempo no observable.",
  fam:"Rompiente 0.373 al 1º contra 0.345 al 4º–6º.",
  mano:"Zurdo al 1º: 0.380; diestro 0.365."}[v];}
function renderTable(rows){document.querySelector("#pt-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.n)}</td><td class="num">${r.xwoba_first.toFixed(3)}</td><td class="num">${r.xwoba_deep.toFixed(3)}</td><td class="num">${r.xwoba_gap.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_pa_depth.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pt-table",DATA.pitchers,renderTable,"xwoba_gap");
 document.querySelectorAll('input[name="pt-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pt-view-note").textContent="No se pudieron cargar los datos.";});
