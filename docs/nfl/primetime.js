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
 if(v==="dia"){bars("#pt-bars",DATA.by_weekday,"epa_per_play",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · margen "+r.margin_abs_mean+" · cerrado "+pct(r.close_pct,0));}
 else if(v==="grupo"){bars("#pt-bars",DATA.by_primetime.concat(DATA.by_divisional),"epa_per_play",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · margen "+r.margin_abs_mean);}
 else{bars("#pt-bars",DATA.cross,"epa_per_play",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · margen "+r.margin_abs_mean+" · |spread| "+r.abs_spread_mean);}
 document.querySelector("#pt-view-note").textContent=v==="dia"?"Jueves 0.030 EPA/jugada; lunes, la noche floja: 0.002.":v==="grupo"?"Primetime 0.018 contra 0.005; divisional 0.001 contra 0.011.":"Primetime divisional lidera (0.024); el divisional diurno cierra (-0.004).";}
function renderTable(rows){document.querySelector("#pt-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.primetime_games}</td><td class="num">${r.epa_diff>=0?"+":""}${r.epa_diff.toFixed(3)}</td><td class="num">${pct(r.win_pct)}</td></tr>`).join("");}
fetch("../data/nfl_primetime_epa.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pt-table",DATA.teams_primetime,renderTable,"epa_diff");
 document.querySelectorAll('input[name="pt-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pt-view-note").textContent="No se pudieron cargar los datos.";});
