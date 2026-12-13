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

function render(){const v=document.querySelector('input[name="el-view"]:checked').value;
 if(v==="bands"){bars("#el-bars",DATA.by_entropy,"xwoba",x=>x.toFixed(3),r=>r.group,
   r=>r.pitchers+" lanzadores · BIP="+num(r.bip)+" · hard "+pct(r.hard_pct,2));}
 else{bars("#el-bars",DATA.correlations,"r",x=>x.toFixed(3),r=>r.group,r=>r.pitchers+" lanzadores");}
 document.querySelector("#el-view-note").textContent={
  bands:"xwOBA por banda: 0.372 / 0.361 / 0.364 / 0.371. La U del daño.",
  corrs:"Uso vs BIP r=0.968; split-half 0.956; entropía–xwOBA 0.127."}[v];}
function renderTable(rows){document.querySelector("#el-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.bip)}</td><td class="num">${r.entropy_bip.toFixed(3)}</td><td class="num">${r.entropy_usage==null?"—":r.entropy_usage.toFixed(3)}</td><td class="num">${pct(r.top_share,2)}</td><td class="num">${r.xwoba.toFixed(3)}</td><td class="num">${pct(r.hard_pct,2)}</td></tr>`).join("");}
fetch("../data/mlb_pitcher_entropy_bip.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#el-table",DATA.pitchers,renderTable,"entropy_bip");
 document.querySelectorAll('input[name="el-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#el-view-note").textContent="No se pudieron cargar los datos.";});
