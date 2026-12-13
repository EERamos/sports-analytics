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
function render(){const v=document.querySelector('input[name="ex-view"]:checked').value;
 if(v==="tipos"){bars("#ex-bars",DATA.kinds,"epa_mean",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · "+r.yards_mean.toFixed(1)+" yd/jugada");}
 else if(v==="qoff"){bars("#ex-bars",DATA.quintiles_off,"next_rate",x=>pct(x,2),r=>r.group+" ofensiva",r=>"tasa "+pct(r.rate,2)+" → siguiente");}
 else if(v==="qdef"){bars("#ex-bars",DATA.quintiles_def,"next_rate",x=>pct(x,2),r=>r.group+" defensiva",r=>"permitida "+pct(r.rate,2)+" → siguiente");}
 else{bars("#ex-bars",DATA.league_by_year,"explosive_rate",x=>pct(x,2),r=>r.group,r=>"pase "+pct(r.pass_rate,2)+" · carrera "+pct(r.run_rate,2));}
 document.querySelector("#ex-view-note").textContent=v==="tipos"?"Pase explosivo +2.094 EPA; carrera explosiva +1.116; el resto, negativo.":v==="qoff"?"Q5 ofensivo 11.89% baja a 10.69%; Q1 7.46% sube a 9.32%.":v==="qdef"?"Q1 defensivo (más permitido) 11.46% baja a 10.08%; Q5 8.05% sube a 9.06%.":"La liga vive en 9.55-9.84% (2021-2025); 2026 parcial 9.32%.";}
function renderTable(rows){document.querySelector("#ex-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.plays)}</td><td class="num">${pct(r.off_rate,2)}</td><td class="num">${pct(r.def_rate_allowed,2)}</td><td class="num">${pct(r.off_pass_rate,2)}</td><td class="num">${pct(r.off_run_rate,2)}</td><td class="num">${(100*r.net_rate>=0?"+":"")+(100*r.net_rate).toFixed(2)} pp</td></tr>`).join("");}
fetch("../data/nfl_explosive.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ex-table",DATA.teams_2026,renderTable,"off_rate");
 document.querySelectorAll('input[name="ex-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ex-view-note").textContent="No se pudieron cargar los datos.";});
