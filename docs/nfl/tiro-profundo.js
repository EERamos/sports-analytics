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
const num=v=>v.toLocaleString("es");

let DATA=null;
function render(){const v=document.querySelector('input[name="tp-view"]:checked').value;
 if(v==="residuo"){bars("#tp-bars",DATA.by_band,"epa_resid",x=>x.toFixed(3),r=>r.group+" air yd",r=>"n="+num(r.n)+" · EPA "+r.epa.toFixed(3));}
 else if(v==="int"){bars("#tp-bars",DATA.by_band,"int_pct",x=>pct(x),r=>r.group+" air yd",r=>"n="+num(r.n)+" · completos "+pct(r.comp_pct)+" · TD "+pct(r.td_pct));}
 else if(v==="quintil"){bars("#tp-bars",DATA.quintiles,"epa",x=>x.toFixed(3),r=>r.group,r=>"cuota profunda "+pct(r.deep_share)+" · INT "+pct(r.int_pct));}
 else{bars("#tp-bars",DATA.by_band,"epa",x=>x.toFixed(3),r=>r.group+" air yd",r=>"n="+num(r.n)+" · cuota "+pct(r.share)+" · INT "+pct(r.int_pct));}
 document.querySelector("#tp-view-note").textContent=v==="residuo"?"Ajustado por down/distancia: 15-19 +0.241, 30+ +0.249, <0 -0.259.":v==="int"?"INT: 0.7% detrás de la línea, 6.1% en profundo, 7.5% a 30+.":v==="quintil"?"Q1 +0.151 EPA contra Q5 +0.154: más profundo no es mejor, es distinto.":"15-19 air yards +0.350 EPA; <0, -0.145; profundo 20+ +0.318.";}
function renderTable(rows){document.querySelector("#tp-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.qb}</td><td class="num">${r.year}</td><td class="num">${r.att}</td>
 <td class="num">${pct(r.deep_share)}</td><td class="num">${r.adot.toFixed(2)}</td>
 <td class="num">${r.epa.toFixed(3)}</td><td class="num">${r.deep_epa==null?"-":r.deep_epa.toFixed(3)}</td></tr>`).join("");}
fetch("../data/nfl_deep.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#tp-table",d.qb_seasons,renderTable,"deep_share");
 document.querySelectorAll('input[name="tp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#tp-view-note").textContent="No se pudieron cargar los datos.";});
