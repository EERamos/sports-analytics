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

function render(){const v=document.querySelector('input[name="va-view"]:checked').value;
 if(v==="tipos"){document.querySelector("#va-bars-title").textContent="VAA medio por tipo (grados)";
  bars("#va-bars",DATA.type_means,"vaa_mean",x=>x.toFixed(2)+"°",r=>r.group,r=>"n="+num(r.n)+" · velo "+r.velo_mean.toFixed(1)+" · plate_z "+r.plate_z_mean.toFixed(2));
  document.querySelector("#va-view-note").textContent="FF −4.86° es el más plano; CU −9.27°, el más empinado.";return;}
 document.querySelector("#va-bars-title").textContent="xwOBA al contacto";
 const rows=v==="altura"?DATA.ff_height_x_vaa:DATA.by_family_quartile;
 bars("#va-bars",rows,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · VAA "+r.vaa_mean.toFixed(2)+"° · plate_z "+r.plate_z_mean.toFixed(2));
 document.querySelector("#va-view-note").textContent=v==="altura"?"FF alta plana 0.325 contra empinada 0.344; FF baja plana 0.431 contra 0.407.":"Recta Q4 plana 0.340 contra Q1 0.382; cambio al revés: 0.346 contra 0.309.";}
function renderTable(rows){document.querySelector("#va-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.name}</td><td class="num">${r.bip}</td><td class="num">${r.ff_vaa.toFixed(2)}°</td><td class="num">${r.ff_velo.toFixed(1)}</td><td class="num">${r.xwoba.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_vaa_proxy.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#va-table",DATA.pitchers_flattest_ff,renderTable,"ff_vaa");
 document.querySelectorAll('input[name="va-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#va-view-note").textContent="No se pudieron cargar los datos.";});
