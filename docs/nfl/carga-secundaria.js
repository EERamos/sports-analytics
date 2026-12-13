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

function render(){const v=document.querySelector('input[name="cs-view"]:checked').value;
 const rows={prev:DATA.by_prev_credits,cum:DATA.by_cum3,pos:DATA.by_position,rest:DATA.rest_x_load}[v];
 bars("#cs-bars",rows,"next_credits",x=>x.toFixed(2),r=>r.group,
  r=>"n="+num(r.n)+" · 2+ "+pct(r.share_next_2plus,2));
 document.querySelector("#cs-view-note").textContent={
  prev:"Tras 3+: 1.64 siguientes; tras 1: 1.58. Sin castigo visible.",
  cum:"7+ en 3 partidos: 1.71 y 48.65% repite con 2+.",
  pos:"CB desvíos; FS/S intercepciones. Proxy sin targets faced.",
  rest:"Descanso corto tras 2+ (n=72): 1.64, sin castigo."}[v];}
function renderTable(rows){document.querySelector("#cs-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td>${r.position}</td><td class="num">${num(r.games_after_2plus)}</td><td class="num">${r.next_credits.toFixed(2)}</td><td class="num">${pct(r.share_next_2plus,1)}</td></tr>`).join("");}
fetch("../data/nfl_secondary_workload.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cs-table",DATA.players,renderTable,"next_credits");
 document.querySelectorAll('input[name="cs-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cs-view-note").textContent="No se pudieron cargar los datos.";});
