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
function render(){const v=document.querySelector('input[name="cg-view"]:checked').value;
 const rows={prev:DATA.by_prev_st,cum:DATA.by_cum3,type:DATA.by_type,rest:DATA.rest_x_load}[v];
 bars("#cg-bars",rows,"next_st_tackles",x=>x.toFixed(2),r=>r.group,
  r=>"n="+num(r.n)+" · repite 2+ "+pct(r.next_repeat_2plus_pct,2)+" · totales "+r.next_total_tackles.toFixed(2));
 document.querySelector("#cg-view-note").textContent={
  prev:"Tras 3+ ST: 1.35 siguientes, repite 2+ el 26.85%.",
  cum:"Acumulado 5+ en 3: 1.37 y 28.80% de repetición 2+.",
  type:"Ambos tipos previos: 1.32 siguientes, cuota ST 85.59%.",
  rest:"Descanso corto tras 2+ (n=90): 1.27 contra 1.34 normal."}[v];}
function renderTable(rows){document.querySelector("#cg-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.st_games)}</td><td class="num">${num(r.st_tackles)}</td><td class="num">${r.per_st_game.toFixed(2)}</td><td class="num">${pct(r.solo_share,2)}</td><td class="num">${pct(r.st_share_all_tackles,2)}</td></tr>`).join("");}
fetch("../data/nfl_gunner_workload.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cg-table",DATA.leaders,renderTable,"st_tackles");
 document.querySelectorAll('input[name="cg-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cg-view-note").textContent="No se pudieron cargar los datos.";});
