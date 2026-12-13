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

function render(){const v=document.querySelector('input[name="he-view"]:checked').value;
 const gaps=DATA.gaps.filter(g=>g.key==="hold_pct");
 const cfg={league:[DATA.league,"hold_pct",x=>pct(x,2)],
  gaps:[gaps,"gap_pp",x=>x.toFixed(2)+" pp"],
  surface:[DATA.by_surface,"hold_pct",x=>pct(x,2)]}[v];
 bars("#he-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="gaps"?("hold cohorte "+pct(r.cohort_value,2)+" · directa "+pct(r.direct_value,2))
   :("partidos-jugador "+num(r.player_matches||r.matches)+" · ace "+pct(r.ace_pct,2)+" · resto "+pct(r.return_won_pct,2)));
 document.querySelector("#he-view-note").textContent={
  league:"Hold: directa 80.81%, PR 79.79%, WC 77.61%, Q 77.53%, LL 75.14% (dura).",
  gaps:"Brecha de hold contra directa: LL -5.67 pp; Q -3.28; WC -3.20; PR -1.02.",
  surface:"Directa, Q y WC por superficie: la brecha de entrada no es solo de dura."}[v];}
function renderTable(rows){document.querySelector("#he-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.matches)}</td><td class="num">${pct(r.q_share,1)}</td><td class="num">${pct(r.ace_pct,2)}</td><td class="num">${pct(r.return_won_pct,2)}</td><td class="num">${pct(r.hold_pct,2)}</td></tr>`).join("");}
fetch("../data/atp_style_entry_cohorts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#he-view-table",DATA.players_q,renderTable,"return_won_pct");
 document.querySelectorAll('input[name="he-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#he-view-note").textContent="No se pudieron cargar los datos.";});
