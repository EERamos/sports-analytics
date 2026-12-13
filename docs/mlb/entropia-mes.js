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
function render(){const v=document.querySelector('input[name="emx-view"]:checked').value;
 const cfg={month:[DATA.by_month,"entropy_bits",x=>x.toFixed(3)],
  teams:[DATA.teams,"entropy_gap_bits",x=>sg(x,3)],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#emx-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+(r.teams||r.groups)):v==="teams"?("1ª "+r.entropy_first.toFixed(3)+" · 2ª "+r.entropy_second.toFixed(3)):("BIP "+num(r.bip)+" · xwOBA "+r.xwoba.toFixed(3)+" · top "+r.top_type+" "+pct(r.top_share,1)));
 document.querySelector("#emx-view-note").textContent={month:"Abril 2.874 bits; septiembre 2.818 (parcial, hasta el 27).",
  teams:"Atlanta abre +0.234 bits entre mitades; Tampa Bay cierra −0.161.",
  corr:"Persistencia mitades r=0.594; adyacentes 0.222–0.669."}[v];}
function renderTable(rows){document.querySelector("#emx-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.month_label}</td><td class="num">${num(r.bip)}</td><td class="num">${fx(r.entropy_bits)}</td><td class="num">${sg(r.excess_vs_league_bits,3)}</td><td class="num">${fx(r.xwoba)}</td><td class="num">${pct(r.hr_share,2)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_month.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#emx-view-table",DATA.by_month,renderTable,"entropy_bits");
 document.querySelectorAll('input[name="emx-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#emx-view-note").textContent="No se pudieron cargar los datos.";});
