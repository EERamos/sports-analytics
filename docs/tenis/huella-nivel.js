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

function render(){const v=document.querySelector('input[name="hn-view"]:checked').value;
 const cfg={level:[DATA.by_level,"hold_pct",x=>pct(x,1)],
  hard:[DATA.hard_by_level,"hold_pct",x=>pct(x,1)],
  ace:[DATA.by_level,"ace_pct",x=>pct(x,1)],
  players:[DATA.players,"hold_gap_pp",x=>sg(x,1)+" pp"],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#hn-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="corr"?("n="+((r.levels??r.players))+" grupos")
   :v==="players"?("hold G "+pct(r.hold_G,1)+" · A "+pct(r.hold_A,1))
   :("partidos "+num(r.matches_real)+" · ace "+pct(r.ace_pct,1)+" · saque ganado "+pct(r.serve_won_pct,1)));
 document.querySelector("#hn-view-note").textContent={
  level:"Grand Slam y Masters empatan en hold 79.32%; Davis 77.18%; Finals 82.78%.",
  hard:"Solo dura: ATP 250/500 80.66% contra Grand Slam 79.55%.",
  ace:"Finals ace 9.59%; Olympics 6.31% (60 partidos, tierra).",
  players:"Brecha A−G: Londero +9.92 pp; hold G vs A r=0.823 (215).",
  corr:"Ace% contra hold r=0.886 entre solo 4 niveles calificados: cautela."}[v];}
function renderTable(rows){document.querySelector("#hn-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.label}</td><td class="num">${num(r.matches_real)}</td><td class="num">${pct(r.hold_pct,1)}</td><td class="num">${pct(r.ace_pct,1)}</td><td class="num">${pct(r.serve_won_pct,1)}</td><td class="num">${sg(r.hold_gap_vs_league_pp,2)}</td></tr>`).join("");}
fetch("../data/atp_style_level_cohorts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hn-view-table",DATA.by_level,renderTable,"hold_pct");
 document.querySelectorAll('input[name="hn-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hn-view-note").textContent="No se pudieron cargar los datos.";});
