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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;
function render(){const v=document.querySelector('input[name="rpo-view"]:checked').value;
 if(v==="down"){bars("#rpo-bars",DATA.by_down,"rpo_share_down",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · carrera "+pct(r.run_share)+" · EPA "+sgn(r.epa,3));}
 else if(v==="caja"){bars("#rpo-bars",DATA.box_bands,"rpo_share",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · carrera "+pct(r.run_share));}
 else if(v==="ano"){bars("#rpo-bars",DATA.by_year,"run_share",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · cuota RPO "+pct(r.rpo_share,2)+" · EPA "+sgn(r.epa,3));}
 else{bars("#rpo-bars",DATA.groups,"resid_epa",x=>sgn(x,3),r=>r.group,r=>"n="+num(r.n)+" · EPA "+sgn(r.epa,3)+" · éxito "+pct(r.success_pct));}
 document.querySelector("#rpo-view-note").textContent=v==="down"?"1º/2º down: ~5.9% RPO; 3º: 2.7% y 78.4% carrera.":v==="caja"?"Caja de 6: 6.87% RPO; caja ≤5: 2.42%.":v==="ano"?"Cuota carrera 54.2% (2022) → 77.8% (2026): posible deriva de etiquetado FTN.":"RPO pase residuo +0.020; RPO carrera −0.043.";}
function renderTable(rows){document.querySelector("#rpo-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n_rpo)}</td><td class="num">${pct(r.rpo_share,2)}</td><td class="num">${pct(r.run_share)}</td><td class="num">${sgn(r.epa,3)}</td><td class="num">${sgn(r.resid_epa,3)}</td></tr>`).join("");}
fetch("../data/nfl_rpo.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#rpo-table",DATA.teams,renderTable,"rpo_share");
 document.querySelectorAll('input[name="rpo-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#rpo-view-note").textContent="No se pudieron cargar los datos.";});
