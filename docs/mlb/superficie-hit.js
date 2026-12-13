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
const num=v=>v.toLocaleString("es");

let DATA=null;
function render(){const v=document.querySelector('input[name="sh-view"]:checked').value;
 if(v==="superficie"){const row=DATA.surface.find(r=>r.ev===100);
  const rows=Object.keys(row).filter(k=>k.startsWith("la_")).map(k=>({group:k.slice(3)+"°",p:row[k]}));
  bars("#sh-bars",rows,"p",x=>pct(x),r=>"100 mph · "+r.group,r=>"P(hit) modelo");}
 else if(v==="celdas"){bars("#sh-bars",DATA.cells.slice(0,14),"hit_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct));}
 else if(v==="modelos"){bars("#sh-bars",DATA.models,"auc",x=>x.toFixed(3),r=>r.group,r=>"Brier "+r.brier.toFixed(3)+" · logloss "+r.logloss.toFixed(3));}
 else{bars("#sh-bars",DATA.calibration,"observed",x=>pct(x),r=>r.group,r=>"predicho "+pct(r.predicted)+" · n="+num(r.n));}
 document.querySelector("#sh-view-note").textContent=v==="superficie"?"A 100 mph: pico 75.4% a 15°, 47.4% a 25°, 21.9% a 40°.":v==="celdas"?"Mejor celda: EV 105+ a 20-30°, .921 de hit; EV 80-90 a 10-20°, .801.":v==="modelos"?"AUC: completo 0.824, solo ángulo 0.768, solo EV 0.678, tasa global 0.500.":"Calibración en prueba: desvío máximo 7.6 pp (decil 9).";}
function renderTable(rows){document.querySelector("#sh-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.batter}</td><td class="num">${r.n}</td>
 <td class="num">${pct(r.hit_pct)}</td><td class="num">${pct(r.pred_pct)}</td>
 <td class="num">${(100*r.resid).toFixed(1)} pp</td><td class="num">${r.ev_mean.toFixed(1)}</td></tr>`).join("");}
fetch("../data/mlb_hit_surface.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sh-table",d.batters,renderTable,"resid");
 document.querySelectorAll('input[name="sh-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sh-view-note").textContent="No se pudieron cargar los datos.";});
