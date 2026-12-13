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
let DATA=null;

function render(){const v=document.querySelector('input[name="hc-view"]:checked').value;
 const cfg={league:[DATA.league,"hold_pct",x=>pct(x,2)],
  exact:[DATA.by_exact_draw,"hold_pct",x=>pct(x,2)],
  gaps:[DATA.gaps.filter(g=>["hold_pct","ace_pct","return_won_pct"].includes(g.key)),"gap_pp",x=>(x>0?"+":"")+x.toFixed(2)+" pp"],
  surface:[DATA.surface_gaps.filter(g=>g.key==="hold_pct"),"gap_pp",x=>(x>0?"+":"")+x.toFixed(2)+" pp"]}[v];
 bars("#hc-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="league"?("ace "+pct(r.ace_pct,2)+" · resto "+pct(r.return_won_pct,2))
   :v==="exact"?("partidos "+num(r.matches_draw)+" · ace "+pct(r.ace_pct,2))
   :v==="gaps"?(pct(r.cohort_value,2)+" vs "+pct(r.base_value,2))
   :("hold 96–128 − 24–32"));
 document.querySelector("#hc-view-note").textContent={
  league:"Hold 80.83% en 24–32; 79.53% en 96–128; 79.30% en ≤16.",
  exact:"Cuadro 128: 79.25% (4,100 partidos); cuadro 28: 82.64%; cuadro 4: 77.45%.",
  gaps:"Brechas contra 24–32: el cuadro grande resta hold y ace, suma resto.",
  surface:"Hold 96–128 − 24–32: dura −1.30 pp, hierba −1.18, tierra +0.47."}[v];}
function renderTable(rows){document.querySelector("#hc-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.label}</td><td class="num">${pct(r.ace_pct,2)}</td><td class="num">${pct(r.hold_pct,2)}</td><td class="num">${pct(r.return_won_pct,2)}</td><td class="num">${pct(r.serve_won_pct,2)}</td></tr>`).join("");}
fetch("../data/atp_style_draw_size_cohorts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hc-view-table",DATA.league,renderTable,"hold_pct");
 document.querySelectorAll('input[name="hc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hc-view-note").textContent="No se pudieron cargar los datos.";});
