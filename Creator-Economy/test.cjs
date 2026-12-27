const test = require('node:test');
const assert = require('node:assert/strict');
const {share,replay,projection} = require('./reference.cjs');
const s = require('./scenario.json');
const expected = [
 [0,0,2250,450], [0,0,2250,450], [0,0,2250,450],
 [150,0,2100,450], [300,30,1950,420], [450,60,1800,390], [450,60,1800,390]
];
const run=(limit=5)=>({period:s.period,events:structuredClone(s.steps.slice(0,limit+1).flatMap(x=>x.events))});
const find=(r,t)=>r.events.find(e=>e.visit==='A-coast'&&e.type===t);
const tally=r=>{
  const {totals:t}=replay(r);
  return [t.creators['coast-studio']||0,t.operators['ridge-guides']||0];
};
test('all presenter checkpoints balance to $45',()=>{
 expected.forEach(([creator,operator,prior,reserve],i)=>{
   assert.deepEqual(projection(s,i),{creator,operator,prior,reserve,hosting:900,platform:900,closed:i===6});
   assert.equal(creator+operator+prior+reserve+1800,4500);
 });
});
test('direct entry only rewards creator, portal does both',()=>{
 const {receipts}=replay(run(6));
 for(const m of ['A','B','C']){
   const mine=receipts.filter(x=>x.member===m);
   assert.equal(mine.reduce((n,x)=>n+x.cents,0),1500);
   assert.equal(mine.find(x=>x.beneficiary==='coast-studio').cents,150);
   assert.equal(mine.find(x=>x.role==='operator')?.cents||0,m==='C'?0:30);
 }
});
test('preview and refused admission cannot award revenue',()=>{
 const r=run(2);
 r.events.push({id:'reject',type:'refused',member:'A',portal:'ridge-coast-1'});
 assert.deepEqual(tally(r),[0,0]);
});
test('same payload delivered twice is idempotent across replay and restart',()=>{
 const r=run(6), clean=replay(r);
 r.events=r.events.flatMap(e=>[e,e]);
 r.events.push({type:'close',period:r.period,id:'again'});
 assert.deepEqual(replay(JSON.parse(JSON.stringify(r))),clean);
});
test('a conflicting duplicate fails',()=>{
 const r=run(); r.events.push({...find(r,'play'),to:421});
 assert.throws(()=>replay(r),/conflicting/);
});
test('prior first admission cannot be rewritten by the referral',()=>{
 const r=run();
 r.previouslyAdmitted=[JSON.stringify(['A',find(r,'admit').world])];
 assert.deepEqual(tally(r),[450,30]);
});
test('direct first admission keeps precedence on a later portal visit',()=>{
 const r=run();
 r.events.push({id:'d-out',type:'leave',member:'C',visit:'C-coast'});
 for(const t of ['admit','play','action']) {
   const e={...find(r,t),member:'C',id:'d-'+t,visit:'C-second'};
   if(t==='play') Object.assign(e,{from:421,to:481});
   if(t==='action') e.actionId='bell-C2';
   r.events.push(e);
 }
 assert.deepEqual(tally(r),[550,60]);
});
test('first short visit burns the referral without blocking later creator credit',()=>{
 const r=run(); find(r,'play').to=389;
 r.events.push({id:'a-out',type:'leave',member:'A',visit:'A-coast'});
 for(const t of ['admit','play','action']) {
   const e={...find(r,t),id:'again-'+t,visit:'A-2'};
   if(t==='play') Object.assign(e,{from:421,to:481});
   if(t==='action') e.actionId='bell-A2';
   r.events.push(e);
 }
 assert.deepEqual(tally(r),[450,30]);
});
for(const [label,field,values,answer] of [
 ['29 seconds','play',{to:389},[300,30]],
 ['30 seconds qualifies with an action','play',{to:390},[383,47]],
 ['idle interval','play',{active:false},[300,30]],
 ['nonhuman admission','admit',{human:false},[300,30]],
 ['unconfirmed action','action',{confirmed:false},[300,30]],
 ['related-party discovery','admit',{related:true},[450,30]],
 ['additional time earns creator credit but referral weight caps at 60','play',{to:480},[550,55]],
 ['per-world monthly cap 240','play',{to:960},[675,49]]
]) test(label,()=>{const r=run();Object.assign(find(r,field),values);assert.deepEqual(tally(r),answer);});
test('same operator and creator or no commercial acceptance',()=>{
 for(const patch of [{operator:'coast-studio'},{accepted:false}]) {
   const r=run(); Object.assign(r.events.find(e=>e.type==='connect'),patch);
   assert.deepEqual(tally(r),[450,0]); assert.deepEqual(replay(r).totals.operators,{});
 }
});
test('unpaid visitor can play but cannot generate rewards',()=>{
 const r=run();r.events=r.events.filter(e=>e.type!=='fund'||e.member!=='A');
 assert.deepEqual(tally(r),[300,30]);
});
test('an ordinary road arrival is direct',()=>{
 const r=run(),e=find(r,'admit'); e.via='road'; delete e.portal; delete e.source;
 assert.deepEqual(tally(r),[450,30]);
});
test('wrong portal destination, duplicate action, second device, stale visit and overlapping time',()=>{
 const edits=[r=>{find(r,'admit').world=r.events[0].world;},
 r=>{find(r,'action').actionId='bell-C';},
 r=>{r.events.push({...find(r,'admit'),id:'another',visit:'v-other'});},
 r=>{find(r,'play').visit='old';},r=>{find(r,'play').from=23;}];
 for (const mutate of edits){const r=run();mutate(r);assert.throws(()=>replay(r));}
});
test('withdrawal blocks later travel. Completed admissions keep terms',()=>{
 const r=run(),off={type:'withdraw',portal:'ridge-coast-1',id:'off'};
 r.events.push(off); assert.deepEqual(tally(r),[450,60]);
 r.events.pop(); r.events.splice(r.events.indexOf(find(r,'admit')),0,off);
 assert.throws(()=>replay(r),/route/);
});
test('deterministic rounding and empty activity reserve',()=>{
 assert.deepEqual([...share(2,new Map([['c',1],['b',1],['a',1]]))],[['a',1],['b',1],['c',0]]);
 const r=run(0);r.events=r.events.filter(e=>e.type==='fund');
 const t=replay(r).totals;assert.equal(t.creatorHold,2250);assert.equal(t.reserve,450);
});
test('late events cannot mutate the closed statement',()=>{
 const r=run(6); r.events.push({...find(r,'play'),id:'late',from:420,to:430});
 assert.throws(()=>replay(r),/closed/);
});
test('extra bell strikes do not increase time or create a second reward',()=>{
 const r=run();r.events.push({...find(r,'action'),actionId:'another-ring',id:'a3'});
 assert.deepEqual(tally(r),[450,60]);
});
test('published checkpoints and member lines match replay',()=>{
 assert.deepEqual(require('./rehearse.cjs'),require('./expected.json'));
});
