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
const sgn=(v,d=2)=>(v>=0?"+":"")+v.toFixed(d);
let DATA=null;

function render(){const v=document.querySelector('input[name="re-view"]:checked').value;
 if(v==="age"){bars("#re-bars",DATA.age_exposure,"ret_per_100_player_matches",x=>x.toFixed(2),
   r=>r.band+" años",r=>`${r.ret} retiros · ${r.exposure.toLocaleString("es")} jugador-partidos`);
  document.querySelector("#re-view-note").textContent="Retiros por 100 jugador-partidos empezados, por banda de edad del jugador expuesto.";return;}
 const src={year:DATA.by_year,surface:DATA.by_surface.filter(r=>r.scheduled>100),
            level:DATA.by_level.filter(r=>r.scheduled>100)}[v];
 const labels={Hard:"Dura",Clay:"Arcilla",Grass:"Hierba",G:"Grand Slam",M:"Masters 1000",
               A:"ATP 250/500",D:"Copa Davis",F:"Finales ATP"};
 bars("#re-bars",src,"ret_rate_started",x=>pct(x,2),r=>labels[r.group]||r.group,
  r=>`${r.ret} retiros · ${r.started.toLocaleString("es")} empezados · W/O ${pct(r.wo_rate_scheduled,2)}`);
 document.querySelector("#re-view-note").textContent="Retiros entre partidos empezados; en la sub-etiqueta, walkovers entre programados.";}
function renderTable(rows){document.querySelector("#re-table tbody").innerHTML=rows.map(r=>`<tr>
 <td class="player">${r.player}</td><td class="num">${r.started}</td>
 <td class="num">${r.retirements}</td><td class="num">${r.ret_per_100}</td>
 <td class="num">${r.ret_per_100_shrunk}</td><td class="num">${r.walkovers_conceded}</td></tr>`).join("");}
fetch("../data/atp_retirements.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#re-table",d.players_min100_started,renderTable,"ret_per_100_shrunk");
 document.querySelectorAll('input[name="re-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#re-view-note").textContent="No se pudieron cargar los datos.";});
