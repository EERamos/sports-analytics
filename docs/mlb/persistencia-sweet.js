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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
const LABELS={sweet_share:"Cuota sweet spot",ev_mean:"EV medio",xwoba:"xwOBA",barrel_rate:"Barrel %",angle_mean:"Ángulo medio"};
function metricRows(metrics){return Object.keys(LABELS).filter(k=>metrics[k]).map(k=>({group:LABELS[k],r:metrics[k].r,slope:metrics[k].slope}));}
function render(){const v=document.querySelector('input[name="ps-view"]:checked').value;
 if(v==="quintil"){bars("#ps-bars",DATA.quintiles,"sweet_h2",x=>pct(x),r=>r.group,r=>"n="+r.n+" · mitad 1 "+pct(r.sweet_h1)+" · xwOBA m2 "+r.xwoba_h2.toFixed(3));}
 else if(v==="mensual"){bars("#ps-bars",metricRows(DATA.monthly.metrics),"r",x=>x.toFixed(3),r=>r.group,r=>"pendiente "+r.slope.toFixed(3)+" · pares="+num(DATA.monthly.pairs));}
 else if(v==="lanzador"){bars("#ps-bars",metricRows(DATA.pitchers_persistence.metrics),"r",x=>x.toFixed(3),r=>r.group+" permitido",r=>"pendiente "+r.slope.toFixed(3)+" · lanzadores="+DATA.pitchers_persistence.pitchers);}
 else{bars("#ps-bars",metricRows(DATA.temporal.metrics),"r",x=>x.toFixed(3),r=>r.group,r=>"pendiente "+r.slope.toFixed(3)+" · bateadores="+DATA.temporal.batters);}
 document.querySelector("#ps-view-note").textContent=v==="quintil"?"Q5 sweet 41.7%→37.3%; Q1 30.1%→33.8%; xwOBA mitad 2 plano (.362–.366).":v==="mensual"?"Mes a mes: sweet r=0.131, xwOBA r=0.497, EV r=0.634 (975 pares).":v==="lanzador"?"Sweet permitido r=0.159; ángulo permitido r=0.666 (99 lanzadores).":"Temporal: sweet r=0.265, EV r=0.781, ángulo r=0.754, xwOBA r=0.681.";}
function renderTable(rows){document.querySelector("#ps-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.batter}</td><td class="num">${r.bip}</td>
 <td class="num">${pct(r.sweet_h1)}</td><td class="num">${pct(r.sweet_h2)}</td>
 <td class="num">${pct(r.sweet_proj_h2)}</td><td class="num">${r.xwoba_h2.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_sweet_persistence.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ps-table",d.batters,renderTable,"sweet_h2");
 document.querySelectorAll('input[name="ps-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ps-view-note").textContent="No se pudieron cargar los datos.";});
