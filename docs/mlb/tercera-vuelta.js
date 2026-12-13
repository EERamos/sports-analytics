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

const VIEWS={tto:["by_tto","xwOBA al contacto por vuelta al orden (solo bolas en juego)."],
 inning:["by_inning","xwOBA al contacto por tramo de inning (el 7+ es bullpen fresco)."],
 stand:["by_stand_tto","xwOBA al contacto por mano del bateador, 1ª contra 3ª vuelta."]};
function render(){const v=document.querySelector('input[name="tto-view"]:checked').value;
 const [key,note]=VIEWS[v];
 bars("#tto-bars",DATA[key],"xwoba",x=>x.toFixed(3),r=>r.group,
  r=>`${r.bip.toLocaleString("es")} BIP · EV ${r.ev} mph · barrel ${pct(r.barrel_rate)}`);
 document.querySelector("#tto-view-note").textContent=note;}
function renderTable(rows){document.querySelector("#tto-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.pitcher_id}</td><td class="num">${r.bip}</td>
 <td class="num">${r.xwoba_1st.toFixed(3)}</td><td class="num">${r.xwoba_3rd.toFixed(3)}</td>
 <td class="num">${sgn(r.diff_shrunk,3)}</td></tr>`).join("");}
fetch("../data/mlb_tto.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#tto-table",d.pitchers_min300,renderTable,"diff_shrunk");
 document.querySelectorAll('input[name="tto-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#tto-view-note").textContent="No se pudieron cargar los datos.";});
