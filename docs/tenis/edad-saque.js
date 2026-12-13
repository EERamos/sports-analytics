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

function render(){const v=document.querySelector('input[name="es-view"]:checked').value;
 const rows=v==="edades"?DATA.ages:v==="superficie"?DATA.surfaces:DATA.bands;
 bars("#es-bars",rows,"ace_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · hold "+pct(r.hold_pct)+" · pts saque "+pct(r.serve_pts_won));
 document.querySelector("#es-view-note").textContent=v==="edades"?"Ace% 8.28% a los 27; 13.10% a los 39 es supervivencia (n=141).":v==="superficie"?"Grass 33+ ace% 10.77%; arcilla 33+ 5.41% y hold 75.6%.":"Meseta 21-28 (~8.0% ace); 37+ 11.42% es sesgo de supervivencia.";}
function renderTable(rows){document.querySelector("#es-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${num(r.matches)}</td><td class="num">${r.best_ace_age.toFixed(1)}</td><td class="num">${pct(r.best_ace_pct,2)}</td><td class="num">${r.ace_prime_25_29==null?"—":pct(r.ace_prime_25_29,2)}</td><td class="num">${r.ace_32plus==null?"—":pct(r.ace_32plus,2)}</td></tr>`).join("");}
fetch("../data/atp_serve_age.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#es-table",DATA.players,renderTable,"matches");
 document.querySelectorAll('input[name="es-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#es-view-note").textContent="No se pudieron cargar los datos.";});
