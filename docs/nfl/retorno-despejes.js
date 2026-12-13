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
let DATA=null;


function render(){const v=document.querySelector('input[name="rd-view"]:checked').value;
 const rows={pair:DATA.by_pair_prior,change:DATA.by_kicker_change,gross:DATA.by_gross,field:DATA.by_field}[v];
 bars("#rd-bars",rows,"return_yards_mean",x=>x.toFixed(2)+" yd",r=>r.group,
  r=>"n="+num(r.n)+" · intentado "+pct(r.attempted_pct,1)+" · 10+ "+pct(r.return_10plus_pct,1)+" · bruto "+r.gross_mean.toFixed(1));
 document.querySelector("#rd-view-note").textContent={
  pair:"Pareja nueva 3.87 yd de retorno (n=247); 60+ juntos 4.11 yd: la continuidad no protege el retorno.",
  change:"Kicker distinto 4.42 yd (n=173) contra 4.05 con el mismo; muestra chica, marcador de unidad.",
  gross:"El bruto manda: 50+ yd concede ~6.5–6.8 yd de retorno; <40 yd, ~0.8–0.9 yd.",
  field:"Campo propio ~5.4–5.5 yd con pareja 0–19 o 20+: plano dentro de posición."}[v];}
function renderTable(rows){document.querySelector("#rd-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.punter} · ${r.kicker}</td><td class="num">${num(r.pair_punts)}</td><td class="num">${r.return_yards_mean.toFixed(2)}</td><td class="num">${pct(r.attempted_pct,1)}</td><td class="num">${pct(r.return_10plus_pct,1)}</td><td class="num">${r.gross_mean.toFixed(1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_continuity_return.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#rd-table",DATA.leaders,renderTable,"pair_punts");
 document.querySelectorAll('input[name="rd-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#rd-view-note").textContent="No se pudieron cargar los datos.";});
