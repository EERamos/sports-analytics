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


function render(){const v=document.querySelector('input[name="hs-view"]:checked').value;
 const rows={league:DATA.league,gaps:DATA.gaps,surface:DATA.by_surface}[v];
 const key=v==="gaps"?"gap_pp":"hold_pct";
 bars("#hs-bars",rows,key,x=>v==="gaps"?x.toFixed(2)+" pp":pct(x,2),r=>r.group,
  r=>v==="gaps"?("1–4 "+pct(r.seed14,2)+" · sin siembra "+pct(r.unseeded,2))
   :("partidos-jugador "+num(r.matches)+" · ace "+pct(r.ace_pct,2)+" · resto "+pct(r.return_won_pct,2)));
 document.querySelector("#hs-view-note").textContent={
  league:"Hold 86.31% (1–4) contra 78.17% sin siembra; no todo es monótono: ace 9–16 (10.05%) supera a 5–8 (9.79%).",
  gaps:"La brecha mayor es hold (+8.14 pp) y BP salvados (+5.22 pp); doble falta −0.39 pp.",
  surface:"En hierba el hold 1–4 llega a 88.85% contra 81.32% sin siembra; en tierra 80.81% contra 74.45%."}[v];}
function renderTable(rows){document.querySelector("#hs-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.matches)}</td><td class="num">${pct(r.seeded_share,1)}</td><td class="num">${r.seed_median==null?"—":r.seed_median}</td><td class="num">${pct(r.hold_pct,2)}</td><td class="num">${pct(r.return_won_pct,2)}</td></tr>`).join("");}
fetch("../data/atp_style_seed_cohorts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hs-table",DATA.players_seeded,renderTable,"return_won_pct");
 document.querySelectorAll('input[name="hs-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hs-view-note").textContent="No se pudieron cargar los datos.";});
