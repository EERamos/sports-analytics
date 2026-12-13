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

function render(){const v=document.querySelector('input[name="es-view"]:checked').value;
 const cfg={weekday:[DATA.by_weekday,"entropy_bits",x=>x.toFixed(3)],
  weekend:[DATA.weekend,"entropy_bits",x=>x.toFixed(3)],
  teams:[DATA.teams,"entropy_gap_bits",x=>sg(x,3)],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#es-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="corr"?("n="+r.teams+" equipos")
   :v==="teams"?("semana "+r.entropy_weekday.toFixed(3)+" · finde "+r.entropy_weekend.toFixed(3)+" · xwOBA "+sg(r.xwoba_gap,3))
   :("BIP "+num(r.bip)+" · tipo top "+r.top_type+" "+pct(r.top_share,1)+" · xwOBA "+r.xwoba.toFixed(3)));
 document.querySelector("#es-view-note").textContent={
  weekday:"Lunes 2.864 bits; jueves 2.839: rango total 0.025 bits.",
  weekend:"Finde 2.857 contra semana 2.854 bits; xwOBA 0.358 contra 0.363.",
  teams:"LAA abre +0.171 el finde; AZ cierra −0.096: calendario, no repertorio.",
  corr:"Entropía semana contra finde r=0.716 (30 equipos)."}[v];}
function renderTable(rows){document.querySelector("#es-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.weekday}</td><td class="num">${num(r.bip)}</td><td class="num">${fx(r.entropy_bits)}</td><td class="num">${sg(r.excess_vs_league_bits,3)}</td><td class="num">${fx(r.xwoba)}</td><td class="num">${pct(r.hr_share,1)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_weekday.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#es-view-table",DATA.by_weekday,renderTable,"entropy_bits");
 document.querySelectorAll('input[name="es-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#es-view-note").textContent="No se pudieron cargar los datos.";});
