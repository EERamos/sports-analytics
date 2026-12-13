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
function render(){const v=document.querySelector('input[name="eop-view"]:checked').value;
 const cfg={third:[DATA.by_origin_third,"joint_entropy_bits",x=>x.toFixed(3)],channel:[DATA.by_origin_channel,"joint_entropy_bits",x=>x.toFixed(3)],cells:[DATA.cells,"joint_entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#eop-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):("pases "+num(r.passes)+" · posesiones "+num(r.possessions)+" · acierto "+pct(r.complete_pct,1)+" · tiro "+pct(r.shot_possession_pct,1)));
 document.querySelector("#eop-view-note").textContent={third:"Ataque 4.799 bits contra defensivo 5.249: brecha −0.450.",channel:"Nacer central 5.278 bits; canales unos 5.11.",cells:"Ataque central 5.008 bits y tiro 36.00% (75 posesiones).",corr:"Tiro% vs entropía r=−0.467 entre 9 celdas."}[v];}
function renderTable(rows){document.querySelector("#eop-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${fx(r.cond_entropy_bits)}</td><td class="num">${pct(r.complete_pct,1)}</td><td class="num">${fx(r.xg_per_100_possessions,2)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_possession_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eop-view-table",DATA.cells,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="eop-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eop-view-note").textContent="No se pudieron cargar los datos.";});
