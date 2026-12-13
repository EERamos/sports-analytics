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

function render(){const v=document.querySelector('input[name="an-view"]:checked').value;
 const rows=DATA.angle_bands_wide;
 if(v==="share"){bars("#an-bars",rows,"share",x=>pct(x),r=>r.band+"°",
   r=>`${r.bip.toLocaleString("es")} BIP · EV media ${r.mean_ev}`);
  document.querySelector("#an-view-note").textContent="Cuota del contacto por banda de ángulo de salida.";return;}
 if(v==="hr"){bars("#an-bars",rows,"hr_rate",x=>pct(x),r=>r.band+"°",
   r=>`${r.bip.toLocaleString("es")} BIP · SLG ${r.slg.toFixed(3)}`);
  document.querySelector("#an-view-note").textContent="Jonrones por bola en juego según banda de ángulo.";return;}
 bars("#an-bars",rows,"xwoba",x=>x.toFixed(3),r=>r.band+"°",
  r=>`${r.bip.toLocaleString("es")} BIP · AVG ${r.avg.toFixed(3)} · SLG ${r.slg.toFixed(3)}`);
 document.querySelector("#an-view-note").textContent="xwOBA medio (Statcast) por banda de ángulo; sweet spot clásico = 8–32°.";}
function renderTable(rows){document.querySelector("#an-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.batter}</td><td class="num">${r.bip}</td>
 <td class="num">${pct(r.sweet_share)}</td><td class="num">${r.mean_angle}°</td>
 <td class="num">${r.mean_ev}</td><td class="num">${r.xwoba.toFixed(3)}</td>
 <td class="num">${pct(r.hr_rate)}</td></tr>`).join("");}
fetch("../data/mlb_launch_angle.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#an-table",d.batters_min250,renderTable,"sweet_share");
 document.querySelectorAll('input[name="an-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#an-view-note").textContent="No se pudieron cargar los datos.";});
