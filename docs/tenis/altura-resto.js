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

function render(){const v=document.querySelector('input[name="ar-view"]:checked').value;
 const key=v==="resto"?"return_pts_won":v==="total"?"total_pts_won":"serve_pts_won";
 bars("#ar-bars",DATA.bands,key,x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · saque "+pct(r.serve_pts_won)+" · resto "+pct(r.return_pts_won));
 document.querySelector("#ar-view-note").textContent=v==="resto"?"Resto: 37.8% bajo 178 cm a 34.8% con 198+. Break 23.5% a 18.4%.":v==="total"?"Puntos totales: 49.2% bajo 178 cm a 51.0% con 198+. La altura paga en neto, poco.":"Saque: 60.4% bajo 178 cm a 67.6% con 198+. Aces 3.5% a 13.9%; hold 73.2% a 85.6%.";}
function renderTable(rows){document.querySelector("#ar-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${r.ht}</td><td class="num">${num(r.matches)}</td><td class="num">${pct(r.serve_pts_won)}</td><td class="num">${pct(r.return_pts_won)}</td><td class="num">${pct(r.total_pts_won)}</td></tr>`).join("");}
fetch("../data/atp_height_return.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ar-table",DATA.players,renderTable,"total_pts_won");
 document.querySelectorAll('input[name="ar-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ar-view-note").textContent="No se pudieron cargar los datos.";});
