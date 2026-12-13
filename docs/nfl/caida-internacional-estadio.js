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
function render(){const v=document.querySelector('input[name="cie-view"]:checked').value;
 const cfg={pools:[DATA.stadium_pools,"final_intl_menos_home",x=>sg(x,2)+" yd"],poolorigin:[DATA.stadium_pool_origin_cells,"final_intl_menos_home",x=>sg(x,2)+" yd"],stadium:[DATA.stadium_cells,"final_intl_menos_home",x=>sg(x,2)+" yd"],cells:[DATA.cells,"final_resid",x=>sg(x,2)+" yd"],year:[DATA.year_trend,"final_intl_menos_home",x=>sg(x,2)+" yd"],designated:[DATA.intl_designated_cells,"final_resid",x=>sg(x,2)+" yd"]}[v];
 bars("#cie-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>("n="+num(r.n)+(r.games?" · "+r.games+" partidos":"")+" · caída "+sg(r.landing_intl_menos_home??r.landing_resid,2)+" yd"+(r.touchback_pct!=null?" · TB "+pct(r.touchback_pct,1):"")+(r.small_cell?" · celda chica":"")));
 document.querySelector("#cie-view-note").textContent={pools:"Tottenham −2.07 (n=87), Wembley −4.05, Frankfurt −0.77, resto −4.09 yd.",poolorigin:"Pool × origen: 12 celdas, todas chicas; pin Frankfurt n=3.",stadium:"Cada estadio intl: de Croke Park +8.15 (n=6) a Allianz Arena −14.32 (n=7).",cells:"Total intl−Home: pin −7.45 (n=34), medio −1.16, bombazo −2.67 yd.",year:"Puente 322: pendiente ponderada +0.003 yd/año.",designated:"Local/visitante designado dentro del internacional total."}[v];}
function renderTable(rows){document.querySelector("#cie-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.final_intl_menos_home,2)}</td><td class="num">${sg(r.landing_intl_menos_home,2)}</td><td class="num">${pct(r.touchback_pct,1)}</td><td class="num">${pct(r.inside10_pct,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_international_stadium_pool_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cie-view-table",DATA.stadium_pools,renderTable,"final_intl_menos_home");
 document.querySelectorAll('input[name="cie-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cie-view-note").textContent="No se pudieron cargar los datos.";});
