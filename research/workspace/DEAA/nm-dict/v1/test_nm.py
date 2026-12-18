import tempfile, unittest, json, sqlite3,copy
from pathlib import Path
import nmdict as m
D=m.release();R,N=D
def q(k):return m.resolve(k,D)
class Test(unittest.TestCase):
 def test_full_release(self):
  self.assertEqual(len(R),796)
  for x,row in R.items():
   self.assertEqual(q(x)['candidates'],[x]);self.assertEqual(len(row['path']),4)
   for v in [row['path'][-1]]+row['aliases']:
    self.assertEqual(q(v)['candidates'],[x]);self.assertFalse(q(v)['action_allowed'])
 def test_scopes(self):
  self.assertEqual(q('BAAA')['status'],'NEED_NAMESPACE')
  for k in ('RTP:BAAA','UAT:BAAA','NM:ZZZZ','NM:vbab','DRAFT:VBAA'): self.assertFalse(q(k)['candidates'])
  self.assertNotEqual(m.identity('catalog','1','product_id','12'),m.identity('qrp3','1','product_id','12'))
  self.assertNotEqual(m.identity('inventory','1','stock_lot_id','a'),m.identity('production','1','batch_id','a'))
 def test_rtp(self):
  source=m.ROOT.parents[4]/'dictionary/public-v3.2-index.json'
  keys={'RTP:'+x['code'] for x in json.loads(source.read_text(encoding='utf8'))['nodes']}
  self.assertEqual(len(keys),382)
  self.assertFalse({x['rtp_candidate'] for x in R.values() if x['rtp_candidate']}-keys)
 def test_ambiguous(self):
  for k in m.AMBIG:self.assertGreater(len(q(k)['candidates']),1)
  self.assertEqual(q('测试库外新产品')['status'],'UNKNOWN')
  self.assertEqual(q('CO2气瓶'),q('二氧化碳气瓶'))
 def test_reject_corrupt(self):
  for t in ('A:B:BAAA:甲 A:R:BAAA:乙','A:B:BAAA:甲 B:R:BAAA:甲','A:X:BAAA:甲','A:R:-:冰箱'):
   with self.assertRaises(ValueError):m.parse('ABC 一 二 三 类 '+t)
 def test_refusal(self):
  old={'NM:AAAA':dict(id='NM:AAAA',kind='asset',path=['a','b','c','瓶'],status='active')}
  new=copy.deepcopy(old);new['NM:AAAA'].update(status='retired',reason='duplicate',reviewer='fixture')
  m.guard(old,new)
  for a,b in ((new,old),(old,{}),(old,{'NM:AAAA':dict(old['NM:AAAA'],kind='material')})):
   with self.assertRaises(ValueError):m.guard(a,b)
 def test_opaque_sku(self):
  rows=[dict(display_code='Xy1',code='XX8',sku='other',label_code='XY1')]
  self.assertEqual(m.lookup_product(rows,'display_code','Xy1')['sku'],'other')
  self.assertEqual(m.lookup_product(rows,'code','XY1')['status'],'UNKNOWN')
  self.assertEqual(m.lookup_product(rows*2,'code','XX8')['status'],'DUPLICATE')
 def test_flat_export(self):
  with tempfile.TemporaryDirectory() as tmp:
   m.export(tmp)
   with sqlite3.connect(Path(tmp)/'nm.sqlite') as db:
    self.assertEqual(db.execute('select count(*) from nm_term').fetchone()[0],len(N))
    self.assertEqual(db.execute('select count(*) from nm_concept').fetchone()[0],len(R))
 def test_example(self):
  x=json.loads((m.ROOT/'example.json').read_text(encoding='utf8'))
  self.assertEqual(m.check_binding(x['plan'],x['seen'],x['now_ms'],x['max_age_ms']),x['expected'])
  self.assertFalse(x['action_allowed'])
 def test_evidence(self):
  p={k:k for k in 'tenant_id store_id asset_id place_id material_id stock_lot_id batch_id fill_id label_id revision'.split()}
  p.update(concept_id=N['饮用水'],dictionary_version=m.VERSION)
  s=dict(p,observed_ms=2000,expires_ms=2200,verified=True,revoked=False,conflict=False)
  self.assertEqual(m.check_binding(p,s,2100,110),'EVIDENCE_MATCH_ONLY')
  for k in p:self.assertTrue(m.check_binding(p,{**s,k:'changed'},2100,110).startswith('HOLD'))
  for bad in [dict(expires_ms=2100),dict(observed_ms=True),dict(observed_ms=1900),dict(observed_ms=2101),dict(conflict=True),dict(verified=1),dict(revoked=None)]:
   self.assertTrue(m.check_binding(p,{**s,**bad},2100,110).startswith('HOLD'))
  for w in ['酒瓶','冷藏格位','清洗用水','冷却用非食用冰','洗洁精']:
   self.assertEqual(m.check_binding(dict(p,concept_id=N[w]),dict(s,concept_id=N[w]),2100,110),'HOLD_DICT')
if __name__=='__main__':unittest.main(verbosity=2)
