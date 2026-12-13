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
const fx=(v,d=3)=>v==null?"—":v.toFixed(d);
const sg=(v,d=2)=>(v>0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="co-view"]:checked').value;
 const cfg={final:[DATA.by_band,"final_mean",x=>x.toFixed(1)+" yd"],
  inside10:[DATA.by_band,"inside10_pct",x=>pct(x,1)],
  touchback:[DATA.by_band,"touchback_pct",x=>pct(x,1)],
  gross:[DATA.by_band,"gross_minus_needed10",x=>sg(x,1)+" yd"],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#co-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="corr"?("n="+r.bands+" bandas")
   :("despejes "+num(r.n)+" · gross "+r.gross_mean.toFixed(1)+" · caída mediana "+r.landing_median.toFixed(0)+" · final mediana "+r.final_median.toFixed(0)));
 document.querySelector("#co-view-note").textContent={
  final:"Final media mínima en origen 41–50 (22.3); 31–40 empeora a 26.6.",
  inside10:"Dentro de 10: 51.10% desde 41–50; 53.81% desde 31–40 (223).",
  touchback:"Touchback 25.11% desde 31–40 contra 16.95% desde 41–50.",
  gross:"Gross menos necesario para la 10: −0.7 yd en 51–60, +1.9 en 41–50, +3.8 en 31–40.",
  corr:"Origen contra dentro de 10 r=-0.984 entre 6 bandas: geometría, no mérito."}[v];}
function renderTable(rows){document.querySelector("#co-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.band}</td><td class="num">${num(r.n)}</td><td class="num">${r.gross_mean.toFixed(1)}</td><td class="num">${pct(r.inside10_pct,1)}</td><td class="num">${pct(r.touchback_pct,1)}</td><td class="num">${r.final_mean.toFixed(1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_field_position.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#co-view-table",DATA.by_band,renderTable,"final_mean");
 document.querySelectorAll('input[name="co-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#co-view-note").textContent="No se pudieron cargar los datos.";});
