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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;

const VIEWS={band:"Neto de campo (yardas) por franja de yardline inicial; sub = touchback y dentro de la 20.",
 dist:"EP dejado por decisión en territorio propio según distancia por avanzar (contexto neutral).",
 yard:"EP dejado por decisión según yardline: más cerca del medio campo, más cuesta despejar."};
function render(){const v=document.querySelector('input[name="pu-view"]:checked').value;
 if(v==="band"){bars("#pu-bars",DATA.punts_by_band,"net_field",x=>x.toFixed(1),r=>r.group,
  r=>`${r.n} despejes · bruto ${r.gross} · touchback ${pct(r.touchback_pct)} · dentro 20 ${pct(r.inside20_pct)}`);}
 else{const rows=v==="dist"?DATA.decisions_by_distance:DATA.decisions_by_yardline;
  bars("#pu-bars",rows,"ep_left_per_decision",x=>x.toFixed(3),r=>r.group,
   r=>`${r.n} decisiones · va ${pct(r.go_pct)} · modelo pide ir ${pct(r.model_go_pct)}`);}
 document.querySelector("#pu-view-note").textContent=VIEWS[v];}
function renderTable(rows){document.querySelector("#pu-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.punter}</td><td class="num">${r.punts}</td>
 <td class="num">${r.gross.toFixed(1)}</td><td class="num">${r.net_field.toFixed(1)}</td>
 <td class="num">${sgn(r.net_residual_shrunk)}</td><td class="num">${pct(r.inside20_pct)}</td>
 <td class="num">${pct(r.touchback_pct)}</td></tr>`).join("");}
fetch("../data/nfl_punt_decisions.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pu-table",d.punters_min100,renderTable,"net_residual_shrunk");
 document.querySelectorAll('input[name="pu-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pu-view-note").textContent="No se pudieron cargar los datos.";});
