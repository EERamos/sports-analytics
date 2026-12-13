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
 if(v==="league"){bars("#he-bars",DATA.league,"hold_pct",x=>pct(x,2),r=>r.group,
   r=>"n="+num(r.matches)+" partidos · ace "+pct(r.ace_pct,2)+" · resto "+pct(r.return_won_pct,2));}
 else if(v==="gaps"){const rows=DATA.gaps.filter(r=>r.cohort==="33+");
  bars("#he-bars",rows,"gap_pp",x=>(x>0?"+":"")+x.toFixed(2)+" pp",r=>r.metric,r=>"33+ contra 21–24");}
 else{const rows=DATA.persistence.filter(r=>r.key==="ace_pct");
  bars("#he-bars",rows,"r",x=>x.toFixed(3),r=>r.group,r=>r.players+" jugadores");}
 document.querySelector("#he-view-note").textContent={
  league:"Hold: <21 79.47%; 21–24 80.53%; 33+ 80.62%.",
  gaps:"33+ vs 21–24: ace +0.28 pp, resto −0.47 pp, 1º dentro −1.15 pp.",
  persist:"Ace entre cohortes adyacentes: r=0.903 a 0.948."}[v];}
function renderTable(rows){document.querySelector("#he-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.matches_young)}</td><td class="num">${num(r.matches_old)}</td><td class="num">${r.ace_gap_pp.toFixed(2)}</td><td class="num">${r.return_gap_pp.toFixed(2)}</td><td class="num">${r.hold_gap_pp.toFixed(2)}</td></tr>`).join("");}
fetch("../data/atp_style_age_cohorts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#he-table",DATA.players,renderTable,"return_gap_pp");
 document.querySelectorAll('input[name="he-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#he-view-note").textContent="No se pudieron cargar los datos.";});
