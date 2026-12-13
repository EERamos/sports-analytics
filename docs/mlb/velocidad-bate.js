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

function render(){const v=document.querySelector('input[name="vb-view"]:checked').value;
 const rows=v==="longitud"?DATA.lengths:v==="cuadrantes"?DATA.quadrants:DATA.bins;
 bars("#vb-bars",rows,"ev",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · xwOBA "+r.xwoba.toFixed(3)+" · barrel "+pct(r.barrel_rate));
 document.querySelector("#vb-view-note").textContent=v==="longitud"?"EV techo a swing 7.0-7.5 ft (90.89); 8.0+ ft cae a 86.12.":v==="cuadrantes"?"Rapido+corto EV 92.25; rapido+largo 92.18 pero HR 8.17% contra 4.80%.":"Pendiente +0.917 mph EV por mph de bate; techo 94.39 a 80-82, 93.59 a 82+.";}
function renderTable(rows){document.querySelector("#vb-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.n)}</td><td class="num">${r.bat_speed.toFixed(2)}</td><td class="num">${r.ev.toFixed(2)}</td><td class="num">${r.transfer.toFixed(2)}</td><td class="num">${r.ev_per_bat_mph_slope.toFixed(3)}</td><td class="num">${r.xwoba.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_bat_speed_ev.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#vb-table",DATA.types,renderTable,"bat_speed");
 document.querySelectorAll('input[name="vb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#vb-view-note").textContent="No se pudieron cargar los datos.";});
