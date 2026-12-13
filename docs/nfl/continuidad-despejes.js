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

function render(){const v=document.querySelector('input[name="cd-view"]:checked').value;
 const rows={pair:DATA.by_pair_prior,change:DATA.by_kicker_change,field:DATA.by_field}[v];
 bars("#cd-bars",rows,"net_proxy_mean",x=>x.toFixed(1)+" yd",r=>r.group,
  r=>"n="+num(r.n)+" · bruto "+r.gross_mean.toFixed(1)+" · inside-20 "+pct(r.inside20_pct,1));
 document.querySelector("#cd-view-note").textContent={
  pair:"Pareja nueva neto 41.7 yd; 60+ juntos 43.0 (selección: las buenas duran).",
  change:"Kicker distinto (n=173): bruto 46.9 yd, igual que con el mismo.",
  field:"En medio campo el neto es 40.7 con pareja 0–19 y con 20+: cero."}[v];}
function renderTable(rows){document.querySelector("#cd-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.punter} · ${r.kicker}</td><td class="num">${num(r.pair_punts)}</td><td class="num">${r.gross_mean.toFixed(1)}</td><td class="num">${r.net_proxy_mean.toFixed(1)}</td><td class="num">${pct(r.inside20_pct,1)}</td></tr>`).join("");}
fetch("../data/nfl_kicker_punter_punts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cd-table",DATA.leaders,renderTable,"pair_punts");
 document.querySelectorAll('input[name="cd-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cd-view-note").textContent="No se pudieron cargar los datos.";});
