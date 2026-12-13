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
function render(){const v=document.querySelector('input[name="her-view"]:checked').value;
 const cfg={gaps:[DATA.gaps_vs_direct,"hold_pct_gap_vs_direct_pp",x=>sg(x,2)+" pp"],cells:[DATA.cells,"hold_pct",x=>pct(x,1)],rounds:[DATA.round_cells.filter(r=>r.entry!=="directa"),"hold_pct_gap_vs_direct_pp",x=>sg(x,2)+" pp"],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#her-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):("jug.-partidos "+num(r.player_matches)+" · ace "+pct(r.ace_pct,1)+" · resto "+pct(r.return_won_pct,1)+(r.small_cell?" · celda chica":"")));
 document.querySelector("#her-view-note").textContent={gaps:"LL −5.09 pp temprana y −5.09 tardía: interacción 0.00.",cells:"Directa tardía 80.59% de hold; LL tardía 75.50%.",rounds:"Q en final −8.22 pp (n=54); WC en QF −0.11 (n=174).",corr:"Ace% vs hold r=0.912 entre 8 celdas."}[v];}
function renderTable(rows){document.querySelector("#her-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.player_matches)}</td><td class="num">${pct(r.hold_pct,2)}</td><td class="num">${sg(r.hold_pct_gap_vs_direct_pp,2)}</td><td class="num">${pct(r.ace_pct,2)}</td><td class="num">${pct(r.return_won_pct,2)}</td></tr>`).join("");}
fetch("../data/atp_style_entry_round.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#her-view-table",DATA.cells,renderTable,"hold_pct");
 document.querySelectorAll('input[name="her-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#her-view-note").textContent="No se pudieron cargar los datos.";});
