/* Tiny deterministic allocation oracle. Consume already adjudicated server facts.
   No network, client input, payment processing or real identities. */
function check(ok, why) { if (!ok) throw Error(why); }
function share(cents, weights) {
  const total = [...weights.values()].reduce((a,b)=>a+b,0);
  if (!total) return new Map([['unassigned',cents]]);
  const rows = [...weights].map(([id,w]) => ({
    id, base: Math.floor(cents*w/total), remainder: cents*w % total
  }));
  let left = cents - rows.reduce((n,row)=>n+row.base,0);
  rows.sort((a,b)=>b.remainder-a.remainder || (a.id<b.id?-1:a.id>b.id?1:0));
  return new Map(rows.map(({id,base})=>[id,base+(left-- > 0 ? 1 : 0)]));
}
function bump(map,key,n) {map.set(key,(map.get(key)||0)+n);}
function replay(run) {
  const receipts = [], worlds = new Map(), routes = new Map(), seen = new Map();
  const paid = new Set(), present = new Map(), first = new Set(run.previouslyAdmitted||[]);
  const visits = [], visitIds = new Set(), lastEnd = new Map(), actions = new Set();
  let closed=false, seal=null;
  const key = (...parts)=>JSON.stringify(parts);
  for (const event of run.events) {
    const {id,type,member:m,world:w,portal:p,visit:v}=event;
    check(typeof id==='string' && id.length>0,'event id');
    const bytes=JSON.stringify(event);
    if (seen.has(id)) {check(seen.get(id)===bytes,'conflicting duplicate'); continue;}
    seen.set(id,bytes);
    if (type==='close') {
      check(event.period===run.period,'wrong period');
      if(!closed) {closed=true; seal=id;}
      continue;
    }
    check(!closed,'period closed');
    switch(type) {
      case 'fund':
        check(typeof m==='string' && !paid.has(m) && event.cents===1500,'duplicate or invalid funding');
        paid.add(m); break;
      case 'publish':
        check(!worlds.has(w) && event.creator && Number.isInteger(event.release) && event.release>0,'invalid publication');
        worlds.set(w,{creator:event.creator,release:event.release,enabled:event.enabled===true}); break;
      case 'connect':
        check(!routes.has(p) && worlds.has(w) && worlds.has(event.source) && w!==event.source && event.operator,'invalid portal');
        routes.set(p,{world:w,source:event.source,operator:event.operator,active:true,accepted:event.accepted===true}); break;
      case 'withdraw':
        check(routes.has(p),'unknown portal'); routes.get(p).active=false; break;
      case 'preview': case 'refused': break;
      case 'admit': {
        check(worlds.has(w) && m && v && !present.has(m) && !visitIds.has(v),'invalid admission');
        const world=worlds.get(w), route=p?routes.get(p):null;
        check(['direct','road','portal'].includes(event.via),'invalid channel');
        if (event.via==='portal') check(route && route.active && route.world===w && route.source===event.source,'invalid route');
        else check(!p,'unexpected portal');
        const fresh=!first.has(key(m,w));
        first.add(key(m,w));
        const eligible=paid.has(m) && event.human===true && world.enabled && m!==world.creator;
        const refer=eligible && fresh && route && route.accepted && route.operator!==m
          && route.operator!==world.creator && !event.related;
        const entry={visit:v,member:m,world:w,creator:world.creator,eligible,operator:refer?route.operator:null,
          seconds:0,interacted:false,first:fresh,via:event.via};
        visits.push(entry); present.set(m,entry); visitIds.add(v); break;
      }
      case 'play': {
        const a=present.get(m);
        check(a && a.visit===v,'stale visit');
        check(Number.isSafeInteger(event.from) && Number.isSafeInteger(event.to) &&
              event.from >= (lastEnd.get(m)||0) && event.to>event.from && event.to<=2678400,'overlapping or invalid time');
        lastEnd.set(m,event.to);
        if(event.active===true) a.seconds+=event.to-event.from;
        break;
      }
      case 'action': {
        const a=present.get(m); check(a && a.visit===v,'stale visit');
        check(event.actionId && !actions.has(event.actionId),'duplicate action');
        actions.add(event.actionId);
        if(event.confirmed===true) a.interacted=true;
        break;
      }
      case 'leave':
        check(present.get(m)?.visit===v && v,'stale visit'); present.delete(m); break;
      default: throw Error('unknown event');
    }
  }
  const totals={funded:0,hosting:0,platform:0,creatorHold:0,reserve:0,creators:{},operators:{}};
  for (const m of paid) {
    const worldsPaid=new Map(), refs=new Map();
    let totalSeconds=0,refSeconds=0;
    for (const a of visits) {
      if(a.member!==m || !a.eligible || a.seconds<30 || !a.interacted) continue;
      const take=Math.min(a.seconds,240-(worldsPaid.get(a.world)||0));
      bump(worldsPaid,a.world,take); totalSeconds+=take;
      if(a.operator && take>0) {
        const weight=Math.min(60,take);
        bump(refs,key(a.world,a.operator),weight); refSeconds+=weight;
      }
    }
    const add=(role,beneficiary,world,cents)=>{
      if(!cents) return;
      receipts.push({member:m,role,beneficiary,world,cents});
      if(role==='creator'||role==='operator') {
        const bucket=totals[role+'s'];
        check(!Object.prototype.hasOwnProperty.call(Object.prototype,beneficiary),'reserved account');
        bucket[beneficiary]=(bucket[beneficiary]||0)+cents;
      } else totals[role]+=cents;
    };
    totals.funded+=1500;
    for(const [world,cents] of share(750,worldsPaid)) {
      if(world==='unassigned') add('creatorHold',null,null,cents);
      else add('creator',worlds.get(world).creator,world,cents);
    }
    refs.set('unassigned',totalSeconds-refSeconds);
    for(const [id,cents] of share(150,refs)) {
      if(id==='unassigned') add('reserve',null,null,cents);
      else { const [world,operator]=JSON.parse(id); add('operator',operator,world,cents); }
    }
    add('hosting',null,null,300); add('platform',null,null,300);
    check(receipts.filter(r=>r.member===m).reduce((n,r)=>n+r.cents,0)===1500,'unbalanced');
  }
  return {period:run.period,closed,seal,totals,receipts,visits};
}
function projection(scenario,step) {
  const run={...scenario,events:scenario.steps.slice(0,step+1).flatMap(s=>s.events)};
  const r=replay(run), t=r.totals;
  return {creator:t.creators['coast-studio']||0,operator:t.operators['ridge-guides']||0,
    prior:t.creators['harbor-studio']||0,reserve:t.reserve,hosting:t.hosting,platform:t.platform,closed:r.closed};
}
if (typeof module!=='undefined' && module.exports) module.exports={share,replay,projection};
