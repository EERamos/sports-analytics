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
function render(){const v=document.querySelector('input[name="hec-view"]:checked').value;
 const cfg={gaps:[DATA.gaps_vs_direct,"hold_pct_gap_vs_direct_pp",x=>sg(x)+" pp"],cells:[DATA.cells,"hold_pct",x=>pct(x,1)],exact:[DATA.exact_cells.filter(r=>r.entry!=="directa"),"hold_pct_gap_vs_direct_pp",x=>sg(x)+" pp"],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#hec-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):("n="+num(r.player_matches)+" · hold "+pct(r.hold_pct,1)+" · brecha resto "+sg(r.return_won_pct_gap_vs_direct_pp)+" pp"+(r.small_cell?" · celda chica":"")));
 document.querySelector("#hec-view-note").textContent={gaps:"Q: −3.26 pp en 24–32 contra −4.13 en 96–128; WC plano; LL peor en 48–64 (−6.51).",cells:"Directa ≤16 hold 78.15% (élite contra élite); directa 24–32, 80.54%.",exact:"Detalle por tamaño exacto; celdas <200 marcadas chicas.",corr:"Ace% vs hold r=0.922 entre 13 celdas entrada×cuadro."}[v];}
function renderTable(rows){document.querySelector("#hec-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.player_matches)}</td><td class="num">${pct(r.hold_pct,1)}</td><td class="num">${sg(r.hold_pct_gap_vs_direct_pp)}</td><td class="num">${pct(r.ace_pct,1)}</td><td class="num">${pct(r.return_won_pct,1)}</td></tr>`).join("");}
fetch("../data/atp_style_entry_draw_size.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hec-view-table",DATA.cells,renderTable,"hold_pct_gap_vs_direct_pp");
 document.querySelectorAll('input[name="hec-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hec-view-note").textContent="No se pudieron cargar los datos.";});
