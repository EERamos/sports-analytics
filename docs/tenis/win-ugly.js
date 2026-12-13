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
function render(){const v=document.querySelector('input[name="wu-view"]:checked').value;
 if(v==="tpw"){bars("#wu-bars",DATA.quintiles_tpw,"win_pct",x=>pct(x),r=>r.group+" puntos",r=>"puntos "+pct(r.tpw_pct)+" · siguiente "+pct(r.next_win_pct));}
 else if(v==="indice"){bars("#wu-bars",DATA.quintiles_index,"next_win_pct",x=>pct(x),r=>r.group+" índice",r=>"índice "+(100*r.index).toFixed(1)+" pp · victorias "+pct(r.win_pct));}
 else if(v==="superficie"){bars("#wu-bars",DATA.surfaces,"winner_fewer_points_pct",x=>pct(x,2),r=>r.group,r=>"n="+num(r.matches));}
 else{bars("#wu-bars",DATA.winner_tpw_dist,"share",x=>pct(x),r=>r.group,r=>"n="+num(r.n));}
 document.querySelector("#wu-view-note").textContent=v==="tpw"?"Q5 de puntos gana 70.1% y 67.6% al año siguiente; Q1, 36.4% y 43.9%.":v==="indice"?"El quintil más win ugly gana 53.6% al año siguiente; el menos, 52.4%: casi nada.":v==="superficie"?"Hierba 5.21% de victorias con menos puntos; arcilla 4.24%.":"4.84% de partidos se ganan con menos puntos; mediana del ganador 54.5%.";}
function renderTable(rows){document.querySelector("#wu-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.player}</td><td class="num">${r.matches}</td><td class="num">${pct(r.win_pct)}</td><td class="num">${pct(r.tpw_pct)}</td><td class="num">${pct(r.expected_win_pct)}</td><td class="num">${(100*r.win_ugly_index>=0?"+":"")+(100*r.win_ugly_index).toFixed(1)} pp</td></tr>`).join("");}
fetch("../data/atp_win_ugly.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#wu-table",DATA.players_efficient.concat(DATA.players_inefficient),renderTable,"win_ugly_index");
 document.querySelectorAll('input[name="wu-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#wu-view-note").textContent="No se pudieron cargar los datos.";});
