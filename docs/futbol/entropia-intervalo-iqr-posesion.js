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
const fx=(v,d=3)=>v==null?"-":v.toFixed(d);
const sg=(v,d=2)=>v==null?"-":(v>0?"+":"")+v.toFixed(d);
let DATA=null;
function render(){const v=document.querySelector('input[name="eiqr-view"]:checked').value;
 const cfg={group:[DATA.by_share_group,"joint_entropy_bits",x=>x.toFixed(3)],fine:[DATA.fine_bands,"joint_entropy_bits",x=>x.toFixed(3)],nosingle:[DATA.no_single_groups,"joint_entropy_bits",x=>x.toFixed(3)],first:[DATA.first_pass_only,"joint_entropy_bits",x=>x.toFixed(3)],long:[DATA.longposs_only,"joint_entropy_bits",x=>x.toFixed(3)],corr:[DATA.correlations,"r",x=>"r="+x.toFixed(3)]}[v];
 bars("#eiqr-view-bars",cfg[0],cfg[1],cfg[2],r=>r.group,r=>v==="corr"?("n="+r.groups+" grupos"):("pases "+num(r.passes)+" · acierto "+pct(r.complete_pct,1)+" · tiro "+pct(r.shot_possession_pct,1)));
 document.querySelector("#eiqr-view-note").textContent={group:"<0.5 s: 5.179; [0.5,1.5) 5.223; [1.5,3) 5.231; ≥3 s 5.312 bits.",fine:"Banda fina (0,0.5) marca 5.087 bits; IQR 0 marca 5.118 con la mecánica.",nosingle:"Sin posesiones de 1 pase: banda <0.5 s baja a 5.132 bits.",first:"Solo 1º pase por banda de IQR del intervalo.",long:"Posesión 5+ pases: entropía 5.068 en <0.5 s (191 posesiones) y 5.302 en ≥3 s.",corr:"Mediana de IQR vs entropía r=0.920 (6 bandas finas, mecánica declarada)."}[v];}
function renderTable(rows){document.querySelector("#eiqr-view-table tbody").innerHTML=rows.map(r=>`<tr><td class="player">${r.group}</td><td class="num">${num(r.passes)}</td><td class="num">${fx(r.joint_entropy_bits)}</td><td class="num">${pct(r.complete_pct,1)}</td><td class="num">${fx(r.xt_per_pass,4)}</td><td class="num">${pct(r.shot_possession_pct,1)}</td></tr>`).join("");}
fetch("../data/wc2022_pass_entropy_possession_interval_iqr.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#eiqr-view-table",DATA.by_share_group,renderTable,"joint_entropy_bits");
 document.querySelectorAll('input[name="eiqr-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#eiqr-view-note").textContent="No se pudieron cargar los datos.";});
