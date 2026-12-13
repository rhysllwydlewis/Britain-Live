'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const lib=vm.runInNewContext(fs.readFileSync('public/assets/atmosphere.js','utf8')+'\nBritainAtmosphere');
const four=(d1,d2)=>[{lat:0,lon:0,wind:10,direction:d1},{lat:0,lon:1,wind:10,direction:d2},{lat:1,lon:0,wind:10,direction:d1},{lat:1,lon:1,wind:10,direction:d2}];
assert.ok(Math.abs(lib.buildField(four(270,270)).sample(.5,.5)[0]-10)<1e-9);
assert.equal(lib.buildField(four(270,270)).sample(2,2),null);
const v=lib.buildField(four(350,10)).sample(.5,.5);assert.ok(Math.abs(v[0])<1e-9&&v[1]<-9);
assert.equal(lib.buildField([{lat:55,lon:0,wind:null,direction:0}]).sample(0,55),null);
const clusters=lib.groupNearby([{lat:1,lon:1},{lat:1.2,lon:1.1},{lat:50,lon:50}],(x,y)=>[x,y],5);assert.equal(clusters.length,2);assert.equal(clusters.reduce((n,p)=>n+(p.clusterCount||1),0),3);
assert.equal(lib.chooseLabel(50,50,30,12,100,100,[{x:60,y:40,w:40,h:30}]).x,10);
console.log('Atmosphere: wind vectors, wrapping, missing values, bounds, clusters and labels passed');

const wx=lib.weatherIconName;assert.equal(wx(0,0),'clear-night');assert.equal(wx(2,0),'partly-cloudy-night');assert.equal(wx(999,1),'not-available');
const cloud=[{lat:0,lon:0,cloud:0},{lat:0,lon:1,cloud:100},{lat:1,lon:0,cloud:100},{lat:1,lon:1,cloud:0}];assert.equal(lib.scalarGrid(cloud,'cloud').sample(.5,.5),50);assert.equal(lib.scalarGrid(cloud,'cloud').sample(2,2),null);assert.equal(lib.scalarGrid(cloud.slice(0,3),'cloud').sample(.5,.5),null);
const now=Date.now(),frame=(path,age,ok=true)=>({path,time:new Date(now-age).toISOString(),tiles:[{im:{complete:ok,naturalWidth:ok?512:0}}]});assert.equal(lib.readyRadarFrames([frame('stale',3600000)],now).length,0);assert.equal(lib.readyRadarFrames(lib.mergeRadarFrames([frame('old',120000)],[frame('new',60000,false)]),now).length,1);assert.equal(lib.readyRadarFrames([frame('new',30000),frame('old',120000)],now)[0].path,'old');console.log('Weather graphics: day/night icons, cloud field, radar cache and freshness passed');

assert.equal(wx(0,null),'not-available');assert.equal(wx(2,null),'not-available');
assert.equal(lib.scalarGrid(cloud.slice(0,3),'cloud').sample(0,0),0);
const pp=[{lat:55,lon:.1},{lat:55.1,lon:.2},{lat:56,lon:8}];
assert.equal(lib.groupNearby(pp,(x,y)=>[x,y],5).length,lib.groupNearby(pp,(x,y)=>[x+4.9,y+7],5).length);
const prev=frame('same',120000,true),bad={...prev,tiles:[{im:{complete:true,naturalWidth:0}}]};assert.equal(lib.readyRadarFrames(lib.mergeRadarFrames([prev],[bad]),now).length,1);
console.log('Missing day/night, exact grid samples, stable pan clusters and radar refresh passed');
