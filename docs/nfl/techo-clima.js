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

function render(){const v=document.querySelector('input[name="tc-view"]:checked').value;
 const sub=r=>"n="+num(r.n)+" · "+r.total_points_mean.toFixed(1)+" pts · pase "+r.pass_epa_pp.toFixed(3)+" · total_line "+(r.total_line_mean==null?"-":r.total_line_mean.toFixed(1));
 if(v==="viento"){bars("#tc-bars",DATA.by_wind,"epa_per_play",x=>x.toFixed(3),r=>r.group,sub);}
 else if(v==="temp"){bars("#tc-bars",DATA.by_temp,"epa_per_play",x=>x.toFixed(3),r=>r.group,sub);}
 else if(v==="superficie"){bars("#tc-bars",DATA.by_surface,"epa_per_play",x=>x.toFixed(3),r=>r.group,sub);}
 else{bars("#tc-bars",DATA.by_roof,"epa_per_play",x=>x.toFixed(3),r=>r.group,sub);}
 document.querySelector("#tc-view-note").textContent=v==="viento"?"16+ mph: -0.024 EPA y pase -0.062 (64 partidos). 0-5 mph: +0.021.":v==="temp"?"33-45°F: -0.025 EPA. A ≤32°F sube a +0.014, con partidos más desparejos (selección).":v==="superficie"?"Artificial 0.012 contra grass 0.005, con total_line ya mayor: selección declarada.":"Bajo techo 0.013 EPA y 47.4 puntos; exterior 0.005 y 44.1. Selección: total_line 45.9 contra 44.0.";}
function renderTable(rows){document.querySelector("#tc-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.indoor_games}</td><td class="num">${r.indoor_epa_pp.toFixed(3)}</td><td class="num">${r.outdoor_games}</td><td class="num">${r.outdoor_epa_pp.toFixed(3)}</td><td class="num">${r.diff>=0?"+":""}${r.diff.toFixed(3)}</td></tr>`).join("");}
fetch("../data/nfl_roof_weather_epa.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#tc-table",DATA.teams,renderTable,"diff");
 document.querySelectorAll('input[name="tc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#tc-view-note").textContent="No se pudieron cargar los datos.";});
