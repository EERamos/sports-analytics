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
const sgn=(v,d=3)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="ba-view"]:checked').value;
 if(v==="persist"){const L={barrel_rate:"Barrel%",hard_hit_rate:"Hard-hit%",xwoba:"xwOBA"};
  const rows=Object.keys(L).map(k=>({group:L[k],r:DATA.persistence[k].r}));
  bars("#ba-bars",rows,"r",x=>"r="+x.toFixed(2),r=>r.group,r=>"270 bateadores · split-half");}
 else if(v==="surf"){const rows=DATA.surface.filter(r=>r.la_bin==="20–30°");
  bars("#ba-bars",rows,"xwoba",x=>x.toFixed(3),r=>r.group,r=>r.n.toLocaleString("es")+" BIP · HR "+pct(r.hr_pct));}
 else{bars("#ba-bars",DATA.categories,"xwoba",x=>x.toFixed(3),r=>r.group,r=>r.n.toLocaleString("es")+" BIP · HR "+pct(r.hr_pct));}
 document.querySelector("#ba-view-note").textContent=v==="cat"?"xwOBA por categoría: dentro de la cuña 1.287, justo fuera 0.644.":v==="surf"?"A ángulo 20–30°, cada escalón de EV casi duplica el xwOBA (ojo: EV<90 incluye bloops).":"Persistencia split-half: barrel% (0.72) es menos estable que hard-hit% (0.79).";}
function renderTable(rows){document.querySelector("#ba-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.n}</td>
 <td class="num">${pct(r.barrel_rate)}</td><td class="num">${pct(r.hard_hit_rate)}</td>
 <td class="num">${r.xwoba}</td><td class="num">${pct(r.hr_pct)}</td></tr>`).join("");}
fetch("../data/mlb_barrel_audit.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ba-table",d.batters,renderTable,"barrel_rate");
 document.querySelectorAll('input[name="ba-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ba-view-note").textContent="No se pudieron cargar los datos.";});
