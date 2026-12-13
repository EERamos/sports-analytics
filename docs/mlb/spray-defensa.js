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

const VIEWS={sector:"xwOBA al contacto por sector de spray y mano (condicional a contacto).",
 align:"AVG en roletazo pull por alineación y mano: donde el posicionamiento muerde.",
 usage:"Cuota de uso de cada alineación infield y su xwOBA al contacto (selección declarada)."};
function render(){const v=document.querySelector('input[name="sp-view"]:checked').value;
 if(v==="sector"){bars("#sp-bars",DATA.by_stand_sector,"xwoba",x=>x.toFixed(3),r=>r.group,
  r=>`${r.bip} BIP · AVG ${r.avg_bip.toFixed(3)} · HR/100 ${r.hr_per100}`);}
 else if(v==="align"){bars("#sp-bars",DATA.alignment_gb_pull_by_stand,"avg_bip",x=>x.toFixed(3),r=>r.group,
  r=>`${r.bip} roletazos pull · xwOBA ${r.xwoba.toFixed(3)}`);}
 else{bars("#sp-bars",DATA.alignment_usage,"usage_share",x=>pct(x),r=>r.group,
  r=>`${r.bip} BIP · xwOBA ${r.xwoba.toFixed(3)} · pull ${pct(r.pull_rate)}`);}
 document.querySelector("#sp-view-note").textContent=VIEWS[v];}
function renderTable(rows){document.querySelector("#sp-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.bip}</td>
 <td class="num">${pct(r.nonstandard_share)}</td><td class="num">${r.xwoba_allowed.toFixed(3)}</td>
 <td class="num">${r.gb_pull_avg_allowed.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_spray_defense.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sp-table",d.defensive_teams,renderTable,"nonstandard_share");
 document.querySelectorAll('input[name="sp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sp-view-note").textContent="No se pudieron cargar los datos.";});
