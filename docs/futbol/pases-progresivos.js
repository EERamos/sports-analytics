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
function render(){const v=document.querySelector('input[name="pp-view"]:checked').value;
 if(v==="zonas"){bars("#pp-bars",DATA.zones,"xg_after",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · gol "+pct(r.goal_pct)+" · tiro "+pct(r.shot_pct));}
 else if(v==="bandas"){bars("#pp-bars",DATA.bands,"xg_after",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · gol "+pct(r.goal_pct)+" · tiro "+pct(r.shot_pct));}
 else{bars("#pp-bars",DATA.groups,"xg_after",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · gol "+pct(r.goal_pct)+" · tiro "+pct(r.shot_pct));}
 document.querySelector("#pp-view-note").textContent=v==="zonas"?"Nacer en el último tercio: 0.041 xG; en tercio propio: 0.010.":v==="bandas"?"Avanzar 30+ no rinde más que 10-15: 0.020 contra 0.017 xG.":"Progresivo 0.018 xG tras el pase; through ball 0.154; entrar al área 0.074.";}
function renderTable(rows){document.querySelector("#pp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.matches}</td><td class="num">${r.prog_per_match.toFixed(1)}</td><td class="num">${num(r.prog_dist_per_match)}</td><td class="num">${r.line_break_per_match.toFixed(1)}</td><td class="num">${r.xg_after_prog.toFixed(3)}</td></tr>`).join("");}
fetch("../data/wc2022_progressive_passes.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pp-table",DATA.teams,renderTable,"prog_dist_per_match");
 document.querySelectorAll('input[name="pp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pp-view-note").textContent="No se pudieron cargar los datos.";});
