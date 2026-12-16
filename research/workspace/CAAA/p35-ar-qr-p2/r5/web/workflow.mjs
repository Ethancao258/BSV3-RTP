// Read-only business guidance. No physical acceptance or authorization.
export const MAX_OVERLAY_AGE_MS=400;
export function usableFrame(frame,now,geometry){
  return !!frame && Number.isFinite(now) && now>=frame.capturedAt && now-frame.capturedAt<=MAX_OVERLAY_AGE_MS && frame.geometry===geometry;
}
export function frameKey(w,h,rotation){return `${w}:${h}:${rotation}`}
export function selectTargets(hits,targets){
  const byCode=new Map();
  for(const h of hits){if(!h.eligible_match||!h.identity||!Number.isFinite(h.printed_expiry))continue;const a=byCode.get(h.product_code)||[];a.push(h);byCode.set(h.product_code,a)}
  const preferred=new Set();for(const a of byCode.values()){a.sort((x,y)=>x.printed_expiry-y.printed_expiry||x.identity.localeCompare(y.identity));preferred.add(a[0].identity)}
  const matches=new Set(byCode.keys());const missing=[...new Set(targets.map(t=>t.product_code))].filter(c=>!matches.has(c));
  return {hits:hits.map(h=>({...h,preferred:preferred.has(h.identity),alternate:h.eligible_match&&!preferred.has(h.identity)})),missing,matched:matches.size};
}
export function reviewSession(history,hits,now){
  for(const h of hits){if(!h.identity)continue;const previous=history.get(h.identity);history.set(h.identity,{identity:h.identity,name:h.name,display:h.display,observedAt:now,firstSeenAt:previous?.firstSeenAt??now,printed_expiry:h.printed_expiry,physical_verified:false,use_authorized:false})}
  return [...history.values()].filter(h=>['EXPIRED','BLOCKED','CONFLICT','DUPLICATE','UNVERIFIED','UNKNOWN','CLOCK_UNKNOWN'].includes(h.display));
}
export function freshSnapshot(s,now,clockOK){return !!s&&clockOK&&now>=s.generated_at&&now<s.valid_until}
// Offline readiness only when SW controls this page AND all required assets exist.
export async function inspectOffline({controller,cache,assets,decoderReady}){
 if(!controller)return {ready:false,reason:'OFFLINE_NOT_CONTROLLED'};
 if(!decoderReady)return {ready:false,reason:'DECODER_NOT_VERIFIED'};
 for(const a of assets)if(!await cache.match(a))return {ready:false,reason:'ASSET_MISSING',asset:a};
 return {ready:true,reason:'CACHE_READY_NOT_DEVICE_ACCEPTANCE'};
}
