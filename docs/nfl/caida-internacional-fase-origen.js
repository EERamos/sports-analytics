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
function render(){const v=document.querySelector('input[name="cif-view"]:checked').value;
 const cfg={pools:[DATA.phase_totals,"final_resid",x=>sg(x,2)+" yd"],poolorigin:[DATA.cells,"final_resid",x=>sg(x,2)+" yd"],stadium:[DATA.fine_contrasts,"final_intl_menos_home",x=>sg(x,2)+" yd"],cells:[DATA.phase_contrasts,"final_intl_menos_home",x=>sg(x,2)+" yd"],year:[DATA.week_cells,"final_resid",x=>sg(x,2)+" yd"],designated:[DATA.did.concat([DATA.did_total]),"final_did",x=>sg(x,2)+" yd"]}[v];
 bars("#cif-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>("n="+num(r.n)+(r.games?" · "+r.games+" partidos":"")+(r.landing_resid!=null||r.landing_intl_menos_home!=null?" · caída "+sg(r.landing_resid??r.landing_intl_menos_home,2)+" yd":"")+(r.touchback_pct!=null?" · TB "+pct(r.touchback_pct,1):"")+(r.small_cell?" · celda chica":"")));
 document.querySelector("#cif-view-note").textContent={pools:"Intl temprana −2.74 (n=110), media −2.91 (n=87); tardía ausente.",poolorigin:"Fase × origen: 6 celdas intl, todas chicas (14–47).",stadium:"Ventanas finas: 1–4 −5.16, 5–6 −1.43, 7–9 −1.58, 10–12 −4.27 yd.",cells:"Intl−Home misma fase: temprana −2.68, media −2.98 yd.",year:"Semana a semana intl (1–11); celdas chicas.",designated:"DiD media−temprana: pin −10.32 (n=14/20), medio +0.90, bombazo +2.35, total −0.30 yd."}[v];}
function renderTable(rows){document.querySelector("#cif-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.final_resid,2)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${pct(r.touchback_pct,1)}</td><td class="num">${pct(r.inside10_pct,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_international_week_phase_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cif-view-table",DATA.phase_totals,renderTable,"final_resid");
 document.querySelectorAll('input[name="cif-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cif-view-note").textContent="No se pudieron cargar los datos.";});
