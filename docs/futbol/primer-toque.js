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
function render(){const v=document.querySelector('input[name="pt-view"]:checked').value;
 if(v==="banda"){bars("#pt-bars",DATA.by_band,"gmxg_per100",x=>sgn(x),r=>r.group,r=>"n="+num(r.n)+" · goles="+r.goals+" · xG/tiro "+r.xg_per_shot.toFixed(3));}
 else if(v==="tecnica"){bars("#pt-bars",DATA.by_technique,"gmxg_per100",x=>sgn(x),r=>r.group,r=>"n="+num(r.n)+" · xG/tiro "+r.xg_per_shot.toFixed(3)+" · presión "+pct(r.under_pressure_pct));}
 else if(v==="conv"){bars("#pt-bars",DATA.by_band,"conv_pct",x=>pct(x),r=>r.group,r=>"n="+num(r.n)+" · goles="+r.goals);}
 else{bars("#pt-bars",DATA.by_group,"xg_per_shot",x=>x.toFixed(3),r=>r.group,r=>"n="+num(r.n)+" · cuota "+pct(r.share)+" · goles-xG/100 "+sgn(r.gmxg_per100));}
 document.querySelector("#pt-view-note").textContent=v==="banda"?"xG .35+ primer toque +13.69/100 (28/41); xG<.05 primer toque −1.61/100 (2/158).":v==="tecnica"?"Media volea controlada −2.90/100 (77 tiros); volea primer toque +2.95/100.":v==="conv"?"Conversión por banda: en .35+ primer toque 68.3% contra 46.9% controlado.":"xG/tiro: primer toque 0.135, controlado 0.078.";}
function renderTable(rows){document.querySelector("#pt-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player} <span class="bar-team">${r.team}</span></td><td class="num">${r.shots}</td>
 <td class="num">${pct(r.ft_share)}</td><td class="num">${r.ft_goals}</td>
 <td class="num">${r.ft_xg.toFixed(2)}</td><td class="num">${sgn(r.gmxg_per100)}</td></tr>`).join("");}
fetch("../data/wc2022_first_time.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#pt-table",d.players,renderTable,"ft_share");
 document.querySelectorAll('input[name="pt-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#pt-view-note").textContent="No se pudieron cargar los datos.";});
