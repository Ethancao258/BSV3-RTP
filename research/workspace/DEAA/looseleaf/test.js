const L=require('./core.js'),A=require('node:assert/strict');
let i=0;function test(name,fn){fn();console.log(++i,name,'OK')}
const map={'UAT:AAAA':'fixture','RTP:AAAA':'other'}
test('no bare keys',()=>A.throws(()=>L.resolve('AAAA',map),/NEED_SOURCE/))
test('distinct scopes',()=>A.notEqual(L.resolve('UAT:AAAA',map),L.resolve('RTP:AAAA',map)))
let h=L.revise([],'AAAA','example','','first')
test('append replacement',()=>{let r=L.revise(h,'AAAB','test','AAAA','changed');A.equal(h.length,1);A.equal(r[1].active,false);A.equal(r[1].successor,'AAAB')})
test('no reuse',()=>A.throws(()=>L.revise(L.retire(h,'AAAA','old'),'AAAA','new','','retry'),/RESERVED/))
let s=L.start(),t=L.refill(s,2)
function trial(name,expect,codes='S1 B1 F1',state=s,d={}){
 test(name,()=>A.equal(L.verdict(state,{codes:codes.split(' ').map(x=>L.fmt+x),from:1,to:2,rev:state.revision,...d}),expect))
}
trial('baseline','MATCH_ONLY');trial('second','MATCH_ONLY','S2 B2 F2');trial('swap','WRONG_SLOT','S1 B2 F2')
trial('old fill','WRONG_FILL','S1 B1 F1',t);trial('new fill','MATCH_ONLY','S1 B1 F3',t)
trial('unknown','UNKNOWN','S1 B3 F1');trial('extra','UNKNOWN','S1 B1 F1 F1');trial('order','BAD_ORDER','B1 S1 F1')
trial('cross revision','STALE_VERSION','S1 B1 F3',t,{rev:1});trial('timeout','STALE_TIME',undefined,s,{to:60002})
test('repeat fill',()=>A.throws(()=>L.refill(t,4)))
const db={schema:'BSV-UAT01-5',assets:[{id:'a',placeId:'b',template:'x'},{id:'b',placeId:'c',container:true,template:'x'}],templates:[{key:'x',name:'fixture'}],locations:[{id:'c'}]}
test('inherited location',()=>A.deepEqual(L.path(db,'a').map(x=>x.id),['c','b','a']))
test('relocation',()=>{db.assets[1].placeId='d';db.locations.push({id:'d'});A.equal(L.path(db,'a')[0].id,'d')})
test('orphan',()=>A.throws(()=>L.path(db,'z'),/UNKNOWN/))
test('loop',()=>{db.assets[1].placeId='b';A.throws(()=>L.path(db,'a'),/CYCLE/)})
test('duplicate',()=>{db.locations.push({id:'a'});A.throws(()=>L.path(db,'a'),/DUPLICATE_ID/)})
