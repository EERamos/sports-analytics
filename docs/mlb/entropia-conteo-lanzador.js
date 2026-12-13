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

function render(){const v=document.querySelector('input[name="ecl-view"]:checked').value;
 if(v==="league"){bars("#ecl-bars",DATA.league,"entropy_bits",x=>x.toFixed(3),r=>r.group,
   r=>"BIP="+num(r.bip)+" · xwOBA "+r.xwoba.toFixed(3)+" · FF "+pct(r.top_share,1));}
 else if(v==="delta"){bars("#ecl-bars",DATA.by_delta,"pitchers",x=>num(x),r=>r.group,
   r=>"Δ medio "+r.delta_mean.toFixed(3)+" bits · ΔxwOBA "+r.xwoba_delta.toFixed(3));}
 else{bars("#ecl-bars",DATA.correlations,"r",x=>x.toFixed(3),r=>r.group,r=>"lanzadores="+num(r.pitchers));}
 document.querySelector("#ecl-view-note").textContent={
  league:"Lanzador adelante 2.968 bits y xwOBA 0.340; bateador adelante 2.597 y 0.382.",
  delta:"101 de 135 lanzadores tienen Δ de 0.10+ bits; solo 18 estrechan adelante.",
  corr:"Persistencia entre cubetas r=0.725; Δ entropía contra Δ xwOBA r=0.067."}[v];}
function renderTable(rows){document.querySelector("#ecl-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.bip)}</td><td class="num">${r.entropy_pitcher_ahead.toFixed(3)}</td><td class="num">${r.entropy_batter_ahead.toFixed(3)}</td><td class="num">${r.delta_pitcher_batter_ahead.toFixed(3)}</td><td class="num">${r.xwoba_delta_pitcher_batter_ahead.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_pitcher_entropy_count.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ecl-table",DATA.pitchers,renderTable,"delta_pitcher_batter_ahead");
 document.querySelectorAll('input[name="ecl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ecl-view-note").textContent="No se pudieron cargar los datos.";});
