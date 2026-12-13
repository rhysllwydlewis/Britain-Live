/* Additional editorial scenes. Never invent positions for unmapped reports. */
const Extras=(()=>{
 const get=k=>active(k)?rows(k):[];
 const panel=(title,content,note='')=>'<section class="extra-panel"><h2>'+esc(title)+'</h2>'+content+(note?'<p>'+esc(note)+'</p>':'')+'</section>';
 const empty=()=>'<div class="empty">No verified data currently available.</div>';
 const range=(a)=>a.length?fmt(Math.min(...a),1)+' to '+fmt(Math.max(...a),1):'—';
 function dateKey(phase){const dates=[...new Set(get('weather').flatMap(r=>(r.daily||[]).map(d=>d.date)))].filter(d=>d>=new Date().toISOString().slice(0,10)).sort();return dates[Math.min(dates.length-1,phase?1:0)];}
 function forecast(phase){const day=dateKey(phase);return get('weather').flatMap(r=>{const d=(r.daily||[]).find(x=>x.date===day);return d?[{...r,...d}]:[];});}
 function coastalMode(phase){return active('marine')&&(phase||!active('coastal'))?'marine':'coastal';}
 function trafficMode(phase){return active('traffic_ni')&&(phase||!active('traffic'))?'traffic_ni':'traffic';}
 function view(k,phase){
  if(k==='outlook'){
   const r=forecast(phase),day=dateKey(phase),temps=r.flatMap(x=>[x.min,x.max]).filter(Number.isFinite),rain=r.filter(x=>Number.isFinite(x.rain)),wind=r.map(x=>x.wind).filter(Number.isFinite);
   const title=day?new Date(day+'T12:00:00Z').toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'short',timeZone:'Europe/London'}):'Weather outlook';
   return {title,note:'Daily model forecast · not observed conditions',summary:big(range(temps),'°C','Temperature range at '+r.length+' sampled locations'),detail:r.length?panel('Forecast across the nations',table(['Capital','Low / high','Rain'],['London','Cardiff','Edinburgh','Belfast'].map(n=>{const a=r.find(x=>x.name===n);return [n,a?fmt(a.min,1)+' / '+fmt(a.max,1)+'°':'—',a&&Number.isFinite(a.rain)?fmt(a.rain,1)+' mm':'—'];})))+panel('Forecast indicators',factStrip([fact('Wet locations',rain.length?rain.filter(x=>x.rain>0).length+' / '+rain.length:'—','','Daily rainfall'),fact('Maximum wind',wind.length?fmt(Math.max(...wind)):'—','mph','Model samples')]),'Not a severe-weather warning.'):empty()};
  }
  if(k==='coastal'&&coastalMode(phase)==='marine'){
   const r=get('marine'),ranked=r.slice().sort((a,b)=>b.value-a.value),peak=ranked[0];
   return {title:'Offshore wave conditions',note:'Modelled significant wave height · offshore samples',summary:big(peak?fmt(peak.value,1):'—','m',peak?'Highest sampled wave height · '+peak.name:'Marine model unavailable'),detail:r.length?panel('Selected offshore locations',table(['Area','Wave period','Height'],ranked.slice(0,6).map(x=>[x.name,Number.isFinite(x.period)?fmt(x.period,1)+' s':'—',fmt(x.value,1)+' m'])),'Significant wave height is a statistical measure; individual waves can be higher.')+panel('Marine coverage','<p>UK surrounding waters · '+r.length+' of 10 samples. Model estimates, not buoy observations or navigational advice.</p>','Tide gauges: '+(active('coastal')?'reporting':'unavailable')):empty()};
  }
  if(k==='coastal'){
   const r=get(k),ranked=r.slice().sort((a,b)=>Math.abs(b.value)-Math.abs(a.value)),subset=phase?ranked.slice(6,12):ranked.slice(0,6);
   return {title:'Coastal water levels',note:'Measured water level above Ordnance Datum',summary:big(active(k)?fmt(r.length):'—','gauges','Fresh readings · sampled tide stations'),detail:r.length?panel(phase?'Further gauge readings':'Selected tide gauges',table(['Station','Observed','mAOD'],(subset.length?subset:ranked.slice(0,6)).map(x=>[x.name,when(x.time),fmt(x.value,2)])),'Signed height relative to national datum, not tidal range or flood risk.')+panel('Readings are observations','<p>Not a tide prediction, wave forecast or navigational aid.</p>','Use official coastal warnings and local advice.'):empty()};
  }
  const key=trafficMode(phase),r=get(key),mapped=r.filter(x=>Number.isFinite(x.lat)&&Number.isFinite(x.lon)),ordered=r.slice().sort((a,b)=>(Date.parse(b.time)||0)-(Date.parse(a.time)||0)),subset=ordered.slice(0,3),label=key==='traffic_ni'?'Northern Ireland':'Wales';
  const scope='Wales '+(active('traffic')?'reporting':'unavailable')+' · Northern Ireland '+(active('traffic_ni')?'reporting':'unavailable')+' · England and Scotland not connected';
  return {title:label+' road disruption',note:label+' · published motorway and trunk-road notices',summary:big(active(key)?fmt(r.length):'—',r.length===1?'notice':'notices','Reports in selected feed · not UK total'),detail:panel('Coverage','<p>'+esc(scope)+'</p>')+(active(key)?panel('Current published notices',subset.map(x=>'<article class="traffic-notice"><b>'+(x.url?'<a href="'+esc(x.url)+'" target="_blank" rel="noopener noreferrer">'+esc(x.name)+'</a>':esc(x.name))+'</b><small>'+esc(when(x.time))+'</small><p>'+esc(x.detail)+'</p></article>').join('')||'<div class="empty">No notices in the reporting feed.</div>',mapped.length+' mapped · '+(r.length-mapped.length)+' without coordinates.'):empty())};
 }
 function map(k,phase){
  const mode=k==='coastal'?coastalMode(phase):k==='traffic'?trafficMode(phase):k;
  const r=k==='outlook'?forecast(phase):get(mode);
  for(const x of r){if(!Number.isFinite(x.lat)||!Number.isFinite(x.lon))continue;const [a,b]=project(x.lon,x.lat);
   if(k==='traffic'){mapMarker('warning',a,b,24,'#e6ba70');city(x.name,'',a,b,false,5,21);}
   else if(mode==='marine'){mapMarker('marker-overflow',a,b,Math.min(33,18+x.value*3),'#82d0ec');city(x.name,fmt(x.value,1)+' m',a,b,false,4,19);}
   else if(k==='coastal'){mapMarker('marker-overflow',a,b,21,'#82d0ec');city(x.name,fmt(x.value,2)+' m',a,b,false,4,17);}
   else {mapMarker('marker-city',a,b,21,'#89c9e2');city(x.name,Number.isFinite(x.max)?fmt(x.max,0)+'°':'—',a,b,false,3,17);}
  }
 }
 function legend(k,phase){return '<div class="legend-head">'+(k==='outlook'?'Forecast maximum':'Reported observations')+'</div>'+legendSymbol(k==='traffic'?'warning':k==='coastal'?'marker-overflow':'marker-city',k==='outlook'?'Daily maximum °C':k==='coastal'?(coastalMode(phase)==='marine'?'Wave height · m':'Water level · mAOD'):'Mapped road notice',k==='traffic'?'#e6ba70':'#82d0ec')+'<div class="legend-note">'+(k==='traffic'?'Selected regional feed · not all roads':k==='coastal'?(coastalMode(phase)==='marine'?'Model estimates, not observations':'Gauge heights, not risk'):'Modelled, not observed')+'</div>';}
 function source(k,phase){if(k==='coastal'&&coastalMode(phase)==='marine')return feed('marine').source||'Open-Meteo Marine API · model estimates';if(k==='traffic'&&trafficMode(phase)==='traffic_ni')return feed('traffic_ni').source||'DfI Traffic Information and Control Centre';return k==='outlook'?'Open-Meteo · daily model forecast · '+(feed('weather').fetchedAt?'Checked '+when(feed('weather').fetchedAt):'Awaiting data'):feed(k).source|| (k==='coastal'?'Environment Agency tide gauge data · OGL v3.0':'Traffic Wales © Crown copyright');}
 return {view,map,legend,source};
})();