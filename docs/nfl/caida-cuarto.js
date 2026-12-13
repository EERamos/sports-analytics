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
const fx=(v,d=3)=>v==null?"—":v.toFixed(d);
const sg=(v,d=2)=>(v>0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="cc-view"]:checked').value;
 const cfg={quarter:[DATA.by_quarter,"landing_resid",x=>sg(x,2)+" yd"],
  time:[DATA.by_time,"landing_resid",x=>sg(x,2)+" yd"],
  cross:[DATA.quarter_x_late,"landing_resid",x=>sg(x,2)+" yd"],
  halves:[DATA.half_closes,"final_resid",x=>sg(x,2)+" yd"]}[v];
 bars("#cc-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>("despejes "+num(r.n)+" · gross "+r.gross_mean.toFixed(1)+" · final resid. "+sg(r.final_resid,2)+" yd"));
 document.querySelector("#cc-view-note").textContent={
  quarter:"Caída residual Q1 −0.18, Q4 +0.13 yd; prórroga +1.72 (73 despejes).",
  time:"Gross 47.6 yd con más de 10:00; 46.7 en los últimos 2:00 del cuarto.",
  cross:"Q4 últimos 2:00: gross 44.9 yd y final residual +0.93.",
  halves:"Cierre Q2 final residual −0.13; cierre Q4 +0.93 yd."}[v];}
function renderTable(rows){document.querySelector("#cc-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${r.gross_mean.toFixed(1)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${sg(r.touchback_resid_pp,2)}</td><td class="num">${sg(r.final_resid,2)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_quarter_time.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cc-view-table",DATA.by_quarter,renderTable,"landing_resid");
 document.querySelectorAll('input[name="cc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cc-view-note").textContent="No se pudieron cargar los datos.";});
