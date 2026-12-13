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
const num=v=>v.toLocaleString("es");
let DATA=null;
function render(){const v=document.querySelector('input[name="tf-view"]:checked').value;
 if(v==="tiro"){bars("#tf-bars",DATA.by_channel,"shot_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · cuota "+pct(r.share));}
 else if(v==="modo"){bars("#tf-bars",DATA.by_mode,"xg_per_entry",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · tiro "+pct(r.shot_pct));}
 else if(v==="profundidad"){bars("#tf-bars",DATA.by_depth,"xg_per_entry",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · área "+pct(r.box_pct));}
 else if(v==="comparacion"){bars("#tf-bars",DATA.comparison,"xg_per_entry",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · tiro "+pct(r.shot_pct));}
 else{bars("#tf-bars",DATA.by_channel,"xg_per_entry",x=>x.toFixed(4),r=>r.group,r=>"n="+num(r.n)+" · cuota "+pct(r.share)+" · área "+pct(r.box_pct));}
 document.querySelector("#tf-view-note").textContent=v==="tiro"?"Tiro tras entrar: central 20.1%, izquierdo 13.8%, derecho 13.3%.":v==="modo"?"Conducción 0.0292 xG/entrada contra pase 0.0134; recepción, casi nada (n=84).":v==="profundidad"?"Entrar a 90–100 rinde 0.0216; a 100+ baja a 0.0182 pese a 65.0% de toque en área.":v==="comparacion"?"Nacer en el tercio rinde 0.0246; no entrar, ~0.0000 (tiro 0.1%).":"Central 0.0265 xG/entrada con 19.3% de las entradas; bandas 0.0134–0.0153.";}
function renderTable(rows){document.querySelector("#tf-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.team}</td><td class="num">${r.entries_per_match.toFixed(1)}</td>
 <td class="num">${pct(r.central_share)}</td><td class="num">${r.xg_per_entry.toFixed(4)}</td>
 <td class="num">${pct(r.shot_pct)}</td><td class="num">${r.xg_per_match_entries.toFixed(3)}</td></tr>`).join("");}
fetch("../data/wc2022_final_third.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#tf-table",d.teams,renderTable,"xg_per_entry");
 document.querySelectorAll('input[name="tf-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#tf-view-note").textContent="No se pudieron cargar los datos.";});
