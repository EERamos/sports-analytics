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
function render(){const v=document.querySelector('input[name="henr-view"]:checked').value;
 const cfg={cells:[DATA.cells,"hold_pct",x=>pct(x,1)],gap:[DATA.cells.filter(r=>r.own_entry!=="directa"),"hold_pct_gap_vs_propia_directa_pp",x=>sg(x,2)+" pp"],pair:[DATA.pair_cells,"hold_pct",x=>pct(x,1)],own:[DATA.opp_hand_cells,"hold_pct",x=>pct(x,1)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#henr-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):("n="+num(r.player_matches)+(r.hold_pct_gap_vs_propia_directa_pp!=null?" \u00b7 brecha "+sg(r.hold_pct_gap_vs_propia_directa_pp,2)+" pp":"")+" \u00b7 ace "+pct(r.ace_pct,1)+(r.small_cell?" \u00b7 celda chica":"")));
 document.querySelector("#henr-view-note").textContent={cells:"24 celdas del triple; 8 chicas y 0 ausentes declaradas.",gap:"WC en A: \u22125.37 contra zurdo vs \u22123.51 contra diestro pp.",pair:"Puente nivel \u00d7 mano rival.",own:"Entrada propia \u00d7 mano rival (puente).",corr:"Ace% vs hold r=0.726 entre las 24 celdas."}[v];}
function renderTable(rows){document.querySelector("#henr-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.player_matches)}</td><td class="num">${pct(r.hold_pct,1)}</td><td class="num">${sg(r.hold_pct_gap_vs_propia_directa_pp,2)}</td><td class="num">${pct(r.return_won_pct,1)}</td><td class="num">${pct(r.ace_pct,1)}</td></tr>`).join("");}
fetch("../data/atp_style_own_entry_level_opponent_hand.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#henr-view-table",DATA.cells,renderTable,"hold_pct");
 document.querySelectorAll('input[name="henr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#henr-view-note").textContent="No se pudieron cargar los datos.";});
