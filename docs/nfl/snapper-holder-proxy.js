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

function render(){const v=document.querySelector('input[name="sh-view"]:checked').value;
 const rows={pair:DATA.by_pair_prior,change:DATA.by_punter_change,dist:DATA.by_distance,snaps:DATA.by_snaps_proxy}[v];
 bars("#sh-bars",rows,"fg_pct",x=>pct(x,2),r=>r.group,
  r=>"n="+num(r.n??r.fg_n)+(r.dist_mean?" · "+r.dist_mean.toFixed(1)+" yd":" · "+num(r.team_games)+" equipo-partidos"));
 document.querySelector("#sh-view-note").textContent={
  pair:"Pareja nueva 89.61% a 38.5 yd; 30+ juntos 85.39% a 40.1 yd: distancia y selección.",
  change:"Punter distinto: solo 92 FG, 92.39% contra 84.90% mismo punter. Ruido declarado.",
  dist:"Dentro de distancia, pareja 10+ contra 0-9 es plano: 95.33/96.27, 80.45/79.07, 68.22/70.16.",
  snaps:"Snaps proxy por equipo-partido: FG entre 83.83% y 85.54%, sin gradiente."}[v];}
function renderTable(rows){document.querySelector("#sh-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.kicker}</td><td class="num">${num(r.pair_fg_attempts)}</td><td class="num">${pct(r.fg_pct,2)}</td></tr>`).join("");}
fetch("../data/nfl_snapper_holder_proxy.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sh-table",DATA.leaders,renderTable,"pair_fg_attempts");
 document.querySelectorAll('input[name="sh-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sh-view-note").textContent="No se pudieron cargar los datos.";});
