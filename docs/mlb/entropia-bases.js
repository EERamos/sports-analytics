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


function render(){const v=document.querySelector('input[name="eb-view"]:checked').value;
 const rows={state:DATA.by_state,league:DATA.league,delta:DATA.by_delta}[v];
 const key=v==="delta"?"pitchers":"entropy_bits";
 bars("#eb-bars",rows,key,x=>v==="delta"?num(x):x.toFixed(3)+" bits",r=>r.group,
  r=>v==="delta"?("Δ medio "+r.delta_mean.toFixed(3)+" · vacías "+r.entropy_empty.toFixed(3)+" · corredores "+r.entropy_runners.toFixed(3))
   :("BIP "+num(r.bip)+" · top "+r.top_type+" "+pct(r.top_share,1)+" · xwOBA "+r.xwoba.toFixed(3)));
 document.querySelector("#eb-view-note").textContent={
  state:"Vacías 2.822 bits; 2ª y 3ª 2.942; llenas 2.906. Con corredores la mezcla al contacto se abre.",
  league:"Posición anotadora 2.922 bits contra 2.822 con vacías; la recta (FF) baja de 30.70% a 25.75%.",
  delta:"68 lanzadores estrechan con corredores y 67 abren: sin dirección única por lanzador."}[v];}
function renderTable(rows){document.querySelector("#eb-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.bip)}</td><td class="num">${r.entropy_empty.toFixed(3)}</td><td class="num">${r.entropy_runners.toFixed(3)}</td><td class="num">${r.delta_runners_empty.toFixed(3)}</td><td class="num">${r.xwoba_risp==null?"—":r.xwoba_risp.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_base_state.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eb-table",DATA.pitchers,renderTable,"delta_runners_empty");
 document.querySelectorAll('input[name="eb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eb-view-note").textContent="No se pudieron cargar los datos.";});
