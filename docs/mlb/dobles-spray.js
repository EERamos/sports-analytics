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
function render(){const v=document.querySelector('input[name="db-view"]:checked').value;
 if(v==="sector"){bars("#db-bars",DATA.sectors,"double_rate",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · xwOBA "+r.xwoba.toFixed(3));}
 else if(v==="ev"){bars("#db-bars",DATA.by_ev_sector,"double_rate",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n));}
 else{bars("#db-bars",DATA.fine_bands,"double_rate",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · hit "+pct(r.hit_rate));}
 document.querySelector("#db-view-note").textContent=v==="sector"?"Pull 7.22%, opuesto 6.16%, centro 4.08% de dobles por BIP.":v==="ev"?"A 95+ mph lidera el opuesto (13.41%); el centro débil casi no dobla (1.02%).":"Mapa en W: pull extremo 10.34%, centro-opuesto 2.39%.";}
function renderTable(rows){document.querySelector("#db-table tbody").innerHTML=rows.slice(0,40).map(r=>`<tr><td class="player">${r.player}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.double_rate,2)}</td><td class="num">${pct(r.xbh_rate,2)}</td><td class="num">${pct(r.pull_share)}</td></tr>`).join("");}
fetch("../data/mlb_doubles_spray.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#db-table",DATA.batters,renderTable,"double_rate");
 document.querySelectorAll('input[name="db-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#db-view-note").textContent="No se pudieron cargar los datos.";});
