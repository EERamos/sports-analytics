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
function render(){const v=document.querySelector('input[name="cno-view"]:checked').value;
 const cfg={cells:[DATA.cells,"final_resid",x=>sg(x,2)+" yd"],side:[DATA.by_site,"final_resid",x=>sg(x,2)+" yd"],designated:[DATA.neutral_designated_cells,"final_resid",x=>sg(x,2)+" yd"],post:[DATA.post_cells,"final_resid",x=>sg(x,2)+" yd"]}[v];
 bars("#cno-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>"n="+num(r.n)+" · caída resid. "+sg(r.landing_resid,2)+" yd · TB resid. "+sg(r.touchback_resid_pp,2)+" pp"+(r.small_cell?" · celda chica":""));
 document.querySelector("#cno-view-note").textContent={cells:"Neutral−Home: pin −7.48 (n=37), medio −1.32, bombazo −2.30 yd.",side:"Sede neutral pool termina mejor que Home; n=208 contra 10,261.",designated:"Dentro de neutral, el designado casi no mueve el final.",post:"POST neutral: pin +4.74 yd con n=8, ruido declarado."}[v];}
function renderTable(rows){document.querySelector("#cno-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${sg(r.final_resid,2)}</td><td class="num">${sg(r.touchback_resid_pp,2)}</td><td class="num">${fx(r.return_mean_notb,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_neutral_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cno-view-table",DATA.cells,renderTable,"final_resid");
 document.querySelectorAll('input[name="cno-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cno-view-note").textContent="No se pudieron cargar los datos.";});
