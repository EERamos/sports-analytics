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
function render(){const v=document.querySelector('input[name="pc-view"]:checked').value;
 if(v==="denom"){bars("#pc-bars",DATA.denominator,"xg_per_100_passes",x=>x.toFixed(2),r=>r.group,r=>"pases="+num(r.passes)+" · tiro "+pct(r.shot_pct)+" · completado "+pct(r.completed_pct));}
 else if(v==="altura"){bars("#pc-bars",DATA.by_height,"xg_per_shot",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · 1er toque "+pct(r.first_time_pct));}
 else if(v==="conv"){bars("#pc-bars",DATA.by_type,"conv_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · goles="+r.goals+" · xG/tiro "+r.xg_per_shot.toFixed(3));}
 else{bars("#pc-bars",DATA.by_type,"xg_per_shot",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · cuota "+pct(r.share)+" · 1er toque "+pct(r.first_time_pct));}
 document.querySelector("#pc-view-note").textContent=v==="denom"?"Por 100 pases: filtrado 3.75 xG, cutback 3.52, centro 2.02.":v==="altura"?"Centro raso 0.191 xG/tiro contra centro alto 0.108; filtrado raso 0.240.":v==="conv"?"Conversión: filtrado 34.9%, cutback 24.1%, centro 16.1%, otro 7.1%.":"Filtrado 0.222 xG/tiro, cutback 0.152, centro 0.129, otro pase clave 0.071.";}
function renderTable(rows){document.querySelector("#pc-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player} <span class="bar-team">${r.team}</span></td><td class="num">${r.key_passes}</td>
 <td class="num">${r.xg_assisted.toFixed(2)}</td><td class="num">${r.xg_per_key.toFixed(3)}</td>
 <td class="num">${r.assists}</td><td class="num">${r.crosses}</td></tr>`).join("");}
fetch("../data/wc2022_shot_assists.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pc-table",d.players,renderTable,"xg_assisted");
 document.querySelectorAll('input[name="pc-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pc-view-note").textContent="No se pudieron cargar los datos.";});
