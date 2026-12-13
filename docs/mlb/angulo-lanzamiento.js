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
function render(){const v=document.querySelector('input[name="al-view"]:checked').value;
 if(v==="familia"){bars("#al-bars",DATA.by_family,"la_mean",x=>x.toFixed(1)+"°",r=>r.group,r=>"n="+num(r.n)+" · sweet "+pct(r.sweet_pct)+" · xwOBA "+r.xwoba.toFixed(3));}
 else if(v==="mano"){bars("#al-bars",DATA.by_stand_family,"la_mean",x=>x.toFixed(1)+"°",r=>r.group,r=>"n="+num(r.n)+" · jonrón "+pct(r.hr_rate,2));}
 else{bars("#al-bars",DATA.by_type,"la_mean",x=>x.toFixed(1)+"°",r=>r.group,r=>"n="+num(r.n)+" · sweet "+pct(r.sweet_pct)+" · jonrón "+pct(r.hr_rate,2));}
 document.querySelector("#al-view-note").textContent=v==="familia"?"Recta 14.6° y rompiente 14.5° empatan; el cambio entierra: 8.6°.":v==="mano"?"Contra rompiente el zurdo eleva más; el cambio lo entierra más a él (8.0°).":"FF eleva 20.1°; el sinker entierra a 5.5°. Misma familia, otro ángulo.";}
function renderTable(rows){document.querySelector("#al-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${r.la_mean.toFixed(1)}°</td><td class="num">${pct(r.sweet_pct)}</td><td class="num">${pct(r.gb_pct)}</td><td class="num">${pct(r.barrel_pct,2)}</td><td class="num">${r.xwoba.toFixed(3)}</td><td class="num">${pct(r.hr_rate,2)}</td></tr>`).join("");}
fetch("../data/mlb_launch_angle_pitch.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#al-table",DATA.by_type,renderTable,"la_mean");
 document.querySelectorAll('input[name="al-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#al-view-note").textContent="No se pudieron cargar los datos.";});
