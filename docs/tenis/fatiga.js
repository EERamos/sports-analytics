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
function render(){const v=document.querySelector('input[name="fa-view"]:checked').value;
 const conf={previa:[DATA.prior14,"Partidos previos (proxy 14): "],
  diff:[DATA.diff_prior14,"Diferencial previa vs rival: "],
  minutos:[DATA.in_minutes,"Minutos en torneo: "],
  previa7:[DATA.prior7,"Partidos previos (proxy 7): "]}[v];
 bars("#fa-bars",conf[0],"residual_per_100",x=>sgn(x),r=>conf[1]+r.group,r=>"n="+r.n.toLocaleString("es")+" · gana "+pct(r.win_pct));
 document.querySelector("#fa-view-note").textContent=v==="previa"?"Sin carga previa −1.84/100 vs Elo; 3–4 partidos +1.64; 5+ +0.98.":v==="diff"?"Con ≥+2 partidos más que el rival: +3.08/100; con ≤−2: −3.08.":v==="minutos"?"1–120 min en torneo +2.15/100; 500+ min −0.80 (n=852).":"Proxy 7: 2 partidos previos +2.58/100; 0 partidos −0.79.";}
function renderTable(rows){document.querySelector("#fa-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.group}</td><td class="num">${r.n.toLocaleString("es")}</td>
 <td class="num">${pct(r.win_pct)}</td><td class="num">${sgn(r.residual_per_100)}</td></tr>`).join("");}
fetch("../data/atp_fatigue.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#fa-table",d.slam_in_tourney,renderTable,"n");
 document.querySelectorAll('input[name="fa-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#fa-view-note").textContent="No se pudieron cargar los datos.";});
