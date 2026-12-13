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

function render(){const v=document.querySelector('input[name="er-view"]:checked').value;
 const rows=v==="edades"?DATA.ages:v==="superficie"?DATA.surfaces:DATA.bands;
 bars("#er-bars",rows,"return_pts_won",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · break "+pct(r.break_pct));
 document.querySelector("#er-view-note").textContent=v==="edades"?"Pico nominal a los 29 (36.7%); a los 37 cae a 34.3% y a los 39 a 30.8% (n chico).":v==="superficie"?"Arcilla ~38% de resto en todas las edades; hierba ~34%: la superficie separa mas que la edad.":"Meseta 36.2-36.5% de los 17 a los 36; 37+ cae a 33.6% con break 16.4%.";}
function renderTable(rows){document.querySelector("#er-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${num(r.matches)}</td><td class="num">${r.best_return_age.toFixed(1)}</td><td class="num">${pct(r.best_return_pct)}</td><td class="num">${r.return_prime_25_29==null?"—":pct(r.return_prime_25_29)}</td><td class="num">${r.return_32plus==null?"—":pct(r.return_32plus)}</td></tr>`).join("");}
fetch("../data/atp_return_age.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#er-table",DATA.players,renderTable,"matches");
 document.querySelectorAll('input[name="er-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#er-view-note").textContent="No se pudieron cargar los datos.";});
