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
function render(){const v=document.querySelector('input[name="epos-view"]:checked').value;
 const cfg={pos:[DATA.by_position,"joint_entropy_bits",x=>x.toFixed(3)],len:[DATA.by_length,"joint_entropy_bits",x=>x.toFixed(3)],phases:[DATA.phases,"joint_entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#epos-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" celdas"):("pases "+num(r.passes)+" · condicional "+r.cond_entropy_bits.toFixed(3)+" · acierto "+pct(r.complete_pct,1)));
 document.querySelector("#epos-view-note").textContent={pos:"Pico en el 4º–5º pase: 5.268 bits; 10º+ cierra a 5.130.",len:"Posesión de 1 pase: 4.987 bits y 45.16% de acierto (selección).",phases:"Larga 8+: tarde +0.044 bits vs temprano, acierto −7.06 pp.",corr:"Entropía vs acierto r=0.196 entre 24 celdas de 200+."}[v];}
function renderTable(rows){document.querySelector("#epos-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${fx(r.cond_entropy_bits)}</td><td class="num">${pct(r.complete_pct,1)}</td><td class="num">${fx(r.xt_per_pass,4)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_possession.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#epos-view-table",DATA.cells,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="epos-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#epos-view-note").textContent="No se pudieron cargar los datos.";});
