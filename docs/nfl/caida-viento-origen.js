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
function render(){const v=document.querySelector('input[name="cvo-view"]:checked').value;
 const cfg={wind:[DATA.by_wind,"final_resid",x=>sg(x,2)+" yd"],cells:[DATA.origin_cells,"final_resid",x=>sg(x,2)+" yd"],contrasts:[DATA.contrasts,"final_resid_windy_minus_calm",x=>sg(x,2)+" yd"],missing:[DATA.missing_wind.filter(r=>r.roof==="outdoors"||r.roof==="open"),"wind_missing_pct",x=>pct(x,1)]}[v];
 bars("#cvo-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="missing"?("n="+num(r.n)+" despejes"):v==="contrasts"?("ventoso n="+num(r.n_windy)+" · calma n="+num(r.n_calm)+" · techo n="+num(r.n_indoor)):("n="+num(r.n)+" · caída resid. "+sg(r.landing_resid,2)+" · TB resid. "+sg(r.touchback_resid_pp,2)+" pp"));
 document.querySelector("#cvo-view-note").textContent={wind:"Final residual +0.43 yd en calma a +1.44 con 15+ mph; la caída no se mueve.",cells:"Pin 15+ +3.93 yd; pin bajo techo −2.26 (control).",contrasts:"Ventoso−calma: pin +3.25 yd, medio +0.54, bombazo +0.73.",missing:"Exteriores sin viento: 2026 65.64%, 2022 45.77%."}[v];}
function renderTable(rows){document.querySelector("#cvo-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${sg(r.touchback_resid_pp,2)}</td><td class="num">${fx(r.return_mean_notb,1)}</td><td class="num">${sg(r.final_resid,2)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_wind_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cvo-view-table",DATA.cells,renderTable,"final_resid");
 document.querySelectorAll('input[name="cvo-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cvo-view-note").textContent="No se pudieron cargar los datos.";});
