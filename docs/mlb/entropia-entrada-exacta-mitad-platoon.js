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
function render(){const v=document.querySelector('input[name="eemp-view"]:checked').value;
 const cfg={cells:[DATA.cells,"entropy_bits",x=>x.toFixed(3)],gap:[DATA.inning_contrasts,"interaction_contrario_gap_baja_menos_alta",x=>sg(x,3)],pools:[DATA.pools,"entropy_bits",x=>x.toFixed(3)],pairbase:[DATA.pair_half_cells,"entropy_bits",x=>x.toFixed(3)],pairhalf:[DATA.pair_platoon_cells,"entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#eemp-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):v==="gap"?("baja\u2212alta mismo "+sg(r.gap_baja_alta_mismo,3)+" \u00b7 contrario "+sg(r.gap_baja_alta_contrario,3)):("BIP "+num(r.bip)+" \u00b7 top "+r.top_type+" "+pct(r.top_share,1)+" \u00b7 xwOBA "+fx(r.xwoba,3)+(r.small_cell?" \u00b7 celda chica":"")));
 document.querySelector("#eemp-view-note").textContent={cells:"40 celdas del triple; 4 chicas y 0 ausentes declaradas.",gap:"Interacci\u00f3n contrario\u2212mismo baja\u2212alta por entrada.",pools:"Contrario\u2212mismo 7\u20139: +0.099 en la alta, +0.090 en la baja.",pairbase:"Puente entrada \u00d7 mitad.",pairhalf:"Puente entrada \u00d7 platoon.",corr:"Platoon vs entrop\u00eda r=0.623 entre las 40 celdas."}[v];}
function renderTable(rows){document.querySelector("#eemp-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.bip)}</td><td class="num">${fx(r.entropy_bits)}</td><td class="num">${pct(r.top_share,1)}</td><td class="num">${fx(r.xwoba,3)}</td><td class="num">${pct(r.hr_share,1)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_inning_exact_half_platoon.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eemp-view-table",DATA.cells,renderTable,"entropy_bits");
 document.querySelectorAll('input[name="eemp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eemp-view-note").textContent="No se pudieron cargar los datos.";});
