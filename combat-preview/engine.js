(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.CombatModel=factory()})(typeof globalThis!=='undefined'?globalThis:this,function(){
'use strict';
function n(value,label,min,max){if(typeof value!=='number'||!Number.isFinite(value)||value<min||value>max)throw Error(label+' must be a finite number between '+min+' and '+max);return value}
function calculate(x){if(!x||x.model!=='synthetic-v1'||!Array.isArray(x.unsupported))throw Error('Synthetic model and explicit mechanics list required');if(x.unsupported.length)throw Error('Calculation suppressed: unsupported mechanics selected');
 const damage=n(x.damage,'Base damage',0,1e7),multiplier=n(x.multiplier,'Damage multiplier',0,10),rate=n(x.rate,'Hits per second',0,100),health=n(x.health,'Health',0,1e7),r1=n(x.resistance1,'Resistance A',-100,99.9)/100,r2=n(x.resistance2,'Resistance B',-100,99.9)/100,base=n(x.abilityBase,'Ability base',0,1e7),power=n(x.power,'Power',0,1e7),coefficient=n(x.coefficient,'Coefficient',0,100);
 // Hypothetical model only: multiplicative remaining damage, no game claim.
 const remaining=(1-r1)*(1-r2),combined=1-remaining,raw=damage*multiplier,hit=raw*remaining,abilityRaw=base+coefficient*power;
 return {remaining,combinedResistance:combined,rawDamage:raw,damage:hit,dps:hit*rate,effectiveHealth:health/remaining,abilityRaw,abilityDamage:abilityRaw*remaining,breakdown:{damage,multiplier,rate,health,resistance1:r1,resistance2:r2,abilityBase:base,power,coefficient}};
}
function difference(a,b){return {damage:b.damage-a.damage,dps:b.dps-a.dps,effectiveHealth:b.effectiveHealth-a.effectiveHealth,abilityDamage:b.abilityDamage-a.abilityDamage,combinedResistance:b.combinedResistance-a.combinedResistance}}
return {calculate,difference};
});
