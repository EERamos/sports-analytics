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
function render(){const v=document.querySelector('input[name="het-view"]:checked').value;
 const cfg={cells:[DATA.cells,"hold_pct",x=>pct(x,1)],gaps:[DATA.gaps_vs_direct,"hold_pct_gap_vs_direct_pp",x=>sg(x,2)+" pp"],hard:[DATA.hard_only_cells,"hold_pct_gap_vs_direct_pp",x=>sg(x,2)+" pp"],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#het-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):("n="+num(r.player_matches)+" · brecha "+sg(r.hold_pct_gap_vs_direct_pp,2)+" pp · ace "+pct(r.ace_pct,1)+(r.small_cell?" · celda chica":"")));
 document.querySelector("#het-view-note").textContent={cells:"Directa Oct–Dic 81.74% de hold; LL Ene–Mar 73.59%.",gaps:"Q −3.85 pp Ene–Mar → −2.17 Oct–Dic; WC −3.51 → −4.30.",hard:"Solo dura confirma: LL Ene–Mar −7.68 pp; Q/WC/LL Abr–Jun ausentes.",corr:"Ace% vs hold r=0.857 entre 16 celdas."}[v];}
function renderTable(rows){document.querySelector("#het-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.player_matches)}</td><td class="num">${pct(r.hold_pct,1)}</td><td class="num">${sg(r.hold_pct_gap_vs_direct_pp,2)}</td><td class="num">${pct(r.ace_pct,1)}</td><td class="num">${pct(r.return_won_pct,1)}</td></tr>`).join("");}
fetch("../data/atp_style_entry_season.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#het-view-table",DATA.cells,renderTable,"hold_pct");
 document.querySelectorAll('input[name="het-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#het-view-note").textContent="No se pudieron cargar los datos.";});
