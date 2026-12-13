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

function render(){const v=document.querySelector('input[name="sp-view"]:checked').value;
 if(v==="errores"){bars("#sp-bars",DATA.error_groups,"xg15_per_error",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · tiro 15 s "+pct(r.shot15_pct)+" · goles "+r.goals15);}
 else if(v==="escape"){bars("#sp-bars",DATA.teams.slice().sort((a,b)=>b.escape60_pct-a.escape60_pct),"escape60_pct",x=>pct(x),r=>r.team,r=>"escape x>=80 "+pct(r.escape80_pct)+" · errores/100 "+r.errors_per_100);}
 else{bars("#sp-bars",DATA.groups,"complete_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · bajo presión "+pct(r.up_share));}
 document.querySelector("#sp-view-note").textContent=v==="errores"?"Dispossessed deja 0.013 xG rival en 15 s; el pase fallado, 0.002.":v==="escape"?"Escape a x>=60: 75.3% de las posesiones que tocan el tercio propio.":"Bajo presión en tercio propio: 69.0% completado contra 85.7% sin presión.";}
function renderTable(rows){document.querySelector("#sp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.matches}</td><td class="num">${r.def_passes_per_match.toFixed(1)}</td><td class="num">${pct(r.complete_pct)}</td><td class="num">${pct(r.complete_up)}</td><td class="num">${r.drop_pp.toFixed(1)}</td><td class="num">${r.errors_per_100.toFixed(1)}</td><td class="num">${pct(r.escape60_pct)}</td></tr>`).join("");}
fetch("../data/wc2022_defensive_third.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sp-table",DATA.teams,renderTable,"complete_up");
 document.querySelectorAll('input[name="sp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sp-view-note").textContent="No se pudieron cargar los datos.";});
