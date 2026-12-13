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
function render(){const v=document.querySelector('input[name="epp-view"]:checked').value;
 const cfg={band:[DATA.by_band,"joint_entropy_bits",x=>x.toFixed(3)],first:[DATA.first_pass_only,"joint_entropy_bits",x=>x.toFixed(3)],long:[DATA.long_only,"joint_entropy_bits",x=>x.toFixed(3)],origin:[DATA.cells_origin,"joint_entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#epp-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):("pases "+num(r.passes)+" · acierto "+pct(r.complete_pct,1)+" · xT/pase "+fx(r.xt_per_pass,4)));
 document.querySelector("#epp-view-note").textContent={band:"Chico 4.500 bits; pico 120–200 con 5.295; grande 5.261.",first:"Solo 1º pase: pico 120–200 (5.284), grande 4.852 bits.",long:"3+ pases: grande menos chico +0.962 bits.",origin:"Naciendo en ataque, chico vale 2.587 bits; grande 5.168.",corr:"Perímetro mediano vs entropía r=0.761 entre 5 bandas."}[v];}
function renderTable(rows){document.querySelector("#epp-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${pct(r.complete_pct,1)}</td><td class="num">${fx(r.xt_per_pass,4)}</td><td class="num">${pct(r.shot_possession_pct,1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_possession_perimeter.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#epp-view-table",DATA.cells_origin,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="epp-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#epp-view-note").textContent="No se pudieron cargar los datos.";});
