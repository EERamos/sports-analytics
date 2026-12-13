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
function render(){const v=document.querySelector('input[name="pc-view"]:checked').value;
 if(v==="fase"){bars("#pc-bars",DATA.by_stage,"cs_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · "+r.clean_sheets+" ceros · esp. "+r.exp_cs);}
 else if(v==="cs"){bars("#pc-bars",DATA.by_cs,"xga_per",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · GA/partido "+r.ga_per);}
 else{bars("#pc-bars",DATA.bands,"cs_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · "+r.clean_sheets+" ceros · esp. "+r.exp_cs);}
 document.querySelector("#pc-view-note").textContent=v==="fase"?"Grupos 35.4% de ceros; eliminatoria 18.8%, con 9 penales en 32 equipo-partidos.":v==="cs"?"El cero medio concedió 0.81 xGA; el que encajó, 1.40 xGA y 1.95 goles.":"xGA menor de 0.5: cero 53.6%. xGA de 2.0 o más: 13.6% (3 de 22).";}
function renderTable(rows){document.querySelector("#pc-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.gk}</td><td>${r.team}</td><td class="num">${r.n}</td><td class="num">${r.clean_sheets}</td><td class="num">${r.ga}</td><td class="num">${r.xga.toFixed(2)}</td><td class="num">${r.overperf>=0?"+":""}${r.overperf.toFixed(2)}</td><td class="num">${r.cs_minus_exp>=0?"+":""}${r.cs_minus_exp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/wc2022_clean_sheets.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pc-table",DATA.gks,renderTable,"overperf");
 document.querySelectorAll('input[name="pc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pc-view-note").textContent="No se pudieron cargar los datos.";});
