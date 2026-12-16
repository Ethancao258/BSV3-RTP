"""Read-only adapter of an authorized, consistent BSV1 export to the frozen AR v3 payload.
No SQL, no ID allocation, no approval inference, no production I/O. Gateway must
establish AuthContext from the actual server session, never from client fields.
The export is a normalized internal adapter contract, NOT a claim about live SQL schema.
"""
from dataclasses import dataclass
import hashlib,json
from p3 import _num
from sign_p3_snapshot import sign

@dataclass(frozen=True)
class AuthContext:
    tenant_id: str
    scope: str


def require(ok, reason):
    if not ok: raise ValueError(reason)


def string(x): return isinstance(x,str) and bool(x.strip()) and x==x.strip()


def key(row):
    k=(row['source_kind'],row['source_id'])
    require(k[0] in ('material','semifinished','product') and string(k[1]),'source identity')
    return k


def project(source, auth, *, revision, generated_at, valid_until):
    _num(auth.tenant_id,2**64-1)
    require(string(auth.scope),'scope required')
    require(source.get('tenant_id')==auth.tenant_id and source.get('scope')==auth.scope,'export scope mismatch')
    require(source.get('complete') is True and string(source.get('source_revision')),'incomplete or unversioned source export')
    require(type(revision) is int and 1<=revision<=2**53-1,'revision')
    require(type(generated_at) is int and type(valid_until) is int and generated_at<valid_until<=generated_at+86400,'window')
    for f in ('bindings','objects','labels','recipes'):
        require(isinstance(source.get(f),list),'missing export section: '+f)
    # Bindings are issued by the existing P35/BSV1 identity owner; never derive a
    # new code by hashing a name, truncating an ID, or assigning by row number.
    mapping={}; used={}
    def scoped(row):
        require(row.get('tenant_id')==auth.tenant_id and row.get('scope')==auth.scope,'row outside authorized scope')
    for row in source['bindings']:
        scoped(row);k=key(row); code=row['product_code'];_num(code,2**32-1)
        require(row.get('approved') is True,'binding unapproved')
        require(k not in mapping and code not in used,'duplicate or ambiguous binding')
        mapping[k]=code;used[code]=k
    products={}
    for row in source['objects']:
        scoped(row); k=key(row)
        require(k in mapping,'unmapped physical material')
        require(row.get('approved') is True and row.get('labelable') is True and string(row.get('name')),'unapproved or nonphysical catalog object')
        code=mapping[k];require(code not in products,'duplicate object')
        products[code]={'code':code,'name':row['name']}
    records=[]
    for row in source['labels']:
        scoped(row);k=key(row);require(k in mapping and mapping[k] in products,'label references absent physical material')
        require(row.get('issued') is True,'unissued label')
        r={f:row[f] for f in ('identity','asset_id','fill_event_id','batch_id','produced_at','expires_at','status','batch_status')}
        r['product_code']=mapping[k]
        if 'legacy_code' in row:r['legacy_code']=row['legacy_code']
        records.append(r)
    recipes=[]; ids=set()
    for row in source['recipes']:
        scoped(row)
        require(row.get('approved') is True and row.get('released') is True and row.get('complete') is True,'unapproved, unreleased or incomplete recipe')
        require(all(string(row.get(f)) for f in ('id','name','version','finished_product_id','preparation_path')),'missing recipe identity/path')
        # id identifies the approved preparation choice, not only the sales SKU.
        require(row['id'] not in ids,'multiple active versions or paths share recipe ID');ids.add(row['id'])
        require(isinstance(row.get('ingredients'),list) and bool(row['ingredients']),'missing ingredients')
        items=[]
        for ing in row['ingredients']:
            k=key(ing);require(k in mapping and mapping[k] in products,'recipe references absent physical material')
            require(ing.get('unit') in ('mL','g','件','滴'),'unapproved unit conversion')
            items.append({'product_code':mapping[k],'amount':ing['amount'],'unit':ing['unit']})
        recipes.append({'id':row['id'],'name':row['name'],'version':row['version'],'ingredients':items})
    # Stable ordering (ingredient ordering remains source-approved).
    snap={'schema':'bsv.ar.snapshot.v3','environment':'production','tenant_id':auth.tenant_id,'scope':auth.scope,'revision':revision,'generated_at':generated_at,'valid_until':valid_until,'products':sorted(products.values(),key=lambda x:int(x['code'])),'records':sorted(records,key=lambda x:x['identity']),'recipes':sorted(recipes,key=lambda x:x['id'])}
    # Evidence digest for private server audit, never a public-data export.
    provenance={'source_revision':source['source_revision'],'projection_sha256':hashlib.sha256(json.dumps(snap,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest(),'counts':{k:len(snap[k]) for k in ('products','records','recipes')}}
    return snap,provenance


def export_signed(source,auth,*,revision,generated_at,valid_until,now,private_key):
    snap,audit=project(source,auth,revision=revision,generated_at=generated_at,valid_until=valid_until)
    return sign(snap,private_key,auth.tenant_id,auth.scope,now),audit
