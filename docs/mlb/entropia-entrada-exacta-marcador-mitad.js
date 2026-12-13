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
function render(){const v=document.querySelector('input[name="eeem-view"]:checked').value;
 const cfg={cells:[DATA.cells,"entropy_bits",x=>x.toFixed(3)],gap:[DATA.inning_contrasts.filter(r=>r.interaction_baja_gap_ganando5_menos_cerrado!=null),"interaction_baja_gap_ganando5_menos_cerrado",x=>x==null?"\u2014":sg(x,3)],pools:[DATA.pools,"entropy_bits",x=>x.toFixed(3)],pairbase:[DATA.pair_score_cells,"entropy_bits",x=>x.toFixed(3)],pairhalf:[DATA.pair_half_cells,"entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#eeem-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):v==="gap"?("brecha alta "+sg(r.gap_dos_strikes_temprano_alta,3)+" \u00b7 baja "+sg(r.gap_dos_strikes_temprano_baja,3)):("BIP "+num(r.bip)+" \u00b7 top "+r.top_type+" "+pct(r.top_share,1)+" \u00b7 xwOBA "+fx(r.xwoba,3)+(r.small_cell?" \u00b7 celda chica":"")));
 document.querySelector("#eeem-view-note").textContent={cells:"92 celdas del triple; 23 chicas y 8 ausentes declaradas.",gap:"Interacci\u00f3n baja\u2212alta ganando 5+\u2212cerrado por entrada.",pools:"Ganando 5+\u2212cerrado 7\u20139: +0.307 alta, +0.390 baja bits.",pairbase:"Puente entrada \u00d7 marcador.",pairhalf:"Puente entrada \u00d7 mitad.",corr:"Entropía vs xwOBA r=\u22120.461 entre las 92 celdas."}[v];}
function renderTable(rows){document.querySelector("#eeem-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.bip)}</td><td class="num">${fx(r.entropy_bits)}</td><td class="num">${pct(r.top_share,1)}</td><td class="num">${fx(r.xwoba,3)}</td><td class="num">${pct(r.hr_share,1)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_inning_exact_score_half.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eeem-view-table",DATA.cells,renderTable,"entropy_bits");
 document.querySelectorAll('input[name="eeem-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eeem-view-note").textContent="No se pudieron cargar los datos.";});
