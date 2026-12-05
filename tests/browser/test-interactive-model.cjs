const assert = require("node:assert/strict");
const model = require("../../learning/en/javascripts/interactive-model.js");
const close = (a,b) => assert.ok(Math.abs(a-b)<1e-10, a+" != "+b);
let r = model.calculate("qrda",4,11,2,128);
assert.equal(r.outcomes[0].bits,"0101011"); assert.equal(r.outcomes[0].index,43);
r = model.calculate("frqa",3,-3,1,128); assert.equal(r.wordString,"101");
r = model.calculate("qrds",5,-1.25,2,128); assert.equal(r.outcomes[0].index,91);
assert.throws(()=>model.calculate("qrds",5,-4,2,128));
assert.throws(()=>model.calculate("qrds",5,0.1,2,128));
r=model.calculate("qrma",3,-3,5,128); assert.equal(r.channel,1); assert.equal(r.time,2); assert.equal(r.outcomes[0].index,45);
r=model.calculate("neqr",8,170,2,128); assert.equal(r.qubits,12); assert.equal(r.outcomes[0].index,682);
r=model.calculate("frqi",8,85,1,128); close(r.p1,0.25); close(r.outcomes[1].probability,1/64); assert.equal(r.qubits,5);
close(model.coverageProbability(2,2),0.5); close(model.coverageProbability(3,3),2/9); close(model.coverageProbability(8,3),0);
close(model.coverageProbability(8,8192),1);
const a=model.sample(r,128,42), b=model.sample(r,128,42); assert.deepEqual(a,b); assert.ok(a.hits>=a.ones); assert.ok(a.coverage<=1);
for(const name of ["qrda","frqa","qrds","qrma","frqi","neqr"]){
 const v=model.calculate(name,4,0,0,128);
 close(v.outcomes.reduce((sum,o)=>sum+o.probability,0),1/v.K);
 assert.equal(model.sample(v,8192,42).estimate,0);
}
assert.deepEqual(require("../../learning/fa/javascripts/interactive-model.js").calculate("frqi",8,85,1,128),r);
console.log("Analytic model, boundaries, register ordering, seeded sampling and occupancy checks passed");
