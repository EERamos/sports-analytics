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

function render(){const v=document.querySelector('input[name="su-view"]:checked').value;
 if(v==="bat"){bars("#su-bars",DATA.by_bat_speed,"ratio",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · EV "+r.ev.toFixed(1)+" · xwOBA "+r.xwoba.toFixed(3));}
 else if(v==="pitch"){bars("#su-bars",DATA.by_pitch_speed,"squared_rate",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · ratio "+r.ratio.toFixed(3));}
 else{bars("#su-bars",DATA.bands,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · barrel "+pct(r.barrel_rate)+" · HR "+pct(r.hr_rate));}
 document.querySelector("#su-view-note").textContent=v==="bat"?"Ratio 1.322 con bat <68 mph a 1.145 con 80+, mientras el xwOBA sube de 0.267 a 0.465.":v==="pitch"?"Proxy squared-up 60.2% contra <85 mph y 62.7% contra 94+: el lanzamiento ayuda poco.":"xwOBA por ratio: 0.159 bajo 0.90 a 0.589 con 1.35+. Barrel 0.0% a 18.2%.";}
function renderTable(rows){document.querySelector("#su-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${num(r.n)}</td><td class="num">${r.ratio.toFixed(3)}</td><td class="num">${r.ev.toFixed(1)}</td><td class="num">${r.bat_speed.toFixed(1)}</td><td class="num">${r.xwoba.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_squared_up.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#su-table",DATA.batters,renderTable,"ratio");
 document.querySelectorAll('input[name="su-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#su-view-note").textContent="No se pudieron cargar los datos.";});
