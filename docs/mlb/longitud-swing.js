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

function render(){const v=document.querySelector('input[name="ls-view"]:checked').value;
 let rows,key,fmt;
 if(v==="estratos"){rows=[];DATA.strata.forEach(s=>{rows.push({group:s.group+" corto",...s.short});rows.push({group:s.group+" largo",...s.long});});key="ev";fmt=x=>x.toFixed(2);}
 else if(v==="xwoba"){rows=DATA.bins;key="xwoba";fmt=x=>x.toFixed(3);}
 else{rows=DATA.bins;key="ev";fmt=x=>x.toFixed(2);}
 bars("#ls-bars",rows,key,fmt,r=>r.group,r=>"n="+num(r.n)+" · xwOBA "+r.xwoba.toFixed(3)+" · HR "+pct(r.hr_rate));
 document.querySelector("#ls-view-note").textContent=v==="estratos"?"A igual bat speed (Q2-Q4) el largo pierde 1.15-1.73 mph de EV y gana HR; Q1 confunde bat speed.":v==="xwoba"?"xwOBA techo 0.388 a 7.5-8.0 ft; a 8.5-9.0 cae a 0.328 con popup 11.9%.":"EV techo 90.89 a 7.0-7.5 ft; 8.5-9.0 ft cae a 82.70 pese a mas bat speed.";}
function renderTable(rows){document.querySelector("#ls-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.batter_id}</td><td class="num">${num(r.n)}</td><td class="num">${r.swing_length.toFixed(2)}</td><td class="num">${r.bat_speed.toFixed(2)}</td><td class="num">${r.ev.toFixed(2)}</td><td class="num">${r.xwoba.toFixed(3)}</td><td class="num">${pct(r.hr_rate)}</td></tr>`).join("");}
fetch("../data/mlb_swing_length.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ls-table",DATA.batters,renderTable,"swing_length");
 document.querySelectorAll('input[name="ls-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ls-view-note").textContent="No se pudieron cargar los datos.";});
