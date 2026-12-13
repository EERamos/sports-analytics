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
function render(){const v=document.querySelector('input[name="eeo-view"]:checked').value;
 const cfg={cells:[DATA.cells,"entropy_bits",x=>x.toFixed(3)],gap:[DATA.inning_contrasts,"entropy_ganando5_menos_cerrado",x=>sg(x,3)],pools:[DATA.pools,"entropy_bits",x=>x.toFixed(3)],states:[DATA.exact_state_cells,"entropy_bits",x=>x.toFixed(3)],phase:[DATA.by_phase,"entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#eeo-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):v==="gap"?("cerrado "+fx(r.entropy_cerrado)+" · ganando 5+ "+fx(r.entropy_ganando5)+" · BIP ganando 5+ "+num(r.bip_ganando5)):("BIP "+num(r.bip)+" · top "+r.top_type+" "+pct(r.top_share,1)+" · xwOBA "+fx(r.xwoba,3)+(r.small_cell?" · celda chica":"")));
 document.querySelector("#eeo-view-note").textContent={cells:"Entrada exacta × marcador: ganando 5+ 3.178 en la 9ª, cerrado 2.748.",gap:"Brecha ganando 5+−cerrado: −0.005 (1ª) → −0.038 (6ª) → +0.430 (9ª).",pools:"Pools de fase (puente 255): +0.001 en 1–3, −0.030 en 4–6, +0.348 en 7–9.",states:"Entrada × 8 estados de bases: celdas chicas declaradas.",phase:"Marginal por entrada exacta; extras con poco dato.",corr:"Correlaciones entre las 50 celdas entrada × marcador."}[v];}
function renderTable(rows){document.querySelector("#eeo-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.bip)}</td><td class="num">${fx(r.entropy_bits)}</td><td class="num">${r.top_type} ${pct(r.top_share,1)}</td><td class="num">${fx(r.xwoba,3)}</td><td class="num">${pct(r.hr_share,1)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_inning_exact_score.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eeo-view-table",DATA.cells,renderTable,"entropy_bits");
 document.querySelectorAll('input[name="eeo-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eeo-view-note").textContent="No se pudieron cargar los datos.";});
