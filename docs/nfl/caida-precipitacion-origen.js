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
function render(){const v=document.querySelector('input[name="cpo-view"]:checked').value;
 const cfg={cat:[DATA.by_precip,"final_resid",x=>sg(x)+" yd"],cells:[DATA.origin_cells,"final_resid",x=>sg(x)+" yd"],contrasts:[DATA.contrasts,"final_resid_lluvia_menos_seco",x=>sg(x)+" yd"],missing:[DATA.missing_condition,"sin_condicion_pct",x=>pct(x,1)]}[v];
 bars("#cpo-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="missing"?("aire libre n="+num(r.n)):v==="contrasts"?("lluvia n="+num(r.n_lluvia)+" · nieve n="+num(r.n_nieve)+" · seco n="+num(r.n_seco)):("n="+num(r.n)+" · caída resid. "+sg(r.landing_resid)+" yd · TB resid. "+sg(r.touchback_resid_pp)+" pp"+(r.small_cell?" · celda chica":"")));
 document.querySelector("#cpo-view-note").textContent={cat:"Lluvia −0.05 yd vs seco; nieve +5.60 con n=82 (viento 12.1 mph). Texto, no sensor.",cells:"Pin con lluvia +1.98 yd final; bajo techo pin −2.26 (control).",contrasts:"Lluvia−seco: pin +0.94, medio −0.04, bombazo −0.58 yd.",missing:"Sin condición en texto: 6.82% en 2021 a 15.41% en 2026 (aire libre)."}[v];}
function renderTable(rows){document.querySelector("#cpo-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.landing_resid)}</td><td class="num">${sg(r.final_resid)}</td><td class="num">${sg(r.touchback_resid_pp)}</td><td class="num">${fx(r.gross_mean,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_precip_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cpo-view-table",DATA.origin_cells,renderTable,"final_resid");
 document.querySelectorAll('input[name="cpo-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cpo-view-note").textContent="No se pudieron cargar los datos.";});
