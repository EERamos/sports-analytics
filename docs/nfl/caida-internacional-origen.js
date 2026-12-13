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
function render(){const v=document.querySelector('input[name="cin-view"]:checked').value;
 const cfg={cells:[DATA.cells,"final_resid",x=>sg(x,2)+" yd"],side:[DATA.by_site,"final_resid",x=>sg(x,2)+" yd"],morning:[DATA.morning_cells,"final_resid",x=>sg(x,2)+" yd"],designated:[DATA.intl_designated_cells,"final_resid",x=>sg(x,2)+" yd"],stadium:[DATA.stadium_rows,"punts",x=>num(x)],post:[DATA.post_cells,"final_resid",x=>sg(x,2)+" yd"]}[v];
 bars("#cin-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="stadium"?(r.proxy+" · "+r.neutral_games+" partidos · mañana "+r.morning_games):("n="+num(r.n)+" · caída resid. "+sg(r.landing_resid,2)+" yd · TB resid. "+sg(r.touchback_resid_pp,2)+" pp"+(r.small_cell?" · celda chica":"")));
 document.querySelector("#cin-view-note").textContent={cells:"Internacional−Home final: pin −7.45, medio −1.16, bombazo −2.67 yd.",side:"Internacional final residual −2.82 yd (n=197); doméstica −2.26 (n=11).",morning:"Mañana <13 ET: 180 despejes, 21 partidos; pin −6.80 yd residual.",designated:"Visitante designado termina mejor que local designado en los 3 orígenes.",stadium:"12 nombres de estadio neutral: 10 internacionales proxy, 2 domésticos.",post:"POST: sin internacional proxy; la neutral de Super Bowl es doméstica."}[v];}
function renderTable(rows){document.querySelector("#cin-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.final_resid,2)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${pct(r.touchback_pct,1)}</td><td class="num">${pct(r.inside10_pct,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_international_neutral_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cin-view-table",DATA.cells,renderTable,"final_resid");
 document.querySelectorAll('input[name="cin-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cin-view-note").textContent="No se pudieron cargar los datos.";});
