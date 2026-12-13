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
let DATA=null;

function render(){const v=document.querySelector('input[name="el-view"]:checked').value;
 const cfg={league:[DATA.league,"entropy_bits",x=>x.toFixed(3)],
  score:[DATA.by_score,"entropy_bits",x=>x.toFixed(3)],
  delta:[DATA.by_delta,"delta_mean",x=>(x>0?"+":"")+x.toFixed(3)],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#el-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="delta"?("lanzadores "+r.pitchers+" · alta "+r.entropy_alta.toFixed(3)+" · baja "+r.entropy_baja.toFixed(3))
   :v==="corr"?("n="+r.pitchers)
   :("BIP "+num(r.bip)+" · modal "+r.top_type+" "+pct(r.top_share,1)+" · xwOBA "+r.xwoba.toFixed(3)));
 document.querySelector("#el-view-note").textContent={
  league:"Alta 2.786 bits; media 2.897; baja 2.845. Proxy declarado, no Leverage Index.",
  score:"Score 2 máximo (2.897); score 5 mínimo (2.784).",
  delta:"Solo 5 lanzadores califican al Δ; 3 estrechan. Yamamoto −0.248.",
  corr:"Correlaciones con n=5 en alta: no se afirma persistencia."}[v];}
function renderTable(rows){document.querySelector("#el-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${num(r.bip)}</td><td class="num">${fx(r.entropy_all)}</td><td class="num">${fx(r.entropy_alta)}</td><td class="num">${fx(r.entropy_baja)}</td><td class="num">${fx(r.delta_alta_minus_baja)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_leverage.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#el-view-table",DATA.pitchers,renderTable,"entropy_all");
 document.querySelectorAll('input[name="el-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#el-view-note").textContent="No se pudieron cargar los datos.";});
