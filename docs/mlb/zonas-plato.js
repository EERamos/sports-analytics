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

function render(){const v=document.querySelector('input[name="zp-view"]:checked').value;
 if(v==="grid-ev"){bars("#zp-bars",DATA.grid,"ev_mean",x=>x.toFixed(1),r=>r.group,r=>"n="+num(r.n)+" · HR "+pct(r.hr_pct,2));}
 else if(v==="zona"){bars("#zp-bars",DATA.by_zone,"hr_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · EV "+r.ev_mean);}
 else if(v==="familia"){bars("#zp-bars",DATA.by_family,"hr_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · EV "+r.ev_mean);}
 else{bars("#zp-bars",DATA.grid,"hr_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · EV "+r.ev_mean+" · ángulo "+r.la_mean+"°");}
 document.querySelector("#zp-view-note").textContent=v==="grid-ev"?"EV máxima en el corazón (93.6) y abajo-centro (93.2); arriba-adentro solo 83.0 pero eleva.":v==="zona"?"Dentro HR 5.31%; fuera-afuera 0.49%. Perseguir afuera casi nunca sale del parque.":v==="familia"?"Rompiente en zona: HR 6.04% por contacto, más que la recta (5.11%).":"Abajo-adentro HR 7.24%; abajo-afuera 1.90%. Condicional a contacto.";}
function renderTable(rows){document.querySelector("#zp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.n_in)}</td><td class="num">${pct(r.hr_in,2)}</td><td class="num">${pct(r.hr_out,2)}</td><td class="num">${r.ev_in.toFixed(1)}</td><td class="num">${r.ev_out.toFixed(1)}</td></tr>`).join("");}
fetch("../data/mlb_hr_ev_plate_zones.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#zp-table",DATA.batters,renderTable,"hr_in");
 document.querySelectorAll('input[name="zp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#zp-view-note").textContent="No se pudieron cargar los datos.";});
