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

function render(){const v=document.querySelector('input[name="sc-view"]:checked').value;
 const sub=r=>"n="+num(r.n)+" · ángulo "+r.pull_angle_mean.toFixed(1)+"° · opuesto "+pct(r.oppo_pct)+" · xwOBA "+r.xwoba.toFixed(3);
 if(v==="conteo"){bars("#sc-bars",DATA.by_count_group,"pull_pct",x=>pct(x),r=>r.group,sub);}
 else if(v==="cruce"){bars("#sc-bars",DATA.cross,"pull_pct",x=>pct(x),r=>r.group,sub);}
 else if(v==="angulo"){bars("#sc-bars",DATA.by_type,"pull_angle_mean",x=>x.toFixed(1)+"°",r=>r.group,sub);}
 else{bars("#sc-bars",DATA.by_type,"pull_pct",x=>pct(x),r=>r.group,sub);}
 document.querySelector("#sc-view-note").textContent=v==="conteo"?"3-0/3-1: pull 47.0%. Dos strikes: 43.4%. Condicional a contacto.":v==="cruce"?"Recta con dos strikes: pull 34.2%. Cambio con dos strikes: 54.5%.":v==="angulo"?"FF es el único ángulo medio negativo (-1.5°); splitter, +14.6°.":"Cambio 55.4% jalado contra recta 38.1%; la FF sale más al opuesto que jalada.";}
function renderTable(rows){document.querySelector("#sc-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.pull_pct)}</td><td class="num">${r.pull_angle_mean.toFixed(1)}°</td><td class="num">${pct(r.oppo_pct)}</td><td class="num">${r.xwoba.toFixed(3)}</td><td class="num">${pct(r.hr_rate,2)}</td></tr>`).join("");}
fetch("../data/mlb_spray_pitch_count.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sc-table",DATA.batters,renderTable,"pull_pct");
 document.querySelectorAll('input[name="sc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sc-view-note").textContent="No se pudieron cargar los datos.";});
