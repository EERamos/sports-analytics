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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);

let DATA=null;
function render(){const v=document.querySelector('input[name="ln-view"]:checked').value;
 if(v==="contexto"){bars("#ln-bars",DATA.context,"corr",x=>x.toFixed(3),r=>r.group,r=>"pares="+num(r.pairs)+" · pendiente "+r.slope.toFixed(3));}
 else if(v==="quintiles"){bars("#ln-bars",DATA.quintiles,"share_half2",x=>pct(x),r=>r.group,r=>"mitad 1 "+pct(r.share_half1)+" · bateadores "+r.batters);}
 else if(v==="cuota"){bars("#ln-bars",DATA.by_bb_type,"share",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · hit "+pct(r.hit_pct)+" · EV "+r.ev_mean.toFixed(1));}
 else{bars("#ln-bars",DATA.by_bb_type,"xwoba",x=>x.toFixed(3),r=>r.group,r=>"cuota "+pct(r.share)+" · hit "+pct(r.hit_pct)+" · ángulo "+r.la_mean.toFixed(1)+"°");}
 document.querySelector("#ln-view-note").textContent=v==="contexto"?"Línea persiste r=0.198; rodado r=0.668 y EV r=0.781. Encoger ~78%.":v==="quintiles"?"Q5 línea: 28.8% en mitad 1 -> 25.3% en mitad 2; Q1: 19.5% -> 23.4%.":v==="cuota"?"Línea 23.8% del contacto; rodado 41.8%, fly 27.0%, popup 7.4%.":"Línea xwOBA 0.640 y 62.4% hit: el contacto que más paga, el que menos persiste.";}
function renderTable(rows){document.querySelector("#ln-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.batter}</td><td class="num">${r.bip}</td><td class="num">${pct(r.line_share)}</td><td class="num">${pct(r.share_half1)}</td><td class="num">${pct(r.share_half2)}</td><td class="num">${r.xwoba.toFixed(3)}</td></tr>`).join("");}
fetch("../data/mlb_line_drive.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ln-table",DATA.batters_top,renderTable,"line_share");
 document.querySelectorAll('input[name="ln-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ln-view-note").textContent="No se pudieron cargar los datos.";});
