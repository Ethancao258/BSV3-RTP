'use strict';
// Local research fixtures. No issuer, inventory updates or motion permissions.
const Leaf=(()=>{
const fmt='NM-TEST-',ids=['S1','S2','B1','B2','F1','F2','F3'];
function check(ok,err){if(!ok)throw Error(err)}
function resolve(name,db){
  check(typeof name==='string'&&/^(UAT|RTP):[A-Z]{4}$/.test(name),'NEED_SOURCE');
  check(Object.hasOwn(db,name),'UNKNOWN');return db[name]
}
function revise(history,code,title,replace='',reason=''){
  check(/^[A-Z]{4}$/.test(code)&&typeof title==='string'&&typeof reason==='string'&&reason.trim(),'BAD_INPUT');
  const index=new Map(history.map(x=>[x.code,x]));
  check(!index.has(code),'RESERVED');
  check(!replace||index.get(replace)?.active,'NO_ACTIVE_SOURCE');
  check(title.trim(),'EMPTY_TITLE');const rev=(history.at(-1)?.rev||0)+1;
  return history.concat([...(replace?[{...index.get(replace),active:false,successor:code,rev,reason}]:[]),
    {code,title:title.trim(),rev,active:true,reason,previous:replace}])
}
function retire(history,code,reason){
 const old=history.filter(x=>x.code===code).at(-1);
 check(old?.active&&reason.trim(),'NO_ACTIVE_SOURCE');
 return history.concat([{...old,rev:history.at(-1).rev+1,active:false,reason}])
}
function start(){return {revision:1,fill:['F1','F2'],events:[]}}
function verdict(state,ob){
 if(!Number.isSafeInteger(ob.rev)||ob.rev!==state.revision)return 'STALE_VERSION';
 if(!Number.isSafeInteger(ob.from)||!Number.isSafeInteger(ob.to)||ob.from<0||ob.to<ob.from||ob.to-ob.from>60000)return 'STALE_TIME';
 const x=ob.codes;
 if(!Array.isArray(x)||x.length!==3||!x.every(c=>typeof c==='string'&&ids.some(i=>c===fmt+i)))return 'UNKNOWN';
 const slot=x[0].slice(fmt.length),i=['S1','S2'].indexOf(slot);
 if(i<0||!x[1].startsWith(fmt+'B')||!x[2].startsWith(fmt+'F'))return 'BAD_ORDER';
 if(x[1]!==fmt+'B'+(i+1))return 'WRONG_SLOT';
 if(x[2]!==fmt+state.fill[i])return 'WRONG_FILL';
 return 'MATCH_ONLY'
}
function record(s,ob){
 const outcome=verdict(s,ob);
 return {...s,events:[...s.events,{...ob,outcome}]}
}
function refill(s,stamp){
 check(s.fill[0]==='F1'&&Number.isSafeInteger(stamp),'ALREADY_CHANGED');
 return {revision:s.revision+1,fill:['F3','F2'],events:[...s.events,{outcome:'REFILL_B1',from:stamp,to:stamp,rev:s.revision}]}
}
function path(db,id){
 check(db.schema==='BSV-UAT01-5'&&Array.isArray(db.assets)&&Array.isArray(db.locations)&&Array.isArray(db.templates),'SCHEMA');
 const nodes=new Map(),templates=new Map();
 function put(map,key,item){check(typeof key==='string'&&key.trim()&&!map.has(key),'DUPLICATE_ID');map.set(key,item)}
 for(const t of db.templates)put(templates,t.key,t);
 for(const n of db.locations)put(nodes,n.id,{id:n.id,name:n.name,parent:n.parentId||''});
 for(const a of db.assets){
   const t=templates.get(a.template);check(t,'MISSING_TEMPLATE');
   put(nodes,a.id,{id:a.id,name:a.nickname||t.name,parent:a.placeId||'',code:t.code||'',status:t.classStatus||'UNVERIFIED',levels:t.levels||[],container:a.container===true})
 }
 const seen=new Set(),stack=[];
 check(id,'UNKNOWN');
 while(id){check(!seen.has(id),'CYCLE');seen.add(id);let n=nodes.get(id);check(n,'UNKNOWN');check(!stack.length||n.container!==false,'BAD_PARENT');stack.unshift(n);id=n.parent}
 return stack
}
return {fmt,ids,resolve,revise,retire,start,record,refill,verdict,path}
})();
if(typeof module!=='undefined')module.exports=Leaf;
