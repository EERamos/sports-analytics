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

function render(){const v=document.querySelector('input[name="zo-view"]:checked').value;
 const rows={zone:DATA.by_zone,third:DATA.by_third,trans:DATA.transitions}[v];
 bars("#zo-bars",rows,"xt_per_attempt",x=>x.toFixed(4),r=>r.group,
  r=>"n="+num(r.n)+" · acierto "+pct(r.complete_pct,2)+" · xG/100 "+r.xg_after_per_100.toFixed(2));
 document.querySelector("#zo-view-note").textContent={
  zone:"Canales de ataque xT 0.0054 y 0.0062; ataque central 0.0024 pero 3.91 xG/100.",
  third:"Origen ataque: 15,182 pases, xT 0.0052; medio 0.0008; defensivo 0.0007.",
  trans:"Ataque a ataque xT 0.0068; ataque a medio −0.0039 (reciclar cuesta valor)."}[v];}
function renderTable(rows){document.querySelector("#zo-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.passer}</td><td class="num">${num(r.passes)}</td><td class="num">${pct(r.att_origin_share,1)}</td><td class="num">${r.xt_per_pass.toFixed(4)}</td><td class="num">${r.xg_after_per_100.toFixed(2)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_origin_zone.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#zo-table",DATA.passers,renderTable,"xt_per_pass");
 document.querySelectorAll('input[name="zo-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#zo-view-note").textContent="No se pudieron cargar los datos.";});
