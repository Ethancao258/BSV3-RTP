"""NINEMELD NM 1.0.0. Python 3.10+, standard library. No issuer or hardware control."""
from pathlib import Path
import hashlib, json, re, unicodedata, sqlite3, sys
ROOT=Path(__file__).resolve().parent
VERSION='1.0.0'
SCENES={'B':'酒吧','R':'餐厅','T':'奶茶店','K':'后厨','H':'家庭'}
AMBIG={'水':'饮用水 工艺用水 清洗用水 废水','酒':'啤酒 金酒 威士忌 中国白酒','冰箱':'冷藏柜 冷冻柜 冷藏冷冻一体冰箱 工作台下冷柜','冰':'食用冰块 碎冰 冰球 冷却用非食用冰','柠檬':'青柠 黄柠檬','柠檬汁':'青柠汁 黄柠檬汁','西柚汁类':'西柚汁 红西柚汁','瓶':'水瓶 预调瓶 酒瓶 糖浆瓶','奶':'牛奶 燕麦奶 椰奶','茶':'红茶叶 红茶汤 绿茶叶 绿茶汤','杯':'高球杯 玻璃水杯 一次性纸杯 量杯','杯子':'高球杯 玻璃水杯 一次性纸杯 马克杯','糖':'白砂糖 单糖浆 果糖浆 黑糖','洗液':'洗洁精 酒路清洗剂 洗杯机漂洗剂','冰箱格':'冷冻格位 冷藏格位','抹布类':'抹布 台面清洁布 杯布'}
BEHAVIOR={'水瓶':'water_bottle.n.01','饮用水':'water.n.06','预调瓶':'bottle.n.01','酒瓶':'bottle.n.01','糖浆瓶':'bottle.n.01','果汁瓶':'bottle.n.01'}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def norm(x):
 require(isinstance(x,str) and 0<len(x.strip())<=160,'BAD_TERM')
 return unicodedata.normalize('NFKC',x).strip().casefold()
def identity(domain,tenant,field,value):
 # Opaque identifiers. No normalization or delimiter concatenation.
 for s in (domain,tenant,field,value):require(type(s)==str and s and s==s.strip(),'BAD_REF')
 return json.dumps([domain,tenant,field,value],separators=(',',':'),ensure_ascii=False)
def profile(a,p,n):
 if a=='空间':return 'place','parent_id frame_id pose_m_rad observed_at'
 if a in ('液食','食材') or p=='化学' or (p=='耗材' and n not in '毛巾 桌布 围裙 工服 浴巾 床单 枕套 被罩 窗帘'.split()) or n in '垃圾袋 一次性手套 牙膏 护肤品 保鲜膜'.split():
  return 'material','material_id stock_lot_id batch_id qty unit expires_at review_status'
 if a=='容器':return 'asset','asset_id capacity_ml tare_g material clean_state fill_id'
 if a=='设备':return 'asset','asset_id model power_state interlock_id service_state'
 if p=='计量' or p=='传感':return 'asset','asset_id range unit calibration_ref calibrated_until'
 return 'asset','asset_id material dimensions_mm mass_g condition'
def risk(p,n):
 flags=[]
 if p in ('非饮','化学','保洁','废弃') or n in ('冷却用非食用冰','喷雾瓶','酒路清洗桶'):flags.append('隔离非出品')
 if p in ('压力','能源','动力','热机','机器人','安全','切配','冷机','清机','水路') or n in ('餐刀','海马刀','冰箱门','高压锅','碳酸气泡瓶'):flags.append('专项评估')
 if p in ('酒','预调','出品') or n in ('料酒','无醇啤酒类饮品'):flags.append('核酒精属性')
 if n!='冷却用非食用冰' and p in ('乳饮','配料','生鲜','干料','果汁','糖浆','预调','调味','茶咖','出品','即食','冰','水'):flags.append('核食品状态')
 if p in ('容器','玻璃','锅具','工具','切配'):flags.append('核材质与清洁')
 return flags+['未授权动作']
def parse(raw):
 records={};names={};prefixes=set()
 for line in raw.splitlines():
  if not line.strip() or line.startswith('#'):continue
  abc,a,b,c,p,*words=line.split()
  require(re.fullmatch('[A-Z]{3}',abc) and abc not in prefixes and words,'PREFIX')
  prefixes.add(abc)
  for word in words:
   z,sc,rtp,t=word.split(':')
   code='NM:'+abc+z
   name,*aliases=t.split('|')
   require(re.fullmatch('[A-Z]',z) and code not in records,'DUP_CODE')
   require(sc and set(sc)<=SCENES.keys() and len(set(sc))==len(sc),'SCENE')
   require(rtp=='-' or re.fullmatch('[A-Z]{4}',rtp),'RTP')
   for label in [name]+aliases:
    key=norm(label);require(key not in names and key not in AMBIG,'DUP_TERM '+key);names[key]=code
   kind,fields=profile(a,p,name)
   records[code]=dict(id=code,path=[a,b,c,name],aliases=aliases,scenes=list(sc),profile=p,kind=kind,collect=fields.split(),checks=risk(p,name),rtp_candidate=None if rtp=='-' else 'RTP:'+rtp,behavior_candidate=BEHAVIOR.get(name),status='active')
 return records,names
def release():
 raw=(ROOT/'registry.txt').read_bytes()
 manifest=json.loads((ROOT/'manifest.json').read_text())
 require(manifest['version']==VERSION and manifest['namespace']=='NM','VERSION')
 require(set(manifest['sha256'])=={'registry.txt','nmdict.py'},'INCOMPLETE_MANIFEST')
 for name,sha in manifest['sha256'].items():
  payload=raw if name=='registry.txt' else (ROOT/name).read_bytes()
  require(hashlib.sha256(payload.replace(b'\r\n',b'\n')).hexdigest()==sha,'HASH '+name)
 r,n=parse(raw.decode())
 require(len(r)==manifest['count'],'COUNT')
 return r,n
def resolve(key,db=None):
 db=db or release();r,n=db
 require(isinstance(key,str),'BAD_TERM')
 status='UNKNOWN';hits=[]
 if key in r:status='CONCEPT';hits=[key]
 elif re.fullmatch('[A-Za-z]{4}',key) and norm(key) not in n:status='NEED_NAMESPACE'
 elif ':' in key:status='EXTERNAL_OR_INVALID'
 elif norm(key) in AMBIG:status='AMBIGUOUS';hits=[n[norm(t)] for t in AMBIG[norm(key)].split()]
 elif norm(key) in n:status='TERM_ONLY';hits=[n[norm(key)]]
 return dict(version=VERSION,status=status,candidates=hits,action_allowed=False)
def check_binding(plan,seen,now_ms,max_age_ms):
 # Evidence comparison only. Reference strings must already be issuer-validated.
 fields=('tenant_id','store_id','asset_id','place_id','material_id','stock_lot_id','batch_id','fill_id','label_id','revision','concept_id')
 if not isinstance(plan,dict) or not isinstance(seen,dict):return 'HOLD_FORMAT'
 if not all(type(plan.get(k)) is str and plan[k].strip() and plan[k]==plan[k].strip() and plan[k]==seen.get(k) for k in fields):return 'HOLD_BINDING'
 row=release()[0].get(plan['concept_id'])
 if not row or row['kind']!='material' or '隔离非出品' in row['checks'] or plan.get('dictionary_version')!=VERSION or seen.get('dictionary_version')!=VERSION:return 'HOLD_DICT'
 at=seen.get('observed_ms');end=seen.get('expires_ms')
 if not all(type(x) is int and x>=0 for x in [at,now_ms,max_age_ms,end]) or not (0<=now_ms-at<=max_age_ms and now_ms<end):return 'HOLD_TIME'
 if seen.get('verified') is not True or seen.get('conflict') is not False or seen.get('revoked') is not False:return 'HOLD_TRUST'
 return 'EVIDENCE_MATCH_ONLY'
def lookup_product(rows,field,key):
 # Each query uses a single tenant, release and source snapshot supplied by the caller.
 require(field in ('display_code','code','sku','label_code') and type(key)==str and key.strip()==key and key,'INVALID_SELECTOR')
 hits=[r for r in rows if type(r.get(field)) is str and r[field]==key]
 if len(hits)!=1:return {'status':'DUPLICATE' if hits else 'UNKNOWN','action_allowed':False}
 row=hits[0];sku=row.get('sku')
 require(type(sku)==str and sku and sum(r.get('sku')==sku for r in rows)==1,'BAD_SKU')
 return {'status':'CROSSWALK_ONLY','sku':sku,'action_allowed':False}
def guard(old,new):
 # Flat release comparison for future versions. Tombstones remain addressable.
 for code,row in old.items():
  require(code in new,'MISSING_HISTORY')
  item=new[code];require(item['id']==code and row['kind']==item['kind'] and row['path'][-1]==item['path'][-1],'REUSE')
  require(row['status']!='retired' or item['status']=='retired','REVIVAL')
  if item!=row:require(item.get('reason') and item.get('reviewer'),'REVIEW')
 for k,v in new.items():
  require(v['status'] in ('active','retired') and k==v['id'] and re.fullmatch('NM:[A-Z]{4}',k),'INVALID_PAGE')
  if k not in old:require(v.get('reason') and v.get('reviewer'),'NEW_REVIEW')
  for target in v.get('successors',[]):require(v['status']=='retired' and target in new and new[target]['status']=='active','BAD_SUCCESSOR')
def export(folder):
 r,n=release();out=Path(folder);out.mkdir(parents=True,exist_ok=True)
 obj=dict(version=VERSION,scenes=SCENES,records=list(r.values()),ambiguous={q:resolve(q,(r,n))['candidates'] for q in AMBIG})
 (out/'nm.json').write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
 with sqlite3.connect(out/'nm.sqlite') as db:
  db.executescript('CREATE TABLE IF NOT EXISTS nm_concept(id TEXT PRIMARY KEY,version TEXT NOT NULL,body TEXT NOT NULL);CREATE TABLE IF NOT EXISTS nm_term(term TEXT PRIMARY KEY,id TEXT REFERENCES nm_concept(id));')
  db.execute('DELETE FROM nm_term');db.execute('DELETE FROM nm_concept')
  db.executemany('INSERT INTO nm_concept VALUES(?,?,?)',[(k,VERSION,json.dumps(v,ensure_ascii=False)) for k,v in r.items()])
  db.executemany('INSERT INTO nm_term VALUES(?,?)',list(n.items()))
 return obj
if __name__=='__main__':
 if len(sys.argv)==3 and sys.argv[1]=='export':print(len(export(sys.argv[2])['records']))
 else:print(json.dumps(resolve(sys.argv[1]),ensure_ascii=False))
