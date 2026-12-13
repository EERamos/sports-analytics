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
function render(){const v=document.querySelector('input[name="ad-view"]:checked').value;
 if(v==="altura"){bars("#ad-bars",DATA.height_bands,"ace_pct",x=>pct(x),r=>r.group,r=>"ace-DF/100 "+sgn(r.ace_df_diff_per100)+" · hold "+pct(r.hold_pct));}
 else if(v==="quintiles"){bars("#ad-bars",DATA.quintiles,"ace_pct_t1",x=>pct(x),r=>r.group,r=>"ace% t "+pct(r.ace_pct_t)+" · hold t+1 "+pct(r.hold_pct_t1));}
 else if(v==="anio"){bars("#ad-bars",DATA.by_year,"ace_pct",x=>pct(x),r=>String(r.group),r=>"hold "+pct(r.hold_pct)+" · ace-DF/100 "+sgn(r.ace_df_diff_per100));}
 else{bars("#ad-bars",DATA.by_surface,"ace_pct",x=>pct(x),r=>r.group,r=>"hold "+pct(r.hold_pct)+" · ace-DF/100 "+sgn(r.ace_df_diff_per100));}
 document.querySelector("#ad-view-note").textContent=v==="altura"?"196+ cm: 13.1% aces y 84.4% hold; <180 cm: 4.1% y 74.1%.":v==="quintiles"?"Q5 ace% pasa de 14.2% a 14.0% al año siguiente; Q1, de 3.6% a 4.0%.":v==="anio"?"Ace% anual estable; la persistencia es entre jugadores (r=0.936), no de calendario.":"Hierba 9.7% aces; arcilla 5.4%. Hold: 83.3% contra 76.2%.";}
function renderTable(rows){document.querySelector("#ad-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${r.ht_cm??"—"}</td><td class="num">${num(r.svpt)}</td><td class="num">${pct(r.ace_pct)}</td><td class="num">${sgn(r.ace_df_diff_per100)}</td><td class="num">${pct(r.serve_won_pct)}</td><td class="num">${pct(r.hold_pct)}</td><td class="num">${sgn(r.dominance_index,2)}</td></tr>`).join("");}
fetch("../data/atp_ace_dominance.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ad-table",DATA.players_top,renderTable,"dominance_index");
 document.querySelectorAll('input[name="ad-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ad-view-note").textContent="No se pudieron cargar los datos.";});
