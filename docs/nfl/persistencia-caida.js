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
let DATA=null;

function render(){const v=document.querySelector('input[name="pc-view"]:checked').value;
 const cfg={persist:[DATA.persistence,"r",x=>"r="+x.toFixed(3)],
  punters:[DATA.punters,"landing_resid",x=>x.toFixed(2)+" yd"],
  origin:[DATA.by_origin,"landing_mean",x=>x.toFixed(1)]}[v];
 bars("#pc-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="persist"?("pares "+r.pairs)
   :v==="punters"?("despejes "+num(r.punts)+" · inside-10 "+pct(r.inside10_pct,1)+" · TB "+pct(r.touchback_pct,1)+" · bruto "+r.gross_mean.toFixed(1))
   :("n="+num(r.n)+" · inside-10 "+pct(r.inside10_pct,1)+" · TB "+pct(r.touchback_pct,1)));
 document.querySelector("#pc-view-note").textContent={
  persist:"Caída residual r=0.800 split-half y 0.504 año a año; final 0.175 y 0.013.",
  punters:"R.Stonehouse −4.56 yd de residuo; P.Harvin +3.16. Negativo = más cerca.",
  origin:"Caída media por banda de origen: el residuo descuenta este esperado."}[v];}
function renderTable(rows){document.querySelector("#pc-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.punter}</td><td class="num">${num(r.punts)}</td><td class="num">${r.landing_resid.toFixed(2)}</td><td class="num">${r.inside10_resid_pp.toFixed(2)}</td><td class="num">${r.touchback_resid_pp.toFixed(2)}</td><td class="num">${r.final_resid.toFixed(2)}</td></tr>`).join("");}
fetch("../data/nfl_punt_landing_persistence.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pc-view-table",DATA.punters,renderTable,"landing_resid");
 document.querySelectorAll('input[name="pc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pc-view-note").textContent="No se pudieron cargar los datos.";});
