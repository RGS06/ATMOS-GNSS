const $=id=>document.getElementById(id),all=q=>[...document.querySelectorAll(q)],get=async url=>(await fetch('./'+(url.endsWith('.json')?url:url+'.json'))).json()
const teal='#4fe4d0',purple='#ae9bff',gold='#ffc177',blue='#72afff',names={IISC:'Bengaluru',HYDE:'Hyderabad',LCK4:'Lucknow',SHLG:'Shillong',BANG:'Bengaluru',UDPI:'Udupi',KCHI:'Korchi',NASK:'Nashik',ATBM:'Athani',KRSO:'Karmala'}
const refs=['IISC','HYDE','LCK4','SHLG'],titles=['Atmospheric overview','Regional estimates','Seasonal patterns','Model validation','RINEX accuracy'],fmt=(v,n=2)=>Number(v).toFixed(n),pct=v=>fmt(v*100,1)+'%',unit=' <span>mm</span>',opt=(arr,val,fn=x=>x)=>arr.map(x=>'<option value="'+x+'" '+(x==val?'selected':'')+'>'+fn(x)+'</option>').join('')
const layout={paper_bgcolor:'transparent',plot_bgcolor:'transparent',font:{family:'Segoe UI, Arial',size:11,color:'#a4b8d2'},hovermode:'x unified',hoverlabel:{bgcolor:'#0a1728',font:{color:'white'}},margin:{t:12,b:35,l:37,r:14},showlegend:false}
function plot(id,traces,extra={}){
 const axis={gridcolor:'#25354b',zeroline:false,fixedrange:true,automargin:true}
 Plotly.react($(id),traces,{...layout,xaxis:{...axis,showgrid:false},yaxis:{...axis},...extra},{responsive:true,displayModeBar:false,scrollZoom:false,displaylogo:false})
}
const line=(x,y,name,color,fill=false)=>({x,y,name,type:'scatter',mode:'lines',connectgaps:false,line:{color,width:2.2},fill:fill?'tozeroy':'none',fillcolor:'rgba(79,228,208,.07)',hovertemplate:'%{y:.2f} mm<extra></extra>'})
const legend=items=>'<div class="legend">'+items.map(([a,b])=>'<span><i style="background:'+b+'"></i>'+a+'</span>').join('')+'</div>'
const metric=(a,b,c,color='')=>'<div class="metric"><small>'+a+'</small><div class="value" style="color:'+color+'">'+b+'</div><small>'+c+'</small></div>'
const table=(head,rows)=>'<table><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
let m,sites,monthly,regions,cache={},page=0,code='IISC',est='BANG',month='2025-07',lead=1,selected=Date.UTC(2026,5,8,6),timer,epoch=0
let center,zoom=1,drag=null,proj,terrain=new Image()
const canvas=$('land'),ctx=canvas.getContext('2d')
function prepare(){
 let src=document.createElement('canvas');src.width=1800;src.height=1500
 let c=src.getContext('2d');c.drawImage(terrain,0,0)
 let image=c.getImageData(0,0,1800,1500),d=image.data
 for(let i=0;i<d.length;i+=4){
  let v=d[i],sea=v===106,k=v-140
  d[i]=sea?7:25+.55*k;d[i+1]=sea?22:59+.85*k;d[i+2]=sea?39:79+.92*k
 }
 c.putImageData(image,0,0);terrain=src
}
function resetMap(){center=page===1?[77.3,16.9]:[84.2,20.4];zoom=1;draw()}
function draw(){
 if(page===4)return
 if(page>1||!center||!sites)return
 const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return
 const a=page===1,scale=Math.min(w/(a?14:31),h/(a?15:30))*zoom
 proj=scale
 const x=lon=>w/2+(lon-center[0])*scale,y=lat=>h/2-(lat-center[1])*scale
 canvas.width=w*2;canvas.height=h*2;ctx.scale(2,2)
 ctx.drawImage(terrain,x(50),y(45),60*scale,50*scale)
 ctx.strokeStyle='rgba(148,204,224,.11)';ctx.lineWidth=.7;ctx.beginPath()
 for(let n=0;n<=120;n+=a?2:5){ctx.moveTo(x(n),0);ctx.lineTo(x(n),h);ctx.moveTo(0,y(n));ctx.lineTo(w,y(n))}ctx.stroke()
 const fade=ctx.createRadialGradient(w/2,h/2,0,w/2,h/2,Math.max(w,h)*.7);fade.addColorStop(0,'#06122400');fade.addColorStop(1,'#040b19ad');ctx.fillStyle=fade;ctx.fillRect(0,0,w,h)
 ctx.fillStyle='#88afc58a';ctx.font='italic 12px Georgia';ctx.textAlign='center'
 ctx.fillText('Arabian Sea',x(a?72.4:72.1),y(a?15:16));ctx.fillText('Bay of Bengal',x(88.7),y(15))
 $('pins').innerHTML=''
 for(const s of sites.filter(s=>refs.includes(s.site_code)!==a)){
  let k=s.site_code,active=k===(a?est:code),b=document.createElement('button')
  b.className='pin '+(active?'active ':'')+(a?'est ':'')+((a?['NASK','UDPI','KRSO']:['IISC','HYDE','LCK4']).includes(k)||x(s.lon)>w-100?' west':'')
  b.style.left=x(s.lon)+'px';b.style.top=y(s.lat)+'px'
  b.innerHTML='<span>'+k+'</span>';b.title=names[k]+' · '+(a?fmt(regions[month][k])+' mm estimated':'GNSS reference')
  b.onclick=()=>{if(a){est=k;region()}else{code=k;render(false)}}
  $('pins').appendChild(b)
  if(active)$('coords').textContent=fmt(s.lat,3)+'° N   '+fmt(s.lon,3)+'° E'
 }
}
$('plus').onclick=()=>{zoom=Math.min(zoom*1.35,5);draw()}
$('minus').onclick=()=>{zoom=Math.max(zoom/1.35,.8);draw()}
$('reset').onclick=resetMap
$('surface').onpointerdown=e=>{if(e.target.closest('button'))return;drag=[e.clientX,e.clientY,...center];e.currentTarget.setPointerCapture(e.pointerId)}
$('surface').onpointermove=e=>{if(!drag)return;center=[Math.max(65,Math.min(97,drag[2]-(e.clientX-drag[0])/proj)),Math.max(7,Math.min(34,drag[3]+(e.clientY-drag[1])/proj))];draw()}
$('surface').onlostpointercapture=()=>drag=null
function cards(){
 return '<div class="grid">'+[['Retrieval RMSE',fmt(m.regional.rmse)+unit,'Against NGL · 26,407 station-hours'],['1 h forecast skill',pct(1-m.forecast[1].ai.rmse/m.forecast[1].persistence.rmse),'RMSE reduction vs persistence'],['Rain average precision',fmt(m.rain.regional.ap,3),'Weather only · '+fmt(m.rain.weather.ap,3)],['Unseen-site RMSE',fmt(m.unseen.rmse)+unit,'Four held-out reference stations']].map(([a,b,c])=>'<article><div class="micro">'+a.toUpperCase()+'</div><div class="value">'+b+'</div><small>'+c+'</small></article>').join('')+'</div>'
}
function stop(){clearInterval(timer);timer=null;if($('play'))$('play').textContent='▶'}
const stamp=ms=>new Date(ms).toISOString().slice(0,16).replace('T',' ')
async function overview(idx){
 $('mapName').textContent='GNSS reference network';$('mapSub').textContent='4 stations  /  Select a marker'
 $('tools').innerHTML='<select id="station" aria-label="Reference station">'+opt(refs,code,k=>names[k]+' · '+k)+'</select><div class="segments">'+[1,3,6].map(h=>'<button class="'+(h==lead?'on':'')+'">'+h+' h</button>').join('')+'</div>'
 $('station').onchange=e=>{code=e.target.value;render()}
 all('.segments button').forEach(b=>b.onclick=()=>{lead=parseInt(b.textContent);render(false)})
 $('detail').innerHTML=cards()+'<div class="note">Archived research replay · 2024 temperature calibration, 2025 training, partial 2026 evaluation. Publication latency is unknown. No live alerts.</div>'
 const k=code
 if(!cache[k])cache[k]=await get(k)
 if(idx!==epoch)return
 const rr=cache[k],fc='forecast_'+lead,ac='actual_'+lead,valid=rr.filter(r=>r[fc]!=null&&r.rain_mm!=null)
 let i=valid.reduce((best,r,j)=>Math.abs(Date.parse(r.time)-selected)<Math.abs(Date.parse(valid[best].time)-selected)?j:best,0)
 $('focus').innerHTML='<div class="row"><h2>'+names[k]+' <small> / '+k+'</small></h2><span class="pill">◷ &nbsp; HISTORICAL REPLAY</span></div><div class="metrics" id="values"></div><div class="row"><h3>Column water · mm</h3>'+legend([['Retrieved at target',teal],['AI +'+lead+' h',purple]])+'</div><div class="plot" id="plot"></div><div class="timeline"><button id="play" class="solid" aria-label="Play or pause replay">▶</button><button id="prev" aria-label="Previous issue">‹</button><input type="range" id="hour" min="0" max="'+(valid.length-1)+'" value="'+i+'" aria-label="Eligible forecast issue"><button id="next" aria-label="Next issue">›</button><time id="date"></time></div><div class="note" id="context"></div>'
 const lookup=new Map(rr.map(r=>[Date.parse(r.time),r]))
 function update(){
  i=+$('hour').value;const r=valid[i];selected=Date.parse(r.time)
  $('date').textContent=stamp(selected)+' UTC'
  $('values').innerHTML=metric('Current PWV',fmt(r.pwv_india_mm)+unit,'Regional retrieval',teal)+metric('Forecast +'+lead+' h',fmt(r[fc])+unit,'Retrieved '+fmt(r[ac])+' mm',purple)+metric('6 h rain score',pct(r.rain_regional),'Actual '+fmt(r.rain_mm,1)+' mm',gold)
  let times=Array.from({length:169},(_,j)=>selected+(j-84)*3600000),x=times.map(stamp)
  let traces=[line(x,times.map(t=>lookup.get(t)?.[ac]??null),'Retrieved',teal),line(x,times.map(t=>lookup.get(t)?.[fc]??null),'AI',purple)]
  traces[1].line.dash='dot'
  traces.push({x:[stamp(selected)],y:[r[fc]],mode:'markers',marker:{size:9,color:purple,line:{color:'white',width:1.5}},hoverinfo:'skip'})
  plot('plot',traces,{shapes:[{type:'line',xref:'x',yref:'paper',x0:stamp(selected),x1:stamp(selected),y0:0,y1:1,line:{color:'#becadc88',width:1,dash:'dot'}}]})
  $('context').textContent='7 days by issue time (UTC) · Rain event ≥2 mm in 6 h. Uncalibrated score. Playback skips unavailable issues.'
 }
 function step(n){$('hour').value=(i+n+valid.length)%valid.length;update()}
 $('hour').oninput=()=>{stop();update()};$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1)
 $('play').onclick=()=>{if(timer)return stop();$('play').textContent='Ⅱ';timer=setInterval(()=>step(1),900)}
 update()
}
function region(){
 $('mapName').textContent='Region 2 · SoI locations';$('mapSub').textContent='6 sites  /  Weather estimates'
 $('tools').innerHTML='<label for="month">Month</label><select id="month">'+opt(Object.keys(regions).sort(),month)+'</select>'
 $('month').onchange=e=>{month=e.target.value;region()}
 let data=regions[month],order=Object.keys(data).sort((a,b)=>data[b]-data[a])
 $('focus').innerHTML='<div class="row"><h2>'+names[est]+' · '+est+'</h2><span class="pill amber">ESTIMATE ONLY</span></div><div class="value" style="color:'+gold+'">'+fmt(data[est])+unit+'</div><small>Mean estimated PWV · '+month+(month==='2026-12'?' (partial)':'')+'</small><div class="list">'+order.map(k=>'<button class="'+(k===est?'on':'')+'" data-site="'+k+'">'+k+'<div class="track"><div style="width:'+Math.min(100,data[k]/80*100)+'%"></div></div><b>'+fmt(data[k])+' mm</b></button>').join('')+'</div><p>Weather, calendar and location drive these estimates. No SoI receiver observations were available for local validation.</p>'
 all('.list button').forEach(b=>b.onclick=()=>{est=b.dataset.site;region()})
 $('detail').innerHTML='<article class="panel"><div class="row"><h2>Monthly estimates · mm</h2>'+legend([[est,gold],['Other sites',blue]])+'</div><div class="plot" id="regional"></div><p>Click a station or a bar to highlight its record. December 2026 is partial. Includes model fitting years.</p></article>'
 const x=Object.keys(regions).sort()
 plot('regional',order.sort((a,b)=>(a===est)-(b===est)).map(k=>({...line(x,x.map(t=>regions[t][k]),k,k===est?gold:blue),opacity:k===est?1:.4})))
 draw()
}
function seasonal(){
 $('tools').innerHTML='<select id="seasonSite" aria-label="Station">'+opt(refs,code,k=>names[k]+' · '+k)+'</select>'
 $('seasonSite').onchange=e=>{code=e.target.value;seasonal()}
 $('detail').innerHTML='<article class="panel"><div class="row"><h2>Monthly GNSS-derived PWV · mm</h2>'+legend(refs.map((k,i)=>[k,[teal,purple,gold,blue][i]]))+'</div><div class="plot tall" id="seasons"></div><p>Months below 90% coverage appear as gaps. Select a station to highlight its seasonal record.</p></article><article class="panel"><h2>'+names[code]+' · monthly observation coverage</h2><div class="plot" id="coverage"></div><p>In January and July 2025, mean PWV was 14.2 and 71.0 mm at Lucknow, versus 19.6 and 43.9 mm at Bengaluru. These seasonal differences do not establish a climate trend.</p></article>'
 const months=Array.from({length:36},(_,i)=>new Date(Date.UTC(2024,i,1)).toISOString().slice(0,7))
 const series=k=>months.map(t=>monthly.find(r=>r.site_code===k&&r.month===t))
 plot('seasons',refs.map((k,i)=>({...line(months,series(k).map(r=>r&&+r.coverage>=.9?+r.mean:null),k,[teal,purple,gold,blue][i]),mode:'lines+markers',marker:{size:5},opacity:k===code?1:.42})))
 let y=series(code).map(r=>r?+r.coverage*100:null)
 plot('coverage',[{type:'bar',x:months,y,marker:{color:y.map(v=>v>=90?teal:gold)},hovertemplate:'%{y:.1f}%<extra></extra>'}],{yaxis:{range:[0,105],ticksuffix:'%',gridcolor:'#26364b',fixedrange:true}})
}
function validation(){
 $('tools').innerHTML='<a href="./metrics.json" download class="outline">↓ &nbsp; Metrics JSON</a>'
 $('detail').innerHTML=cards()+'<div class="split"><article class="panel"><div class="row"><h2>Forecast RMSE · mm</h2>'+legend([['AI',teal],['Persistence',purple]])+'</div><div id="bars" class="plot"></div><p>Identical evaluation windows. Forecast inputs include India-calibrated PWV, lags and changes. Forecasts target subsequent regional retrievals.</p></article><article class="panel"><h2>Leave-one-station-out test</h2>'+table(['Held out','Hours','RMSE (mm)','Bias (mm)'],Object.entries(m.loso).map(([k,v])=>[k,v.n,fmt(v.rmse),fmt(v.bias)]))+'<p>Both temperature calibration and spatial training exclude the held-out site. Seen-site RMSE '+fmt(m.seen.rmse)+' mm versus '+fmt(m.unseen.rmse)+' mm unseen.</p></article><article class="panel"><h2>Rainfall · next 6 hours</h2>'+table(['Feature set','ROC AUC','Avg precision','Brier'],['weather','regional'].map((k,i)=>[i?'With regional PWV':'Weather',...['auc','ap','brier'].map(a=>fmt(m.rain[k][a],4))]))+'<p>Archive precipitation ≥2 mm · '+m.rain.test.toLocaleString()+' windows · '+pct(m.rain.rate)+' positive. Lower Brier scores indicate smaller probability errors. Independent gauge confirmation remains unavailable.</p></article><article class="panel"><h2>Delay to PWV · IISC calculator</h2>'+[['z','ZTD (mm)',1800,3000,2320],['p','Pressure (hPa)',500,1100,910],['t','Air temp (°C)',-50,65,25]].map(([id,l,min,max,v])=>'<div class="control"><label for="'+id+'">'+l+'</label><input type="range" id="'+id+'" min="'+min+'" max="'+max+'" value="'+v+'"><output id="'+id+'out"></output></div>').join('')+'<h3 class="accent" id="calc"></h3><p>Illustrative calculation at 843.7 m. Regional versus Bevis RMSE '+fmt(m.regional.rmse,3)+' vs '+fmt(m.bevis.rmse,3)+' mm. Both share NGL total delay with the reference.</p></article></div><article class="panel"><h2>Experiment design</h2><p>Fit weighted temperature on 2024 only. Train in 2025 with 25 continuous hours of history for time-series models. Score 2026 windows with no cross-year targets. Issue time follows the completed GNSS hour. Rain intervals begin at issue. No gap filling. The test period was previously examined and delivery latency remains unknown. This is retrospective research.</p></article>'
 plot('bars',['ai','persistence'].map((k,i)=>({type:'bar',name:i?'Persistence':'AI',x:['1 h','3 h','6 h'],y:[1,3,6].map(h=>m.forecast[h][k].rmse),marker:{color:i?purple:teal},text:[1,3,6].map(h=>fmt(m.forecast[h][k].rmse,3)),textposition:'outside',cliponaxis:false,hovertemplate:'%{y:.3f} mm<extra></extra>'})),{bargap:.4,yaxis:{range:[0,4.3],gridcolor:'#25354b',fixedrange:true}})
 function calc(){
 const [z,p,t]=['z','p','t'].map(id=>+($(id+'out').textContent=$(id).value))
 const wet=z-2.2768*p/(1-.00266*Math.cos(26.0424*Math.PI/180)-.00028*.8437),[a,b]=m.calibration_slope_intercept,tm=b+a*(t+273.15)
 $('calc').textContent=wet<0?'Negative wet delay · check inputs':'PWV  '+fmt(wet*1e5/(461.495*(22.1+373900/tm)))+' mm'
 }
 all('.control input').forEach(el=>el.oninput=calc);calc()
}
async function render(reset=true){
 stop();const idx=++epoch
 $('title').textContent=titles[page]
 all('nav button').forEach((b,i)=>{b.classList.toggle('on',i===page);b.setAttribute('aria-pressed',i===page)})
 $('network').hidden=page>1;$('network').classList.toggle('regional',page===1)
 if(page===4)$('network').hidden=true
 if(reset)resetMap()
 if(page===0)await overview(idx)
 if(page===1)region()
 if(page===2)seasonal()
 if(page===3)validation()
 if(page===4)await accuracyView(idx)
 draw()
}
async function init(){
 const ready=new Promise((resolve,reject)=>{terrain.onload=resolve;terrain.onerror=reject;terrain.src='./terrain.png'})
 ;[m,sites,monthly,regions]=await Promise.all([get('metrics.json'),get('stations'),get('monthly'),get('regions'),ready])
 prepare()
 all('nav button').forEach((b,i)=>b.onclick=()=>{page=i;render()})
 $('links').innerHTML=Object.entries({'replay.csv':'Forecast replay','monthly.csv':'Monthly record','estimated.csv':'Hourly estimates','sites.geojson':'SoI estimated sites','metrics.json':'Validation metrics'}).map(([file,label])=>'<a download href="./'+file+'">↓ &nbsp; '+label+' · '+file.split('.')[1].toUpperCase()+'</a>').join('')
 $('exportBtn').onclick=()=>$('modal').showModal()
 document.querySelector('.close').onclick=()=>$('modal').close()
 new ResizeObserver(draw).observe($('map'))
 if(location.hash==='#accuracy')page=4
 await render()
}
init().catch(e=>{$('error').textContent='Could not load the archived results. Check your connection and reload the page.';console.error(e)})


async function accuracyView(idx){
 const data=await get('precision.json')
 if(idx!==epoch)return
 $('tools').innerHTML='<select id="windowDay" aria-label="Comparison period"><option>All three days</option><option>27 Oct</option><option>28 Oct</option><option>29 Oct</option></select>'
 function refresh(){
  const i=$('windowDay').selectedIndex
  const d=i?data.days[i-1]:data.all, days=i?[d]:data.days
  const card=(name,a,b)=>`<article class="panel">${name}<h2 style="color:${teal};margin:12px 0">${fmt(b)} mm</h2>Original · ${fmt(a)} mm</article>`
  $('detail').innerHTML=`<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(215px,100%),1fr));gap:12px">
   ${card('ZTD RMSE',d.base.rmse,d.tight.rmse)}
   ${card('ZTD mean bias',d.base.bias,d.tight.bias)}
   ${card('PWV RMSE',d.oldPWV.rmse,d.pwv.rmse)}
   <article class="panel">ZTD error reduction<h2 style="margin:12px 0;color:${teal}">${(100*(1-d.tight.rmse/d.base.rmse)).toFixed(1)}%</h2>${d.n} paired epochs</article></div>
   <article class="panel" style="margin-top:16px"><h2>IISC · Bengaluru</h2>
   <p>Zenith total delay (mm) · October 2026 · GPS time</p>
   <span style="color:${gold}">● Original PPP</span>　<span style="color:${teal}">● Tighter filter</span>
   <div id="precisionPlot" style="height:315px"></div>
   <p>Both lines are estimates from the same dual-frequency GPS observations. Breaks mark missing or excluded intervals. Errors above use Nevada Geodetic Laboratory products as the comparison.</p></article>
   <article class="panel" style="margin-top:16px;line-height:1.65"><h2>What changed?</h2>
   RTKLIB now allows less short-term variation in atmospheric delay. This can suppress noise and smooth real changes. The original pilot remains unchanged.
   <p>We selected settings using 27–28 October. The 29 October comparison scored ${fmt(data.days[2].tight.rmse)} mm ZTD RMSE. That day had already appeared in the pilot. One station and three days cannot establish performance elsewhere.</p>
   <b style="color:${gold}">10 mm ZTD RMSE goal remains open.</b> One of 790 original screened epochs lacked a matching solution. PWV uses the same weather inputs and regional temperature model.</article>
   <article class="panel" style="margin-top:16px;line-height:1.65"><h2>Separate three-station study · 2026</h2>
   <p>Using Ginan and historical station offsets, offline ZTD RMSE fell from 12.59 to 7.68 mm across 16,982 comparisons with NGL. Daily RMSE was below 10 mm on 50 of 60 station-days, including 7 of 15 in July.</p>
   This study used four five-day windows and two historical calibrations. It is separate from the IISC filter comparison above and the forecast replay.
   <a style="color:${teal}" href="https://github.com/RGS06/ATMOS-GNSS/blob/main/rinex/seasonal/RESULTS.md">Read the seasonal results</a></article>`
  const points=days.flatMap(g=>g.time.map((t,j)=>[Date.parse('2026-10-'+(g.day-273)+'T'+t+':00Z'),g.original[j],g.filtered[j]]))
  const rows=points.flatMap((p,j)=>j&&p[0]-points[j-1][0]>300000?[[p[0]-300000,null,null],p]:[p])
  plot('precisionPlot',['Original','Tighter'].map((name,k)=>({name,x:rows.map(p=>new Date(p[0]).toISOString().slice(0,19)),y:rows.map(p=>p[k+1]),mode:'lines',line:{color:k?teal:gold,width:2}})))
 }
 $('windowDay').onchange=refresh
 refresh()
}

