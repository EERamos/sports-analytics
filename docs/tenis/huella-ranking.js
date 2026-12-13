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

function render(){const v=document.querySelector('input[name="hr-view"]:checked').value;
 if(v==="gaps"){bars("#hr-bars",DATA.gaps,"gap_pp",x=>(x>=0?"+":"")+x.toFixed(2)+" pp",r=>r.metric,
   r=>"Top 10 "+pct(r.top10,2)+" · 101+ "+pct(r.rank101,2));}
 else if(v==="cohort"){bars("#hr-bars",DATA.league,"hold_pct",x=>pct(x,2),r=>r.group,
   r=>"partidos-lado "+num(r.matches)+" · saque "+pct(r.serve_won_pct,2)+" · resto "+pct(r.return_won_pct,2));}
 else{bars("#hr-bars",DATA.surface_gaps.filter(r=>["hold_pct","return_won_pct","ace_pct"].includes(r.key)),
   "gap_pp",x=>"+"+x.toFixed(2)+" pp",r=>r.group,r=>"Top10 − resto");}
 document.querySelector("#hr-view-note").textContent={
  gaps:"Hold +10.04 pp y BP salvados +6.16 pp: la brecha es sostener, no el ace (+2.69).",
  cohort:"Hold monótono: 86.58% Top 10 a 76.54% en 101+.",
  surface:"Brecha de hold parecida en Hard, Clay y Grass (+7.05 a +7.54 pp)."}[v];}
function renderTable(rows){document.querySelector("#hr-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.rank_median}</td><td class="num">${pct(r.return_won_pct,2)}</td><td class="num">${pct(r.serve_won_pct,2)}</td><td class="num">${pct(r.hold_pct,2)}</td></tr>`).join("");}
fetch("../data/atp_style_ranking_cohorts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hr-table",DATA.players_top10.concat(DATA.players_rest),renderTable,"return_won_pct");
 document.querySelectorAll('input[name="hr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hr-view-note").textContent="No se pudieron cargar los datos.";});
