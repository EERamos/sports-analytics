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
function render(){const v=document.querySelector('input[name="cids-view"]:checked').value;
 const cfg={pools:[DATA.surface_totals,"final_resid",x=>sg(x,2)+" yd"],poolorigin:[DATA.cells,"final_resid",x=>sg(x,2)+" yd"],cells:[DATA.surface_contrasts,"final_intl_menos_home",x=>sg(x,2)+" yd"],did:[DATA.did.concat(DATA.did_total).concat(DATA.designated_did),"final_did",x=>sg(x,2)+" yd"],year:[DATA.by_year,"final_resid",x=>sg(x,2)+" yd"]}[v];
 bars("#cids-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>{const n=r.n??r.n_intl;const land=r.landing_resid??r.landing_intl_menos_home;return ("n="+num(n)+(r.games?" \u00b7 "+r.games+" partidos":"")+(land!=null?" \u00b7 ca\u00edda "+sg(land,2)+" yd":"")+(r.touchback_pct!=null?" \u00b7 TB "+pct(r.touchback_pct,1):"")+(r.small_cell?" \u00b7 celda chica":""));});
 document.querySelector("#cids-view-note").textContent={pools:"Grass intl: local +0.31 vs visitante \u22123.34 yd; sin dato \u22124.92/\u22126.80.",poolorigin:"Designado \u00d7 superficie \u00d7 origen; pin sin dato chico declarado.",cells:"Intl \u2212 Home por designado y superficie; artificial ausente.",did:"DiD visitante\u2212local: grass \u22123.65, sin dato \u22121.88 yd.",year:"Por a\u00f1o y sede (puente)."}[v];}
function renderTable(rows){document.querySelector("#cids-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.final_resid,2)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${pct(r.touchback_pct,1)}</td><td class="num">${pct(r.inside10_pct,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_international_designated_surface_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cids-view-table",DATA.surface_totals,renderTable,"final_resid");
 document.querySelectorAll('input[name="cids-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cids-view-note").textContent="No se pudieron cargar los datos.";});
