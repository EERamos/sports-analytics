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
function renderBars(){const v=document.querySelector('input[name="bp-rank"]:checked').value;
 if(v==="inning"){bars("#bp-bars",DATA.bullpen_share_by_inning,"bullpen_share",
   x=>(100*x).toFixed(0)+"%",r=>"Inning "+r.inning,r=>r.bip.toLocaleString("es")+" BIP");
  document.querySelector("#bp-note").textContent="Cuota del contacto que enfrenta el bullpen por inning.";return;}
 if(v==="teams"){bars("#bp-bars",DATA.teams_bullpen_by_high_lev_xwoba.slice(0,15),"high_lev_xwoba",
   x=>x.toFixed(3),r=>r.team,r=>`${(100*r.high_lev_share).toFixed(0)}% en alta`);
  document.querySelector("#bp-note").textContent="xwOBA permitido al contacto por el bullpen en leverage alta (menor = mejor).";return;}
 bars("#bp-bars",DATA.relievers_min150_bip.slice(0,15),"xwoba_allowed",x=>x.toFixed(3),
   r=>r.pitcher,r=>`${r.team} · ${r.bip} BIP`);
 document.querySelector("#bp-note").textContent="xwOBA permitido al contacto, relevistas 150+ bolas en juego (menor = mejor). Sin ponches en la caché.";}
function renderTable(rows){document.querySelector("#bp-table tbody").innerHTML=rows.slice(0,40).map(r=>`<tr>
 <td class="player">${r.pitcher}</td><td class="team-cell">${r.team}</td>
 <td class="num">${r.bip}</td><td class="num">${r.xwoba_allowed.toFixed(3)}</td>
 <td class="num">${r.high_lev_xwoba!=null?r.high_lev_xwoba.toFixed(3):"—"}</td>
 <td class="num">${(100*r.high_lev_share).toFixed(0)}%</td><td class="num">${(100*r.hr_pct).toFixed(1)}%</td></tr>`).join("");}
fetch("../data/mlb_bullpen_leverage.json").then(r=>r.json()).then(d=>{DATA=d;renderBars();
 const pts=d.relievers_min150_bip.filter(r=>r.high_lev_xwoba!=null&&r.high_lev_bip>=30);
 scatter("#bp-scatter","#bp-tooltip",pts,r=>100*r.high_lev_share,r=>r.high_lev_xwoba,{
  xLabel:"cuota de contacto en leverage alta % →",yLabel:"xwOBA en leverage alta",
  label:r=>`${r.pitcher}: ${(100*r.high_lev_share).toFixed(0)}% en alta, xwOBA ${r.high_lev_xwoba}`,
  text:r=>["Tyler Rogers","Yuki Matsui","Adrian Morejon"].includes(r.pitcher)?r.pitcher.split(" ").slice(-1)[0]:"",
  tip:r=>`<strong>${r.pitcher} (${r.team})</strong><br>xwOBA alta ${r.high_lev_xwoba} · total ${r.xwoba_allowed}<br>${r.high_lev_bip} de ${r.bip} BIP en alta`});
 sortable("#bp-table",d.relievers_min150_bip,renderTable,"xwoba_allowed");
 document.querySelectorAll('input[name="bp-rank"]').forEach(el=>el.addEventListener("change",renderBars));
}).catch(()=>{document.querySelector("#bp-note").textContent="No se pudieron cargar los datos.";});
