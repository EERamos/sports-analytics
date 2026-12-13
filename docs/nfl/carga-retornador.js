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
function render(){const v=document.querySelector('input[name="cr-view"]:checked').value;
 const rows={returns:DATA.by_prev_returns,type:DATA.by_type_load,yards:DATA.by_prev_yards,cum:DATA.by_cum3}[v];
 bars("#cr-bars",rows,"next_yards_per_return",x=>x.toFixed(2),r=>r.group,
  r=>"n="+num(r.n)+" · siguientes "+r.next_returns.toFixed(2)+" · largo 30+ "+pct(r.next_long_pct,1));
 document.querySelector("#cr-view-note").textContent={
  returns:"Tras 4+: 13.52 yd contra 16.96 tras 1 (mezcla de tipos).",
  type:"Dentro de tipo no hay caída: punt 7.46→7.81, kickoff 23.31→23.79.",
  yards:"Tras 100+ yd previas: 18.98 yd siguientes; tras <20: 8.85.",
  cum:"Acumulado 8+ en 3 partidos: 12.92 yd (composición)."}[v];}
function renderTable(rows){document.querySelector("#cr-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.games)}</td><td class="num">${num(r.returns)}</td><td class="num">${r.per_game.toFixed(2)}</td><td class="num">${r.yards_per_return.toFixed(2)}</td><td class="num">${num(r.td)}</td></tr>`).join("");}
fetch("../data/nfl_returner_workload.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cr-table",DATA.leaders,renderTable,"per_game");
 document.querySelectorAll('input[name="cr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cr-view-note").textContent="No se pudieron cargar los datos.";});
