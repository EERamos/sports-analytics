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
const fx=(v,d=3)=>v==null?"-":v.toFixed(d);
const sg=(v,d=2)=>(v>0?"+":"")+v.toFixed(d);
let DATA=null;
function render(){const v=document.querySelector('input[name="cto-view"]:checked').value;
 const cfg={cells:[DATA.cells,"final_resid",x=>sg(x,2)+" yd"],year:[DATA.by_year,"final_resid",x=>sg(x,2)+" yd"],roof:[DATA.roof_cells,"final_resid",x=>sg(x,2)+" yd"],origin:[DATA.by_origin,"final_resid",x=>sg(x,2)+" yd"]}[v];
 bars("#cto-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>"n="+num(r.n)+" · caída resid. "+sg(r.landing_resid,2)+" yd · TB resid. "+sg(r.touchback_resid_pp,2)+" pp"+(r.small_cell?" · celda chica":""));
 document.querySelector("#cto-view-note").textContent={cells:"Pin 2026 parcial +1.13 yd final residual; bombazo 2026 −0.87.",year:"Agregado 2021 +0.09 yd, 2025 +0.23, 2026 parcial −0.13.",roof:"Fuera 2025 +0.99 yd; bajo techo −1.38. Composición.",origin:"Bombazo cae −0.330 yd/año; el final sin 2026, −0.015."}[v];}
function renderTable(rows){document.querySelector("#cto-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${sg(r.final_resid,2)}</td><td class="num">${sg(r.touchback_resid_pp,2)}</td><td class="num">${fx(r.return_mean_notb,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_season_origin_trend.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cto-view-table",DATA.cells,renderTable,"final_resid");
 document.querySelectorAll('input[name="cto-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cto-view-note").textContent="No se pudieron cargar los datos.";});
