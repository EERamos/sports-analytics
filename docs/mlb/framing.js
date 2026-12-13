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
const NOTES={edge_share:"Cuota de bolas en juego en el borde de la zona, por catcher (1,000+ BIP). Proxy, no framing.",
xwoba_allowed:"xwOBA permitido cuando hay contacto: condicional a BIP, sin ponches en la caché.",
edge_share_dev_vs_pitcher_pp:"Desviación de cuota de borde vs la media de sus pitchers (pp); muestras ajustadas cortas."};
function render(){const v=document.querySelector('input[name="fr-view"]:checked').value;
 const rows=DATA.catchers_min1000.filter(r=>r[v]!=null).slice()
  .sort((a,b)=>v==="xwoba_allowed"?a[v]-b[v]:b[v]-a[v]).slice(0,16);
 bars("#fr-bars",rows,v,x=>v==="edge_share"?pct(x):v==="xwoba_allowed"?x.toFixed(3):sgn(x,2),
  r=>"#"+r.catcher_id+" · "+r.main_team,r=>`${r.bip} BIP · xwOBA ${r.xwoba_allowed.toFixed(3)}`);
 document.querySelector("#fr-note").textContent=NOTES[v];}
function renderTable(rows){document.querySelector("#fr-table tbody").innerHTML=rows.slice(0,25).map(r=>`<tr>
 <td class="player">#${r.catcher_id}</td><td class="team-cell">${r.main_team}</td>
 <td class="num">${r.bip}</td><td class="num">${pct(r.edge_share)}</td>
 <td class="num">${pct(r.outside_share)}</td><td class="num">${r.xwoba_allowed.toFixed(3)}</td>
 <td class="num">${r.edge_share_dev_vs_pitcher_pp==null?"—":sgn(r.edge_share_dev_vs_pitcher_pp,2)}</td></tr>`).join("");}
fetch("../data/mlb_catcher_framing_proxy.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#fr-table",d.catchers_min1000,renderTable,"edge_share");
 document.querySelectorAll('input[name="fr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#fr-note").textContent="No se pudieron cargar los datos.";});
