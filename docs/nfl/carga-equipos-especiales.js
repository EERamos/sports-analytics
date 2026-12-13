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

function render(){const v=document.querySelector('input[name="ce-view"]:checked').value;
 if(v==="punts"){bars("#ce-bars",DATA.by_prev_punts,"next_punt_dist",x=>x.toFixed(1)+" yd",r=>r.group,
   r=>"n="+num(r.n)+" · inside-20 "+pct(r.next_inside20_pct,2)+" · TB "+pct(r.next_tb_pct,2));}
 else{const rows=v==="kicks"?DATA.by_prev_kicks:DATA.rest_x_load;
  bars("#ce-bars",rows,"next_fg_pct",x=>pct(x,2),r=>r.group,
   r=>"n="+num(r.n)+" · dist "+r.next_fg_dist.toFixed(1)+" yd · XP "+pct(r.next_xp_pct,2));}
 document.querySelector("#ce-view-note").textContent={
  kicks:"Tras 12+ patadas FG siguiente 84.96%; tras <6, 86.06%.",
  punts:"Tras 8+ despejes: 47.8 yd, inside-20 35.20%, TB 9.63%.",
  rest:"Descanso corto tras 9+: FG 80.49% (n=126, dist 41.0 yd)."}[v];}
function renderTable(rows){document.querySelector("#ce-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.games)}</td><td class="num">${num(r.total)}</td><td class="num">${r.per_game.toFixed(2)}</td><td class="num">${pct(r.rate,2)}</td><td class="num">${r.dist_mean.toFixed(1)}</td></tr>`).join("");}
fetch("../data/nfl_special_teams_workload.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ce-table",DATA.kicker_leaders,renderTable,"per_game");
 document.querySelectorAll('input[name="ce-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ce-view-note").textContent="No se pudieron cargar los datos.";});
