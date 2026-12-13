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

function render(){const v=document.querySelector('input[name="sd-view"]:checked').value;
 if(v==="superficies"){bars("#sd-bars",DATA.surfaces,"hold_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · BP/juego "+r.bp_faced_per_svgm.toFixed(3));}
 else if(v==="brecha"){bars("#sd-bars",DATA.players.slice(0,15),"gap_pp",x=>x.toFixed(2)+" pp",r=>r.player,r=>"hold con "+pct(r.hold_dec,2)+" · sin "+pct(r.hold_no_dec,2));}
 else{bars("#sd-bars",DATA.groups,"hold_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · salva BP "+pct(r.bp_save_pct));}
 document.querySelector("#sd-view-note").textContent=v==="superficies"?"En las tres superficies el hold con decisivo es algo mayor: paridad, no desplome.":v==="brecha"?"Brecha positiva: retiene mejor en partidos con decisivo (proxy agregado).":"Hold con decisivo 79.93% contra 78.93% sin: proxy del partido entero.";}
function renderTable(rows){document.querySelector("#sd-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${r.dec_matches}</td><td class="num">${r.no_dec_matches}</td><td class="num">${pct(r.hold_dec,2)}</td><td class="num">${pct(r.hold_no_dec,2)}</td><td class="num">${r.gap_pp.toFixed(2)}</td><td class="num">${pct(r.win_pct_dec)}</td></tr>`).join("");}
fetch("../data/atp_deciding_serve.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#sd-table",DATA.players,renderTable,"gap_pp");
 document.querySelectorAll('input[name="sd-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#sd-view-note").textContent="No se pudieron cargar los datos.";});
