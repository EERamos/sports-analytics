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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;


const LABELS={mean_ev:"Media EV",p90_ev:"p90 EV (techo)",sd_ev:"sd EV",iqr_ev:"IQR EV",
 p90_minus_mean:"Brecha p90−media",hard_hit_rate:"Hard-hit %",max_ev:"EV máxima"};
function rows(kind){return Object.keys(LABELS).map(k=>({group:LABELS[k],
 r:kind==="persist"?DATA.persistence[k].r:DATA.predictive[k].r_half_to_other_xwoba}));}
function render(){const v=document.querySelector('input[name="ev-view"]:checked').value;
 bars("#ev-bars",rows(v),"r",x=>"r="+x.toFixed(2),r=>r.group,r=>"270 bateadores · split-half");
 document.querySelector("#ev-view-note").textContent=v==="persist"
  ?"Correlación entre mitades alternas de 2026 por métrica: el p90 es lo más estable."
  :"Correlación de la métrica en una mitad con el xwOBA de la otra: la forma no paga.";}
function renderTable(rows){document.querySelector("#ev-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.n}</td>
 <td class="num">${r.mean_ev}</td><td class="num">${r.p90_ev}</td>
 <td class="num">${r.p90_minus_mean}</td><td class="num">${r.sd_ev}</td>
 <td class="num">${pct(r.hard_hit_rate)}</td><td class="num">${r.xwoba}</td></tr>`).join("");}
fetch("../data/mlb_ev_consistency.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ev-table",d.batters,renderTable,"p90_ev");
 document.querySelectorAll('input[name="ev-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ev-view-note").textContent="No se pudieron cargar los datos.";});
