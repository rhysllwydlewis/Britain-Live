/* Broadcast editorial policy. Pure functions shared with the regression suite.
 * Thresholds are editorial, not official emergency classifications. */
const BroadcastPolicy=(()=>{
 const scenes=Object.freeze(['overview','weather','flood','quake','air','sewage','energy','outlook','coastal','traffic']);
 const maxCategories=10;
 if(scenes.length>maxCategories||new Set(scenes).size!==scenes.length)throw Error('Invalid broadcast categories');
 const major=e=>!!e&&e.incidentKind!=='resolved'&&(e.topic==='flood'&&e.severity===1||e.topic==='quake'&&Number.isFinite(e.magnitude)&&e.magnitude>=4||e.topic==='powercuts'&&Number.isFinite(e.customers)&&e.customers>=5000);
 const eligible=(topic,r)=>!!r&&Number.isFinite(r.lat)&&Number.isFinite(r.lon)&&(topic==='flood'?[1,2].includes(r.severity):topic==='quake'?Number.isFinite(r.magnitude)&&r.magnitude>=1.5:topic==='powercuts'?Number.isFinite(r.customers)&&r.customers>=100:topic==='sewage'?r.status===1:false);
 const ageValid=(e,now)=>{const age=now-Date.parse(e?.detectedAt);return Number.isFinite(age)&&age>=-60000&&age<600000;};
 function rank(e){return e.incidentKind==='resolved'?5:major(e)?100:e.topic==='flood'?40:e.topic==='quake'?30:e.topic==='powercuts'?20:10;}
 function compare(a,b){return rank(b)-rank(a)||(a.topic==='powercuts'&&b.topic==='powercuts'?b.customers-a.customers:0)||(a.topic==='quake'&&b.topic==='quake'?b.magnitude-a.magnitude:0)||Date.parse(a.detectedAt)-Date.parse(b.detectedAt)||String(a.eventId).localeCompare(String(b.eventId));}
 function refresh(e,feed,now=Date.now(),queued=true){
  if(!e||typeof e.id!=='string'||!['flood','quake','sewage','powercuts'].includes(e.topic)||!feed||feed.status!=='available'||queued&&!ageValid(e,now))return null;
  if(e.incidentKind==='resolved'){
   const r=(feed.resolutions||[]).find(r=>r.id===e.id&&r.time===e.time&&r.resolvedAt===e.resolvedAt);
   return r&&Number.isFinite(r.lat)&&Number.isFinite(r.lon)?{...e,...r,incidentKind:'resolved'}:null;
  }
  const r=(feed.rows||[]).find(r=>r.id===e.id&&r.time===e.time);
  return eligible(e.topic,r)?{...e,...r,topic:e.topic,eventId:e.eventId,detectedAt:e.detectedAt}:null;
 }
 function ordered(queue,lookup,now=Date.now()){
  const dedup=new Map();
  for(const e of queue){const r=refresh(e,lookup(e.topic),now);if(r){const key=r.topic+':'+r.id+':'+r.time;const old=dedup.get(key);if(!old||Date.parse(r.detectedAt)>Date.parse(old.detectedAt))dedup.set(key,r);}}
  return [...dedup.values()].sort(compare).slice(0,12);
 }
 function duration(scene,mode,online,rows,now=Date.now()){
  if(scene==='energy')return 72000; // every energy sub-panel remains on-air for 12s
  if(scene==='overview'||mode==='fixed')return 30000;
  if(!online)return 16000; // unavailable categories remain visible, not silently skipped
  if(scene==='flood'&&rows.some(r=>r.severity===1))return 36000;
  if(scene==='quake'&&rows.some(r=>r.magnitude>=4&&Date.parse(r.time)>now-86400000&&Date.parse(r.time)<=now))return 36000;
  return 30000;
 }
 function progress(elapsed,duration){return Number.isFinite(elapsed)&&Number.isFinite(duration)&&duration>0?Math.max(0,Math.min(1,elapsed/duration)):0;}
 function incidentKind(e){return e?.incidentKind==='resolved'?'resolved':major(e)?'major':e?.incidentKind==='update'||e?.escalated?'update':'new';}
 function incidentLabel(e){return ({new:'NEW INCIDENT',update:'INCIDENT UPDATE',resolved:'INCIDENT RESOLVED',major:'MAJOR INCIDENT'})[incidentKind(e)];}
 function incidentHeadline(e){
  const name=String(e?.name??'').trim().replace(/\s+/g,' ');
  if(e?.incidentKind==='resolved')return (e.resolution||'Incident resolved')+(name?' — '+name:'');
  switch(e?.topic){
   case 'powercuts':
    if(!name||name===e.company)return 'Power cut reported'+(e.company?' by '+e.company:'');
    return /\bpower\s*(?:cut|outage)\b/i.test(name)?name:'Power cut in '+name;
   case 'quake':{
    const type=Number.isFinite(e.magnitude)?'Magnitude '+e.magnitude.toFixed(1)+' earthquake':'Earthquake';
    return name?type+' — '+name:type+' reported';
   }
   case 'flood':{
    const type=e.severity===1?'Severe flood warning':'Flood warning';
    return name?type+' — '+name:type+' issued';
   }
   case 'sewage':return name?'Storm overflow reported — '+name:'Storm overflow reported';
   default:return name||'New incident report';
  }
 }
 const incidentGapMs=5000;
 function select(queue,{focus=null,held=false,cooling=false}={}){
  if(focus||cooling)return null;
  const urgent=queue.find(major);
  // A major report may override an operator hold, never another report or the gap.
  return urgent||(!held?queue[0]||null:null);
 }
 return {scenes,maxCategories,major,eligible,refresh,ordered,duration,select,incidentGapMs,progress,incidentHeadline,incidentKind,incidentLabel};
})();
if(typeof module!=='undefined')module.exports=BroadcastPolicy;
