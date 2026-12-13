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
function render(){const v=document.querySelector('input[name="hm-view"]:checked').value;
 if(v==="gaps"){bars("#hm-bars",DATA.gaps,"gap_pp",x=>(x>0?"+":"")+x.toFixed(2)+" pp",r=>r.metric,
   r=>"zurdos "+pct(r.left,2)+" · diestros "+pct(r.right,2));}
 else if(v==="surf"){bars("#hm-bars",DATA.by_surface,"hold_pct",x=>pct(x,2),r=>r.group,
   r=>"n="+num(r.matches)+" · ace "+pct(r.ace_pct,2)+" · resto "+pct(r.return_won_pct,2));}
 else if(v==="surfgap"){const rows=DATA.surface_gaps.filter(r=>r.key==="ace_pct");
  bars("#hm-bars",rows,"gap_pp",x=>x.toFixed(2)+" pp",r=>r.surface+" · ace",r=>"zurdos−diestros");}
 else{bars("#hm-bars",DATA.league,"hold_pct",x=>pct(x,2),r=>r.group,
   r=>"n="+num(r.matches)+" partidos-jugador · ace "+pct(r.ace_pct,2)+" · resto "+pct(r.return_won_pct,2));}
 document.querySelector("#hm-view-note").textContent={
  gaps:"Ace −1.04 pp y 1º ganado −1.28 pp; 2º ganado +0.48 pp.",
  hold:"Hold zurdos 79.62% contra diestros 80.33% en dura.",
  surf:"Hold por superficie y mano: la brecha se mantiene chica.",
  surfgap:"Brecha ace: dura −1.04, arcilla −0.55, hierba −0.68 pp."}[v];}
function renderTable(rows){document.querySelector("#hm-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td>${r.hand==="L"?"Zurdo":"Diestro"}</td><td class="num">${num(r.matches)}</td><td class="num">${pct(r.ace_pct,2)}</td><td class="num">${pct(r.serve_won_pct,2)}</td><td class="num">${pct(r.hold_pct,2)}</td><td class="num">${pct(r.return_won_pct,2)}</td></tr>`).join("");}
fetch("../data/atp_style_handedness_cohorts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hm-table",DATA.players_left.concat(DATA.players_right),renderTable,"serve_won_pct");
 document.querySelectorAll('input[name="hm-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hm-view-note").textContent="No se pudieron cargar los datos.";});
