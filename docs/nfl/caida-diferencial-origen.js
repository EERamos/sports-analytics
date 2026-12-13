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
function render(){const v=document.querySelector('input[name="cdo-view"]:checked').value;
 const cfg={band:[DATA.by_band,"final_resid",x=>sg(x,2)+" yd"],
  cells:[DATA.origin_cells,"final_resid",x=>sg(x,2)+" yd"],
  contrasts:[DATA.contrasts,"final_resid_win_minus_lose",x=>sg(x,2)+" yd"],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#cdo-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.bands+" bandas"):v==="contrasts"?("ganando grande n="+num(r.n_win_big)+" · perdiendo n="+num(r.n_lose_big)+" · caída "+sg(r.landing_resid_win_minus_lose,2)+" yd"):("despejes "+num(r.n)+" · gross "+r.gross_mean.toFixed(1)+" · caída resid. "+sg(r.landing_resid,2)+" yd"));
 document.querySelector("#cdo-view-note").textContent={band:"≤−15 final residual −1.80 yd; empate +0.43, el mejor.",
  cells:"Final residual por estrato de origen y estado grande/cerrado.",
  contrasts:"Ganando grande − perdiendo grande: medio +2.35 yd, pin +1.41, bombazo +0.72.",
  corr:"Diferencial vs gross r=−0.945 entre 7 bandas."}[v];}
function renderTable(rows){document.querySelector("#cdo-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.band}</td><td class="num">${num(r.n)}</td><td class="num">${fx(r.gross_mean,1)}</td><td class="num">${sg(r.landing_resid,2)}</td><td class="num">${sg(r.final_resid,2)}</td><td class="num">${sg(r.touchback_resid_pp,2)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_score_bands_origin.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cdo-view-table",DATA.by_band,renderTable,"final_resid");
 document.querySelectorAll('input[name="cdo-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cdo-view-note").textContent="No se pudieron cargar los datos.";});
