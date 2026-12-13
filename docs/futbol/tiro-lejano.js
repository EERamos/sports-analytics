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
function render(){const v=document.querySelector('input[name="tl-view"]:checked').value;
 const rows=v==="angulo"?DATA.by_angle:v==="cruce"?DATA.distance_x_angle:v==="patron"?DATA.long_by_pattern:DATA.by_distance;
 bars("#tl-bars",rows,"xg_per_shot",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · gol "+pct(r.goal_pct,2));
 document.querySelector("#tl-view-note").textContent=v==="angulo"?"Ángulo 35°+ 0.2456 xG; 10–20° solo 0.0416.":v==="cruce"?"18–25 yd con ángulo 20–35°: 0.0819; con 10–20°: 0.0473.":v==="patron"?"Lejos desde córner 0.0266 xG; juego regular 0.0397.":"25+ yardas 0.0220 xG; 6–12 yardas 0.1645. Denominador completo.";}
function renderTable(rows){document.querySelector("#tl-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.shots}</td><td class="num">${pct(r.long_share_pct,2)}</td><td class="num">${r.xg_per_shot.toFixed(4)}</td><td class="num">${r.long_goal_pct==null?"—":pct(r.long_goal_pct,2)}</td></tr>`).join("");}
fetch("../data/wc2022_long_shots.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#tl-table",DATA.teams,renderTable,"long_share_pct");
 document.querySelectorAll('input[name="tl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#tl-view-note").textContent="No se pudieron cargar los datos.";});
