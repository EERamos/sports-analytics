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

function render(){const v=document.querySelector('input[name="vu-view"]:checked').value;
 const recta=DATA.cells.filter(r=>r.family==="Recta");
 if(v==="recta-xw"){bars("#vu-bars",recta,"xwoba",x=>x.toFixed(3),r=>r.band+" · "+r.loc,r=>"n="+num(r.n)+" · EV "+r.ev_mean);}
 else if(v==="familia"){const heart=DATA.cells.filter(r=>r.loc==="Corazón middle-middle");
  bars("#vu-bars",heart,"hr_pct",x=>pct(x,2),r=>r.family+" "+r.band,r=>"n="+num(r.n)+" · EV "+r.ev_mean+" · ángulo "+r.la_mean+"°");}
 else{bars("#vu-bars",recta,"hr_pct",x=>pct(x,2),r=>r.band+" · "+r.loc,r=>"n="+num(r.n)+" · EV "+r.ev_mean);}
 document.querySelector("#vu-view-note").textContent=v==="recta-xw"?"Corazón xwOBA 0.436 a <90 y 0.422 a 97+: la velocidad protege poco ahí.":v==="familia"?"Cambio <85 en el corazón: HR 9.58%; rompiente <85: 8.77%.":"Recta corazón HR 8.01% a <90, 5.55% a 97+. Condicional a contacto.";}
function renderTable(rows){document.querySelector("#vu-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${r.ev_mean.toFixed(1)}</td><td class="num">${pct(r.hr_pct,2)}</td><td class="num">${r.xwoba.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_speed_location.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#vu-table",DATA.cells,renderTable,"xwoba");
 document.querySelectorAll('input[name="vu-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#vu-view-note").textContent="No se pudieron cargar los datos.";});
