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
function render(){const v=document.querySelector('input[name="pe1-view"]:checked').value;
 if(v==="mitades"){bars("#pe1-bars",DATA.halves,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct)+" · barrel "+pct(r.barrel_pct));}
 else if(v==="orden"){bars("#pe1-bars",DATA.order_groups,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct));}
 else if(v==="vuelta"){bars("#pe1-bars",DATA.thru_order,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct));}
 else{bars("#pe1-bars",DATA.bands,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct)+" · EV95+ "+pct(r.ev95_pct));}
 document.querySelector("#pe1-view-note").textContent=v==="mitades"?"Baja de la 1ª: 0.388 xwOBA contra 0.369 de la alta.":v==="orden"?"Primer lanzamiento en la 1ª: 0.402 xwOBA y 7.2% HR; en el resto, 0.369 y 4.8%.":v==="vuelta"?"Vuelta 3 del orden: 0.376 xwOBA, parecido a la 1ª entrada (0.379) por otra vía.":"1ª entrada 0.379 xwOBA y 5.6% HR contra 0.355 y 4.3% en la 7ª-9ª.";}
function renderTable(rows){document.querySelector("#pe1-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${r.bat_bip}</td><td class="num">${r.bat_xwoba.toFixed(3)}</td><td class="num">${pct(r.bat_hr_pct)}</td><td class="num">${r.pitch_xwoba_allowed.toFixed(3)}</td><td class="num">${pct(r.pitch_hr_pct_allowed)}</td></tr>`).join("");}
fetch("../data/mlb_first_inning.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pe1-table",DATA.teams,renderTable,"bat_xwoba");
 document.querySelectorAll('input[name="pe1-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pe1-view-note").textContent="No se pudieron cargar los datos.";});
