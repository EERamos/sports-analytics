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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;
function render(){const v=document.querySelector('input[name="op-view"]:checked').value;
 if(v==="conteo"){bars("#op-bars",DATA.by_count,"opp_singles_per100_bip",x=>x.toFixed(2),r=>r.group,r=>"n="+num(r.n)+" · cuota opuesto "+pct(r.opp_share));}
 else if(v==="mezcla"){bars("#op-bars",DATA.opp_single_bb_mix,"share_opp_singles",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · sencillo en opuesto "+pct(r.single_pct_in_opp_bb));}
 else if(v==="mano"){bars("#op-bars",DATA.by_stand_sector,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · sencillo "+pct(r.single_pct));}
 else{bars("#op-bars",DATA.sectors,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · sencillo "+pct(r.single_pct)+" · jonrón "+pct(r.hr_pct));}
 document.querySelector("#op-view-note").textContent=v==="conteo"?"Dos strikes: 6.06 sencillos opuestos/100 BIP; conteo favorable: 3.68.":v==="mezcla"?"Línea 48.1% y rodado 41.6% de los sencillos opuestos.":v==="mano"?"Zurdo opuesto sencillo 21.4% contra diestro 19.7%.":"Centro xwOBA 0.414, pull 0.382, opuesto 0.271.";}
function renderTable(rows){document.querySelector("#op-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.batter}</td><td class="num">${num(r.bip)}</td><td class="num">${pct(r.opp_share)}</td><td class="num">${r.opp_singles_per100.toFixed(2)}</td><td class="num">${r.opp_xwoba==null?"—":r.opp_xwoba.toFixed(3)}</td><td class="num">${r.xwoba.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_opposite_field.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#op-table",DATA.batters,renderTable,"opp_share");
 document.querySelectorAll('input[name="op-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#op-view-note").textContent="No se pudieron cargar los datos.";});
