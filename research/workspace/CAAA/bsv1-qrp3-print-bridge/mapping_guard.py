"""Structural validation of a private authoritative export. Never allocates IDs or writes a DB."""
import json,sys
from datetime import datetime,timezone
from pathlib import Path
from p3 import _num

def validate(doc, frozen, prior=None):
    if doc.get('schema')!='bsv.qrp3.product-map.candidate.v1' or doc.get('environment') not in ('production','demo'):
        raise ValueError('unassigned environment/schema')
    tenant=doc.get('tenant_id');_num(tenant,2**64-1)
    for k in ('allocation_authority','source_ref'):
        if not isinstance(doc.get(k),str) or not doc[k].strip():raise ValueError('authority evidence missing: '+k)
    rows=doc.get('products');seen={};ids=set();original=set()
    if not isinstance(rows,list):raise ValueError('product list required')
    for r in rows:
        if r.get('tenant_id')!=tenant:raise ValueError('tenant mismatch')
        n=r.get('product_id');_num(n,2**32-1)
        key=r.get('legacy_sku');o=r.get('original_product_id')
        if key not in frozen or key in seen or n in ids or not isinstance(o,str) or not o.strip() or o in original:raise ValueError('missing or duplicate identity')
        if any(r.get(k)!=frozen[key][k] for k in ('human_code','product_name','category')):raise ValueError('frozen catalog mismatch')
        if r.get('status') not in ('ACTIVE','RETIRED'):raise ValueError('status')
        d=datetime.fromisoformat(r['created_at'])
        if d.tzinfo is None or d>datetime.now(timezone.utc):raise ValueError('allocation timestamp')
        seen[key]=r;ids.add(n);original.add(o)
    if set(seen)!=set(frozen):raise ValueError('incomplete frozen catalog')
    if prior is not None:
        if prior.get('tenant_id')!=tenant or prior.get('environment')!=doc['environment']:raise ValueError('registry scope changed')
        for old in prior['products']:
            key=old['legacy_sku'];new=seen.get(key)
            if not new or any(new[k]!=old[k] for k in ('tenant_id','product_id','original_product_id','legacy_sku','created_at')):raise ValueError('historical identity changed or removed')
            if old['status']=='RETIRED' and new['status']!='RETIRED':raise ValueError('retired identity reactivation requires authority review')
    return {'shape_ok':True,'rows':len(rows),'allocation_authority_verified':False,'production_go':False}

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--mapping',required=True);a.add_argument('--prior');x=a.parse_args()
    base=json.loads((Path(__file__).parent/'private_mapping.template.json').read_text(encoding='utf-8'));frozen={r['legacy_sku']:r for r in base['products']}
    try: print(json.dumps(validate(json.loads(Path(x.mapping).read_text(encoding='utf-8')),frozen,json.loads(Path(x.prior).read_text(encoding='utf-8')) if x.prior else None)))
    except (ValueError,KeyError,TypeError) as e: print(json.dumps({'shape_ok':False,'reason':str(e),'production_go':False},ensure_ascii=False));sys.exit(2)
