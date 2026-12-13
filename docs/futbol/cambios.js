"use strict";
/* Segundo saque ATP. Datos: data/atp_second_serve.json */

function bars(el,rows,key,fmt,nameFn,subFn){const vals=rows.map(r=>r[key]).filter(v=>v!=null);
 const lo=Math.min(0,...vals),hi=Math.max(0,...vals),span=hi-lo||1;
 document.querySelector(el).innerHTML=rows.map(r=>{const v=r[key];
  const left=((Math.min(0,v)-lo)/span)*100,width=(Math.abs(v)/span)*100;
  return `<div class="bar-row"><span class="bar-name">${nameFn(r)}<span class="bar-team">${subFn(r)}</span></span>
  <span class="bar-track"><span class="bar-fill${v<0?" neg":""}" style="left:${left}%;width:${width}%"></span>
  ${lo<0?`<span class="bar-zero" style="left:${((0-lo)/span)*100}%"></span>`:""}</span>
  <span class="bar-val">${fmt(v)}</span></div>`;}).join("");}
function scatter(svgSel,tipSel,rows,xFn,yFn,opts){const svg=document.querySelector(svgSel),tip=document.querySelector(tipSel);
 const W=1200,H=svg.viewBox.baseVal.height,m={l:90,r:40,t:44,b:76};
 let x0=Math.min(...rows.map(xFn)),x1=Math.max(...rows.map(xFn)),y0=Math.min(...rows.map(yFn)),y1=Math.max(...rows.map(yFn));
 const px=(x1-x0)*.06||1,py=(y1-y0)*.1||1;x0-=px;x1+=px;y0-=py;y1+=py;
 if(opts.yZero){y0=Math.min(y0,0);y1=Math.max(y1,0);}
 const X=v=>m.l+((v-x0)/(x1-x0))*(W-m.l-m.r),Y=v=>H-m.b-((v-y0)/(y1-y0))*(H-m.t-m.b);
 let html=`<text x="${W-m.r}" y="${H-22}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="17">${opts.xLabel}</text>
 <text x="24" y="${m.t-12}" font-family="IBM Plex Mono,monospace" font-size="17">${opts.yLabel}</text>`;
 if(opts.yZero)html+=`<line x1="${m.l}" x2="${W-m.r}" y1="${Y(0)}" y2="${Y(0)}" stroke="#1a1712" stroke-width="1.5"/>`;
 rows.forEach((r,i)=>{html+=`<g class="pt" tabindex="0" role="img" data-i="${i}" aria-label="${opts.label(r)}">
  <circle cx="${X(xFn(r))}" cy="${Y(yFn(r))}" r="${opts.radius?opts.radius(r):8}" fill="${opts.fill?opts.fill(r):"#c8102e"}" fill-opacity="0.78" stroke="#1a1712"/></g>`;
  if(opts.text&&opts.text(r))html+=`<text x="${X(xFn(r))+12}" y="${Y(yFn(r))+5}" font-size="16.5" font-family="Newsreader,serif">${opts.text(r)}</text>`;});
 svg.innerHTML=html;
 svg.querySelectorAll(".pt").forEach(g=>{const r=rows[Number(g.dataset.i)];
  const show=()=>{tip.innerHTML=opts.tip(r);const wrap=svg.parentElement.getBoundingClientRect();tip.hidden=false;
   tip.style.left=Math.min(wrap.width-290,Math.max(4,(X(xFn(r))/W)*wrap.width+10))+"px";
   tip.style.top=Math.max(4,(Y(yFn(r))/H)*wrap.height-12)+"px";};
  g.addEventListener("mouseenter",show);g.addEventListener("focus",show);g.addEventListener("click",show);
  g.addEventListener("mouseleave",()=>{tip.hidden=true;});g.addEventListener("blur",()=>{tip.hidden=true;});});}
function sortable(tableSel,rows,render,defaultKey){let key=defaultKey,dir=-1;
 const draw=()=>render(rows.slice().sort((a,b)=>dir*(((a[key]??-Infinity))-((b[key]??-Infinity)))));
 document.querySelectorAll(tableSel+" th.sortable").forEach(th=>{th.addEventListener("click",()=>{
  if(key===th.dataset.key)dir*=-1;else{key=th.dataset.key;dir=-1;}draw();});});draw();}


let DATA=null;
const LABELS={perdiendo:"Perdiendo",empatado:"Empatado",ganando:"Ganando",todos:"Todos"};
function render(){const v=document.querySelector('input[name="cb-view"]:checked').value;
 if(v==="timing"){bars("#cb-bars",DATA.timing_buckets_15min,"subs",x=>x,r=>r.bucket+"′",()=>"cambios");
  document.querySelector("#cb-note").textContent="Cambios por franja de 15 minutos: el pico es 60–74′ (225).";return;}
 const rows=["perdiendo","empatado","ganando","todos"].map(k=>({label:LABELS[k],
   excess:DATA.excess_vs_baseline[k],delta:DATA.impact_15min_50_85[k].delta,
   n:DATA.impact_15min_50_85[k].n,base:DATA.baseline_grid_50_85[k].delta}));
 bars("#cb-bars",rows,v,x=>(x>=0?"+":"")+x.toFixed(3),r=>r.label,
   r=>`n=${r.n} · base ${r.base>=0?"+":""}${r.base.toFixed(3)}`);
 document.querySelector("#cb-note").textContent=v==="excess"
  ?"Exceso = delta tras cambio (50–85′) menos delta de la rejilla base, mismo estado."
  :"Delta bruto tras cambio sin corregir por efecto marcador: compáralo con la base.";}
function renderTable(rows){document.querySelector("#cb-table tbody").innerHTML=rows.slice(0,25).map(r=>`<tr>
 <td class="player">${r.player}</td><td class="team-cell">${r.team}</td>
 <td class="num">${r.entries}</td><td class="num">${r.shots}</td>
 <td class="num">${r.xg.toFixed(2)}</td><td class="num">${r.goals}</td></tr>`).join("");}
fetch("../data/wc2022_substitutions.json").then(r=>r.json()).then(d=>{DATA=d;render();
 sortable("#cb-table",d.substitutes_by_goals,renderTable,"goals");
 document.querySelectorAll('input[name="cb-view"]').forEach(el=>el.addEventListener("change",render));
}).catch(()=>{document.querySelector("#cb-note").textContent="No se pudieron cargar los datos.";});
