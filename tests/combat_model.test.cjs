'use strict';
const assert=require('node:assert/strict'),model=require('../combat-preview/engine.js');
const sample={model:'synthetic-v1',unsupported:[],damage:100,multiplier:1,rate:2,health:1000,resistance1:20,resistance2:25,abilityBase:50,power:10,coefficient:.5};
const x=model.calculate(sample);assert.ok(Math.abs(x.remaining-.6)<1e-12);assert.ok(Math.abs(x.combinedResistance-.4)<1e-12);assert.ok(Math.abs(x.damage-60)<1e-12);assert.ok(Math.abs(x.dps-120)<1e-12);assert.ok(Math.abs(x.effectiveHealth-1000/.6)<1e-10);assert.ok(Math.abs(x.abilityDamage-33)<1e-12);assert.equal(x.abilityRaw,55);
const y=model.calculate({...sample,damage:200,rate:0});assert.equal(y.dps,0);assert.ok(Math.abs(model.difference(x,y).damage-60)<1e-12);
assert.ok(Math.abs(model.calculate({...sample,resistance1:-50,resistance2:0}).damage-150)<1e-12);assert.equal(model.calculate({...sample,health:0}).effectiveHealth,0);
for(const override of [{damage:-1},{damage:NaN},{health:Infinity},{rate:101},{resistance1:100},{resistance2:-101},{power:null},{coefficient:undefined},{unsupported:['reload']},{model:'real'},{unsupported:null}])assert.throws(()=>model.calculate({...sample,...override}));
assert.ok(Math.abs(model.calculate({...sample,resistance1:0,resistance2:0,damage:1/3}).damage-1/3)<1e-15);
console.log('PASS: synthetic arithmetic, stacking, differences, precision, bounds and suppression.');
