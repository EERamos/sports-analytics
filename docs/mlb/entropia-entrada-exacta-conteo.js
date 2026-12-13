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
function render(){const v=document.querySelector('input[name="eec-view"]:checked').value;
 const cfg={cells:[DATA.cells,"entropy_bits",x=>x.toFixed(3)],gap:[DATA.inning_contrasts,"entropy_dos_strikes_menos_temprano",x=>sg(x,3)],pools:[DATA.pools,"entropy_bits",x=>x.toFixed(3)],states:[DATA.exact_state_cells,"entropy_bits",x=>x.toFixed(3)],phase:[DATA.by_phase,"entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#eec-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):v==="gap"?("temprano "+fx(r.entropy_temprano)+" · 2 strikes "+fx(r.entropy_dos_strikes)+" · bateador "+fx(r.entropy_bateador)+" ("+sg(r.entropy_bateador_menos_temprano,3)+")"):("BIP "+num(r.bip)+" · top "+r.top_type+" "+pct(r.top_share,1)+" · xwOBA "+fx(r.xwoba,3)+(r.small_cell?" · celda chica":"")));
 document.querySelector("#eec-view-note").textContent={cells:"Entrada exacta × conteo: bateador 2.047 en la 2ª, 2 strikes 2.925 en la 5ª.",gap:"Brecha 2 strikes−temprano: +0.191 (1ª) → −0.056 (9ª).",pools:"Pools de fase (puente 315): +0.124 en 1–3, +0.068 en 4–6, +0.001 en 7–9.",states:"Entrada × 8 estados de bases: 43 celdas chicas declaradas.",phase:"Marginal por entrada exacta; extras con poco dato.",corr:"Entropía vs xwOBA r=−0.723 entre las 30 celdas."}[v];}
function renderTable(rows){document.querySelector("#eec-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.bip)}</td><td class="num">${fx(r.entropy_bits)}</td><td class="num">${r.top_type} ${pct(r.top_share,1)}</td><td class="num">${fx(r.xwoba,3)}</td><td class="num">${pct(r.hr_share,1)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_inning_exact_count.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eec-view-table",DATA.cells,renderTable,"entropy_bits");
 document.querySelectorAll('input[name="eec-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eec-view-note").textContent="No se pudieron cargar los datos.";});
