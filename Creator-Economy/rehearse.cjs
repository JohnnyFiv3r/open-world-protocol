const { projection, replay } = require('./reference.cjs');
const fixture = require('./scenario.json');
const { period, steps } = fixture;
const checkpoints = steps.map(({label},i)=>({label,...projection(fixture,i)}));
const {totals, receipts} = replay({period, events:steps.flatMap(s=>s.events)});
const result = {period, currency:'USD', units:'cents', checkpoints, totals, receipts};
if (require.main === module) console.log(JSON.stringify(result,null,2));
module.exports = result;
