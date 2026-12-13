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
function render(){const v=document.querySelector('input[name="cso-view"]:checked').value;
 const cfg={cells:[DATA.origin_cells,"final_resid",x=>sg(x,2)+" yd"],outdoor:[DATA.outdoor_cells,"final_resid",x=>sg(x,2)+" yd"],exact:[DATA.exact_surfaces,"final_resid",x=>sg(x,2)+" yd"],missing:[DATA.missing_by_year,"sin_dato_pct",x=>pct(x,1)]}[v];
 bars("#cso-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="missing"?("sin dato "+num(r.sin_dato)+" de "+num(r.n)):("n="+num(r.n)+" · caída resid. "+sg(r.landing_resid,2)+" yd · TB resid. "+sg(r.touchback_resid_pp,2)+" pp"));
 document.querySelector("#cso-view-note").textContent={cells:"Pin artificial −1.47 yd final residual contra grass +1.00.",outdoor:"Al aire libre: pin −1.34 yd artificial−grass; medio +0.09.",exact:"a_turf +2.30 yd y astroturf −2.28: estadio/techo, no solo material.",missing:"Sin dato: 66.58% en 2026 contra 0% en 2021. No imputado."}[v];}
function renderTable(rows){document.querySelector("#cso-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${sg(r.final_resid,2)}</td><td class="num">${sg(r.touchback_resid_pp,2)}</td><td class="num">${fx(r.return_mean_notb,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_surface_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cso-view-table",DATA.origin_cells,renderTable,"final_resid");
 document.querySelectorAll('input[name="cso-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cso-view-note").textContent="No se pudieron cargar los datos.";});
