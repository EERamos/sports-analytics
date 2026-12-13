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

function render(){const v=document.querySelector('input[name="tp-view"]:checked').value;
 const rows=v==="dist"?DATA.by_dist:v==="zona"?DATA.zones:DATA.by_cat;
 bars("#tp-bars",rows,"conv_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · EPA "+r.epa.toFixed(3));
 document.querySelector("#tp-view-note").textContent=v==="dist"?"En y 1 el proxy convierte 82.4% (533). En y 2 casi no existe: 11 proxies.":v==="zona"?"Goal-line: proxy 63.2% (57) contra sneak resto 79.4% (34). Campo abierto: proxy 84.2%.":"Proxy 81.8%, sneak resto 81.1%, carrera 67.6%, pase 53.5%. La ventaja es del sneak.";}
function renderTable(rows){document.querySelector("#tp-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.team}</td><td class="num">${num(r.n)}</td><td class="num">${pct(r.sneak_share)}</td><td class="num">${pct(r.sneak_conv)}</td><td class="num">${num(r.proxy_n)}</td><td class="num">${pct(r.overall_conv)}</td></tr>`).join("");}
fetch("../data/nfl_tush_push.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#tp-table",DATA.teams,renderTable,"sneak_share");
 document.querySelectorAll('input[name="tp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#tp-view-note").textContent="No se pudieron cargar los datos.";});
