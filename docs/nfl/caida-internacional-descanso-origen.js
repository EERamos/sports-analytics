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
function render(){const v=document.querySelector('input[name="cid-view"]:checked').value;
 const cfg={pools:[DATA.rest_totals,"final_resid",x=>sg(x,2)+" yd"],poolorigin:[DATA.cells,"final_resid",x=>sg(x,2)+" yd"],cells:[DATA.rest_contrasts,"final_intl_menos_home",x=>sg(x,2)+" yd"],exact:[DATA.fine_contrasts,"final_intl_menos_home",x=>sg(x,2)+" yd"],did:[DATA.did.concat(DATA.did_total),"final_did",x=>sg(x,2)+" yd"],year:[DATA.by_year,"final_resid",x=>sg(x,2)+" yd"]}[v];
 bars("#cid-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>("n="+num(r.n)+(r.games?" · "+r.games+" partidos":"")+(r.landing_resid!=null||r.landing_intl_menos_home!=null?" · caída "+sg(r.landing_resid??r.landing_intl_menos_home,2)+" yd":"")+(r.touchback_pct!=null?" · TB "+pct(r.touchback_pct,1):"")+(r.small_cell?" · celda chica":"")));
 document.querySelector("#cid-view-note").textContent={pools:"Intl 7 días −2.78 (n=180), 8 días +2.11 (n=8); corto y bye+ ausentes.",poolorigin:"Descanso × origen: 6 celdas intl chicas o ausentes.",cells:"Intl−Home mismo descanso: 7 días −2.88, 8 días +1.88 yd (n=8).",exact:"Descanso exacto: 7 días −2.88, 8 días +1.96 yd.",did:"DiD largo−normal +4.76 yd con n=8: no se interpreta.",year:"Por año y sede; celdas intl chicas."}[v];}
function renderTable(rows){document.querySelector("#cid-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.final_resid,2)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${pct(r.touchback_pct,1)}</td><td class="num">${pct(r.inside10_pct,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_international_rest_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cid-view-table",DATA.rest_totals,renderTable,"final_resid");
 document.querySelectorAll('input[name="cid-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cid-view-note").textContent="No se pudieron cargar los datos.";});
