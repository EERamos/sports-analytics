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
 if(v==="liga"){bars("#he-bars",DATA.league,"hold_pct",x=>pct(x,2),r=>r.group,
   r=>"ace "+pct(r.ace_pct,2)+" · resto "+pct(r.return_won_pct,2));
  document.querySelector("#he-view-note").textContent="Hold de liga en dura: 79.69% → 79.69% → 81.20%.";return;}
 const pair={larga:["2016–2019","2023–2026"],temprana:["2016–2019","2020–2022"],reciente:["2020–2022","2023–2026"]}[v];
 const rows=DATA.persistence.filter(r=>r.era_from===pair[0]&&r.era_to===pair[1]);
 bars("#he-bars",rows,"r",x=>x.toFixed(3),r=>r.metric,r=>r.players+" jugadores");
 document.querySelector("#he-view-note").textContent={
  larga:"Ace r=0.902 entre eras extremas; BP salvados r=0.406 (65 jugadores).",
  temprana:"Ace r=0.915; BP salvados r=0.475 (102 jugadores).",
  reciente:"Ace r=0.944; 2º saque ganado r=0.525 (98 jugadores)."}[v];}
function renderTable(rows){document.querySelector("#he-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.matches_early)}</td><td class="num">${num(r.matches_late)}</td><td class="num">${pct(r.ace_early,2)}</td><td class="num">${pct(r.ace_late,2)}</td><td class="num">${r.ace_gap_pp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_style_era.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#he-table",DATA.players,renderTable,"ace_gap_pp");
 document.querySelectorAll('input[name="he-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#he-view-note").textContent="No se pudieron cargar los datos.";});
