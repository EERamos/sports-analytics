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

function render(){const v=document.querySelector('input[name="es-view"]:checked').value;
 if(v==="saque"){bars("#es-bars",DATA.by_band_surface,"serve_pts_won",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · ace "+pct(r.ace_pct,2));}
 else if(v==="brecha"){bars("#es-bars",DATA.by_band_surface,"gap_pp",x=>x.toFixed(1)+" pp",r=>r.group,r=>"n="+num(r.n));}
 else{bars("#es-bars",DATA.by_band_surface,"return_pts_won",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · break "+pct(r.break_pct));}
 document.querySelector("#es-view-note").textContent=v==="saque"?"Sin pico de saque: a los 33+ solo sobreviven los que sacan bien.":v==="brecha"?"Brecha máxima: hierba 33+, 32.76 pp. Supervivencia.":"Pico del resto: dura 24.0 años, arcilla 21.7 (cuadrático).";}
function renderTable(rows){document.querySelector("#es-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.surface}</td><td class="num">${r.players}</td><td class="num">${r.serve_delta_pp.toFixed(2)}</td><td class="num">${r.return_delta_pp.toFixed(2)}</td><td class="num">${r.ace_delta_pp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_age_surface_serve_return.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#es-table",DATA.within_player,renderTable,"players");
 document.querySelectorAll('input[name="es-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#es-view-note").textContent="No se pudieron cargar los datos.";});
