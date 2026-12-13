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
const fx=(v,d=3)=>v==null?"—":v.toFixed(d);
const sg=(v,d=2)=>(v>0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="hi-view"]:checked').value;
 const cfg={gaps:[DATA.gaps,"gap_pp",x=>sg(x)+" pp"],
  tourney:[DATA.by_tourney,"hold_pct",x=>pct(x,1)],
  players:[DATA.players.slice(0,12).concat(DATA.players.slice(-8)),"hold_gap_pp",x=>sg(x)+" pp"],
  corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#hi-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,
  r=>v==="gaps"?("indoor "+pct(r.indoor_value,2)+" · outdoor "+pct(r.outdoor_value,2))
   :v==="tourney"?(r.cohort+" · "+num(r.matches_tourney)+" partidos · ace "+pct(r.ace_pct,1))
   :v==="players"?("hold indoor "+pct(r.hold_indoor,1)+" · outdoor "+pct(r.hold_outdoor,1))
   :("n="+r.players+" jugadores"));
 document.querySelector("#hi-view-note").textContent={
  gaps:"Hold +1.79 pp indoor; ace +0.41; doble falta -0.64; resto -0.97 (proxy declarado).",
  tourney:"Tour Finals 84.65% de hold; Zhuhai 77.44% cierra (50+ partidos).",
  players:"Brechas extremas de hold por jugador (1,000+ puntos por cohorte): ruido con señal.",
  corr:"Ace indoor vs outdoor r=0.948; hold r=0.776 (133 jugadores)."}[v];}
function renderTable(rows){document.querySelector("#hi-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.tourney} (${r.cohort})</td><td class="num">${num(r.matches_tourney)}</td><td class="num">${pct(r.hold_pct,2)}</td><td class="num">${pct(r.ace_pct,2)}</td><td class="num">${pct(r.df_pct,2)}</td><td class="num">${pct(r.return_won_pct,2)}</td></tr>`).join("");}
fetch("../data/atp_style_indoor_proxy_cohorts.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#hi-view-table",DATA.by_tourney,renderTable,"hold_pct");
 document.querySelectorAll('input[name="hi-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#hi-view-note").textContent="No se pudieron cargar los datos.";});
