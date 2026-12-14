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
const fx=(v,d=3)=>v==null?"-":v.toFixed(d);
const sg=(v,d=2)=>(v>0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="hm-view"]:checked').value;
 const cfg={month:[DATA.by_month,"hold_pct",x=>pct(x,1)],
  hard:[DATA.hard_by_month,"hold_pct",x=>pct(x,1)],
  players:[DATA.players.slice(0,12).concat(DATA.players.slice(-8)),"hold_gap_pp",x=>sg(x,1)+" pp"],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#hm-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="corr"?("n="+(r.months||r.players))
   :v==="players"?("hold ene-jun "+pct(r.hold_ene_jun,1)+" · jul-dic "+pct(r.hold_jul_dic,1))
   :("partidos "+num(r.matches_real)+" · ace "+pct(r.ace_pct,1)+(r.surface_mix?" · "+Object.entries(r.surface_mix).map(([k,val])=>k+" "+pct(val,0)).join(" / "):"")));
 document.querySelector("#hm-view-note").textContent={
  month:"Junio hold 83.66% (hierba); abril 75.82% (tierra). Mes de inicio declarado.",
  hard:"Solo dura: noviembre 82.33%; agosto 78.96%; marzo 79.12%.",
  players:"Brecha de hold jul-dic menos ene-jun; extremos entre 182 jugadores.",
  corr:"Cuota de tierra del mes contra hold r=-0.772 (11 meses 500+)."}[v];}
function renderTable(rows){document.querySelector("#hm-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.label}</td><td class="num">${num(r.matches_real)}</td><td class="num">${pct(r.hold_pct,1)}</td><td class="num">${pct(r.ace_pct,1)}</td><td class="num">${pct(r.df_pct,1)}</td><td class="num">${pct(r.return_won_pct,1)}</td></tr>`).join("");}
fetch("../data/atp_style_month_cohorts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hm-view-table",DATA.by_month,renderTable,"hold_pct");
 document.querySelectorAll('input[name="hm-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hm-view-note").textContent="No se pudieron cargar los datos.";});
