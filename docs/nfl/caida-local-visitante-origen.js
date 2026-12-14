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
function render(){const v=document.querySelector('input[name="clv-view"]:checked').value;
 const cfg={cells:[DATA.cells,"final_resid",x=>sg(x,2)+" yd"],side:[DATA.by_side,"final_resid",x=>sg(x,2)+" yd"],nomorning:[DATA.no_morning_cells,"final_resid",x=>sg(x,2)+" yd"],post:[DATA.post_cells,"final_resid",x=>sg(x,2)+" yd"]}[v];
 bars("#clv-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>"n="+num(r.n)+" · caída resid. "+sg(r.landing_resid,2)+" yd · TB resid. "+sg(r.touchback_resid_pp,2)+" pp"+(r.small_cell?" · celda chica":""));
 document.querySelector("#clv-view-note").textContent={cells:"Visitante−local: bombazo +0.99, pin −0.13, medio −0.24 yd.",side:"Visitante pool +0.25 yd final residual; local 0.00 por construcción.",nomorning:"Sin mañana <13 ET: bombazo visitante−local +1.01 yd.",post:"POST: bombazo visitante +3.27 yd (n=88, chica)."}[v];}
function renderTable(rows){document.querySelector("#clv-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.n)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${sg(r.final_resid,2)}</td><td class="num">${sg(r.touchback_resid_pp,2)}</td><td class="num">${fx(r.return_mean_notb,1)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_home_away_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#clv-view-table",DATA.cells,renderTable,"final_resid");
 document.querySelectorAll('input[name="clv-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#clv-view-note").textContent="No se pudieron cargar los datos.";});
