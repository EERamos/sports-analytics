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
function render(){const v=document.querySelector('input[name="cto-view"]:checked').value;
 const cfg={temp:[DATA.by_temp,"final_resid",x=>sg(x,2)+" yd"],cells:[DATA.origin_cells,"final_resid",x=>sg(x,2)+" yd"],contrasts:[DATA.contrasts,"final_resid_cold_minus_warm",x=>sg(x,2)+" yd"],missing:[DATA.missing_temp.filter(r=>r.roof==="outdoors"||r.roof==="open"),"temp_missing_pct",x=>pct(x,1)]}[v];
 bars("#cto-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="missing"?("n="+num(r.n)+" despejes"):v==="contrasts"?("frío n="+num(r.n_cold)+" · calor n="+num(r.n_warm)+" · techo n="+num(r.n_indoor)):("n="+num(r.n)+" · caída resid. "+sg(r.landing_resid,2)+" · TB resid. "+sg(r.touchback_resid_pp,2)+" pp"));
 document.querySelector("#cto-view-note").textContent={temp:"Final residual +1.76 yd con ≤32 °F contra +0.17 con 70+.",cells:"Bombazo frío +3.12 yd; pin bajo techo −2.26 (control).",contrasts:"Frío−calor: bombazo +3.59 yd, medio +1.29, pin −2.45.",missing:"Exteriores sin temperatura: 2026 65.64%, 2022 45.77%."}[v];}
function renderTable(rows){document.querySelector("#cto-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${sg(r.touchback_resid_pp,2)}</td><td class="num">${fx(r.return_mean_notb,1)}</td><td class="num">${sg(r.final_resid,2)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_temp_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cto-view-table",DATA.origin_cells,renderTable,"final_resid");
 document.querySelectorAll('input[name="cto-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cto-view-note").textContent="No se pudieron cargar los datos.";});
