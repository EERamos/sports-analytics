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
function render(){const v=document.querySelector('input[name="ca-view"]:checked').value;
 if(v==="cruce"){bars("#ca-bars",DATA.height_x_dest,"xg_per_cross",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · tiro "+pct(r.shot_pct));}
 else if(v==="canal"){bars("#ca-bars",DATA.by_canal,"xg_per_cross",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · gol "+pct(r.goal_pct,2));}
 else if(v==="patron"){bars("#ca-bars",DATA.by_pattern,"xg_per_cross",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · tiro "+pct(r.shot_pct));}
 else{bars("#ca-bars",DATA.by_height,"xg_per_cross",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · tiro "+pct(r.shot_pct)+" · gol "+pct(r.goal_pct,2));}
 document.querySelector("#ca-view-note").textContent=v==="cruce"?"Raso al área chica 0.0754; alto al área chica 0.0273.":v==="canal"?"Central 0.0450; primer y segundo palo ~0.022.":v==="patron"?"Juego regular 0.0388 (n=513); saque de meta 0.0556 con n=72 y selección.":"Raso 0.0581 contra alto 0.0304 xG por centro. Denominador completo.";}
function renderTable(rows){document.querySelector("#ca-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.per_match.toFixed(2)}</td><td class="num">${r.xg_per_cross.toFixed(4)}</td><td class="num">${pct(r.shot_pct)}</td><td class="num">${pct(r.goal_pct,2)}</td></tr>`).join("");}
fetch("../data/wc2022_cross_height_zone.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ca-table",DATA.teams,renderTable,"xg_per_cross");
 document.querySelectorAll('input[name="ca-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ca-view-note").textContent="No se pudieron cargar los datos.";});
