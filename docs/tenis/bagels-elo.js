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
function render(){const v=document.querySelector('input[name="bg-view"]:checked').value;
 if(v==="total"){bars("#ba-bars",DATA.by_gap,"bagel_per_set",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" partidos · favorito gana "+pct(r.fav_win_pct));}
 else if(v==="superficie"){bars("#ba-bars",DATA.by_surface,"bagel_fav_per_set",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · total "+pct(r.bagel_per_set,2));}
 else{bars("#ba-bars",DATA.by_gap,"bagel_fav_per_set",x=>pct(x,2),r=>r.group,r=>"n="+num(r.n)+" · recibe "+pct(r.bagel_dog_per_set,2)+" · breadstick "+pct(r.bread_fav_per_set,2));}
 document.querySelector("#ba-view-note").textContent=v==="total"?"Bagel total en U: 2.63% parejo, 2.00% con brecha 200-299, 2.93% con 300+.":v==="superficie"?"Con brecha 200+, el favorito reparte 2.78% en arcilla y 1.38% en hierba.":"Bagel del favorito: 1.50% por set parejo a 2.74% con brecha 300+. El recibido cae de 1.13% a 0.19%.";}
function renderTable(rows){document.querySelector("#ba-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${num(r.sets)}</td><td class="num">${pct(r.bagel_given_per_set,2)}</td><td class="num">${pct(r.bagel_recv_per_set,2)}</td><td class="num">${pct(r.net_bagel_per_set,2)}</td></tr>`).join("");}
fetch("../data/atp_bagel_elo.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#ba-table",DATA.players,renderTable,"net_bagel_per_set");
 document.querySelectorAll('input[name="bg-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#ba-view-note").textContent="No se pudieron cargar los datos.";});
