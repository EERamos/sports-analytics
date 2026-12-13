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
const sg=(v,d=2)=>v==null?"—":(v>0?"+":"")+v.toFixed(d);
let DATA=null;
function render(){const v=document.querySelector('input[name="embm-view"]:checked').value;
 const cfg={pools:[DATA.pools,"entropy_bits",x=>x.toFixed(3)],cells:[DATA.cells,"entropy_bits",x=>x.toFixed(3)],state:[DATA.state_cells,"entropy_bits",x=>x.toFixed(3)],day:[DATA.by_month,"entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#embm-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):("BIP "+num(r.bip)+" · top "+r.top_type+" "+pct(r.top_share,1)+" · xwOBA "+fx(r.xwoba,3)+(r.small_cell?" · celda chica":"")));
 document.querySelector("#embm-view-note").textContent={pools:"Baja − alta con RISP: −0.033 bits en 1ª mitad y +0.041 en 2ª.",cells:"42 celdas mes × bases × mitad; 4 chicas (marzo), 0 ausentes.",state:"Mes × bases × mitad × platoon; 10/84 celdas chicas.",day:"Marginal por mes (marzo parcial).",corr:"Bases vs entropía r=0.778; mitad baja r=−0.009 (42 celdas)."}[v];}
function renderTable(rows){document.querySelector("#embm-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.bip)}</td><td class="num">${fx(r.entropy_bits)}</td><td class="num">${pct(r.top_share,1)}</td><td class="num">${fx(r.xwoba,3)}</td><td class="num">${pct(r.hr_share,1)}</td></tr>`).join("");}
fetch("../data/mlb_pitch_entropy_month_bases_half.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#embm-view-table",DATA.cells,renderTable,"entropy_bits");
 document.querySelectorAll('input[name="embm-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#embm-view-note").textContent="No se pudieron cargar los datos.";});
