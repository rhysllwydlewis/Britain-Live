const assert=require('node:assert/strict'),p=require('../public/assets/broadcast-policy.js');
const now=Date.now(),stamp=new Date(now-1000).toISOString(),e={id:'x',topic:'powercuts',eventId:'x:1',time:stamp,detectedAt:stamp,customers:110};
const live={...e,lat:52,lon:-3,customers:6000};
const feeds={powercuts:{status:'available',rows:[live]}};
assert.equal(p.scenes.length,10);assert.equal(p.duration('energy','adaptive',false,[]),72000);
assert.equal(p.duration('traffic','adaptive',false,[]),16000);
assert.equal(p.duration('traffic','fixed',false,[]),30000);
assert.equal(p.duration('flood','adaptive',true,[{severity:1}]),36000);
const q=p.ordered([e,e],k=>feeds[k],now);
assert.equal(q.length,1);assert.equal(q[0].customers,6000);assert(p.major(q[0]));
assert.equal(p.select(q,{held:true}),q[0]);
assert.equal(p.select(q,{focus:q[0],elapsed:1000,limit:36000}),null);
assert.equal(p.select([{...q[0],customers:150}],{held:true}),null);
assert.equal(p.incidentGapMs,5000);
assert.equal(p.select(q,{focus:{topic:'quake',magnitude:2},elapsed:99999}),null);
assert.equal(p.select(q,{cooling:true,held:true}),null);
assert.equal(p.select([{...q[0],customers:150}],{cooling:true}),null);
assert.equal(p.select(q,{cooling:false}),q[0]);
assert.equal(p.refresh(e,{status:'available',rows:[{...live,customers:0}]},now),null);
assert.equal(p.refresh(e,{status:'stale',rows:[live]},now),null);
assert.equal(p.refresh({...e,detectedAt:new Date(now-601000).toISOString()},feeds.powercuts,now),null);
assert.equal(p.refresh({...e,detectedAt:new Date(now-601000).toISOString()},feeds.powercuts,now,false).customers,6000);
console.log('Broadcast policy: cap, adaptive/fixed durations, current severity, holds, fairness, expiry and restoration passed');

assert.equal(p.progress(15000,30000),.5);assert.equal(p.progress(36000,72000),.5);assert.equal(p.progress(-10,30000),0);assert.equal(p.progress(50000,30000),1);assert.equal(p.progress(0,0),0);assert.equal(p.progress(NaN,30000),0);

assert.equal(p.incidentHeadline({topic:'powercuts',name:'Cardiff',company:'National Grid'}),'Power cut in Cardiff');
assert.equal(p.incidentHeadline({topic:'powercuts',name:'UK Power Networks',company:'UK Power Networks'}),'Power cut reported by UK Power Networks');
assert.equal(p.incidentHeadline({topic:'powercuts',name:'Power cut in Cardiff'}),'Power cut in Cardiff');
assert.equal(p.incidentHeadline({topic:'quake',name:'North Wales',magnitude:2.4}),'Magnitude 2.4 earthquake — North Wales');
assert.equal(p.incidentHeadline({topic:'flood',name:'River Severn',severity:1}),'Severe flood warning — River Severn');
assert.equal(p.incidentHeadline({topic:'sewage',name:'River Taff'}),'Storm overflow reported — River Taff');

assert.equal(p.incidentLabel({topic:'powercuts',customers:6000}),'MAJOR INCIDENT');assert.equal(p.incidentLabel({topic:'quake',magnitude:2,incidentKind:'update'}),'INCIDENT UPDATE');assert.equal(p.incidentLabel({topic:'powercuts',customers:6000,incidentKind:'resolved'}),'INCIDENT RESOLVED');

const pos={scene:'weather',elapsed:12000,duration:30000,phase:1};assert.equal(p.recoverPosition(pos,2000).elapsed,14000);assert.equal(p.recoverPosition(pos,19000).scene,'flood');assert.equal(p.recoverPosition(pos,19000).elapsed,1000);assert.equal(p.recoverPosition(pos,19000+342000).scene,'flood');assert.equal(p.recoverPosition({scene:'bad'},100),null);
