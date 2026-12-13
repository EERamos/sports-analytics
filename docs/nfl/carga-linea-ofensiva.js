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
function render(){const v=document.querySelector('input[name="clo-view"]:checked').value;
 const rows={plays:DATA.by_prev_plays,sacks:DATA.by_prev_sacks,pen:DATA.by_prev_ol_penalties,cum:DATA.by_cum3,rest:DATA.rest_x_load}[v];
 bars("#clo-bars",rows,"next_sack_rate",x=>pct(x,2),r=>r.group,
  r=>"n="+num(r.n)+" · castigos OL sig. "+r.next_ol_penalties.toFixed(2));
 document.querySelector("#clo-view-note").textContent={
  plays:"Tras 75+ jugadas: 5.99% siguiente; tras <55: 6.75%. Sin castigo por volumen.",
  sacks:"Tras 5+ sacks permitidos: 7.42%; tras 0: 5.96%. El sack persiste.",
  pen:"Tras 3+ castigos OL: 1.74 siguientes; tras 0: 1.69. No persisten.",
  cum:"220+ en 3 partidos (n=38): 5.79% siguiente, el menor.",
  rest:"Descanso corto tras 70+ (n=39): 5.25%. Muestra chica."}[v];}
function renderTable(rows){document.querySelector("#clo-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.ol_penalties)}</td><td class="num">${num(r.holding)}</td><td class="num">${num(r.false_start)}</td></tr>`).join("");}
fetch("../data/nfl_oline_workload.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#clo-table",DATA.leaders,renderTable,"ol_penalties");
 document.querySelectorAll('input[name="clo-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#clo-view-note").textContent="No se pudieron cargar los datos.";});
