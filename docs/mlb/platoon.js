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

const VIEWS={cells:"xwOBA al contacto por celda mano bateador × mano lanzador; sub: BIP, EV media y HR/100.",
 switch:"Ambidiestros observables: xwOBA bateando zurdo menos diestro (top por BIP).",
 batters:"Brecha encogida xwOBA vs diestro menos vs zurdo, mayores en valor absoluto."};
function render(){const v=document.querySelector('input[name="pl-view"]:checked').value;
 if(v==="switch")bars("#pl-bars",DATA.switch_hitters.slice(0,12),"diff_l_minus_r",x=>sgn(x,3),
   r=>r.player,r=>`${r.bip_as_l} BIP zurdo (${r.xwoba_as_l.toFixed(3)}) · ${r.bip_as_r} diestro (${r.xwoba_as_r.toFixed(3)})`);
 else if(v==="batters")bars("#pl-bars",DATA.batters_min200.slice(0,12),"gap_shrunk",x=>sgn(x,3),
   r=>r.player,r=>`bateador ${r.stand==="L"?"zurdo":"diestro"} · vs zurdo ${r.xwoba_vs_l.toFixed(3)} · vs diestro ${r.xwoba_vs_r.toFixed(3)}`);
 else bars("#pl-bars",DATA.cells,"xwoba",x=>x.toFixed(3),r=>r.group,
   r=>`${r.bip.toLocaleString("es")} BIP · EV ${r.ev} mph · ${r.hr_per100} HR/100`);
 document.querySelector("#pl-view-note").textContent=VIEWS[v];}
function renderTable(rows){document.querySelector("#pl-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player} (${r.stand})</td><td class="num">${r.bip}</td>
 <td class="num">${r.xwoba_vs_l.toFixed(3)}</td><td class="num">${r.xwoba_vs_r.toFixed(3)}</td>
 <td class="num">${sgn(r.gap_shrunk,3)}</td></tr>`).join("");}
fetch("../data/mlb_platoon.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pl-table",d.batters_min200,renderTable,"gap_shrunk");
 document.querySelectorAll('input[name="pl-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pl-view-note").textContent="No se pudieron cargar los datos.";});
