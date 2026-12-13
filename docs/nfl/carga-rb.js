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
 const rows=v==="acumulado"?DATA.by_cum3:v==="descanso"?DATA.rest_x_load:DATA.by_prev_touches;
 bars("#cr-bars",rows,"next_epa_per_touch",x=>(x>0?"+":"")+x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · siguientes "+r.next_touches.toFixed(1)+" touches");
 document.querySelector("#cr-view-note").textContent=v==="acumulado"?"60+ touches en 3 partidos: EPA/touch siguiente +0.018, dif. −0.009.":v==="descanso"?"Descanso corto tras 20+: +0.020 EPA/touch (n=80). Sin castigo visible.":"Tras 25+ touches: +0.012 EPA/touch y 19.9 touches siguientes.";}
function renderTable(rows){document.querySelector("#cr-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.games_after_20plus}</td><td class="num">${r.next_epa_per_touch.toFixed(3)}</td><td class="num">${r.diff_vs_season>0?"+":""}${r.diff_vs_season.toFixed(3)}</td><td class="num">${r.next_touches.toFixed(1)}</td></tr>`).join("");}
fetch("../data/nfl_rb_workload.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cr-table",DATA.players,renderTable,"diff_vs_season");
 document.querySelectorAll('input[name="cr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cr-view-note").textContent="No se pudieron cargar los datos.";});
