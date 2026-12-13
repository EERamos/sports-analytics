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
let DATA=null;
function render(){const v=document.querySelector('input[name="po-view"]:checked').value;
 if(v==="persist"){
  const rows=[
   {group:"Bateador · popup%",r:DATA.persistence_batter.popup_rate.r,n:DATA.persistence_batter.popup_rate.players},
   {group:"Lanzador · popup%",r:DATA.persistence_pitcher.popup_rate.r,n:DATA.persistence_pitcher.popup_rate.players},
   {group:"Bateador · xwOBA",r:DATA.persistence_batter.xwoba.r,n:DATA.persistence_batter.xwoba.players},
   {group:"Lanzador · xwOBA permitido",r:DATA.persistence_pitcher.xwoba.r,n:DATA.persistence_pitcher.xwoba.players},
   {group:"Lanzador · HR%",r:DATA.persistence_pitcher.hr_pct.r,n:DATA.persistence_pitcher.hr_pct.players}];
  bars("#po-bars",rows,"r",x=>"r="+x.toFixed(2),r=>r.group,r=>r.n+" jugadores 300+ BIP");}
 else if(v==="conteo"){bars("#po-bars",DATA.by_count,"popup_rate",x=>pct(x),r=>"Conteo "+r.group,r=>"n="+r.n.toLocaleString("es")+" · xwOBA "+r.xwoba.toFixed(3));}
 else{bars("#po-bars",DATA.by_pitch_type,"popup_rate",x=>pct(x),r=>r.group,r=>"n="+r.n.toLocaleString("es")+" · xwOBA "+r.xwoba.toFixed(3));}
 document.querySelector("#po-view-note").textContent=v==="pitch"?"Sweeper 10.6% de popup sobre su contacto; sinker 4.5%.":v==="persist"?"Popup% persiste r=0.63 (bateador) y 0.53 (lanzador); xwOBA permitido solo 0.28.":"Popup% por conteo: 6.6% en 0-1 a 8.4% en 2-0; el conteo apenas mueve.";}
function renderTable(rows){document.querySelector("#po-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.n}</td>
 <td class="num">${pct(r.popup_rate)}</td><td class="num">${r.xwoba.toFixed(3)}</td>
 <td class="num">${pct(r.hr_pct)}</td><td class="num">${pct(r.gb_rate)}</td></tr>`).join("");}
fetch("../data/mlb_popup.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#po-table",d.batters,renderTable,"popup_rate");
 document.querySelectorAll('input[name="po-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#po-view-note").textContent="No se pudieron cargar los datos.";});
