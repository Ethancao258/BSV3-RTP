import unittest,copy,json
import physical as p
sample=json.loads((p.ROOT/'sample.json').read_text('utf8'))
def ev():return copy.deepcopy(sample)
def read(d):return p.review(**d)
class Physical(unittest.TestCase):
 def test_lock_and_inventory(self):
  p.verify(); t=p.dictionary()
  self.assertEqual(len(t),90)
  self.assertEqual(len({a['en'] for a in t.values()}),90)
  self.assertNotIn('sku',json.dumps(t).lower())
  self.assertNotIn('圆身',json.dumps(t,ensure_ascii=False))
 def test_bridge(self):
  old=p.read('legacy.tsv'); self.assertEqual(len(old),len({i['source'] for i in old}));self.assertEqual(len(old),796)
  extra=p.read('sectors.tsv');self.assertEqual(len(extra),85)
  t=p.dictionary()
  self.assertEqual({k for i in old for k in i['suggestions'].split('|') if k}|{i['suggestion'] for i in extra},set(t))
  self.assertEqual(p.candidates('NM:VBAB'),['PHY:BOTL']);self.assertFalse(p.candidates('玩具'))
  self.assertFalse(p.candidates('BAAA'))
 def test_geometry_wall_independent(self):
  for shape in ['round','square','oval','irregular']:
   for wall in ['rigid','compliant','flexible']:
    d=ev();d['events'][0]['value']=shape;d['events'][2]['value']=wall
    r=read(d);self.assertEqual(r['ref']['type'],'PHY:BOTL');self.assertFalse(r['action_allowed'])
 def test_no_vision_inference(self):
  d=ev();d['events'].pop()
  self.assertEqual(read(d)['missing'],['wall_response'])
  d=ev();d['events'][2]['method']='vision';self.assertEqual(read(d)['reason'],'BAD_METHOD')
 def test_conflicts(self):
  d=ev();d['events'].append(copy.deepcopy(d['events'][0]));self.assertEqual(read(d)['status'],'OBSERVATIONS_ONLY')
  d['events'][-1]['value']='square';self.assertEqual(read(d)['reason'],'REPLAY_CONFLICT')
  d['events'][-1]['event']='other';self.assertEqual(read(d)['reason'],'MULTIPLE_OBSERVATIONS')
 def test_bad_evidence(self):
  for bad in [dict(zone='cap'),dict(context='C'),dict(until_ms=1010),dict(at_ms=1020),dict(property='width_mm',value=True),dict(value='bottle'),dict(property='mass_g',value=float('nan'),method='scale'),dict(sku='x'),dict(source=None)]:
   d=ev();d['events'][0].update(bad);self.assertEqual(read(d)['status'],'HOLD')
  for k in sample['ref']:
   d=ev();d['events'][0]['ref'][k]='other';self.assertEqual(read(d)['status'],'HOLD')
 def test_pose(self):
  d=ev();d['events'][0].update(property='pose',value=dict(frame='station',xyz_m=[0,1,0],xyzw=[0,0,0,1]))
  d['required']=['pose'];self.assertEqual(read(d)['status'],'OBSERVATIONS_ONLY')
  d['events'][0]['value']['xyzw']=[0]*4;self.assertEqual(read(d)['status'],'HOLD')
 def test_scan(self):
  a=dict(ref=sample['ref'],token='test-a',start_ms=1000,until_ms=2000,active=True)
  def scan(rows,token='test-a'):return p.scan(rows,'demo','local',token,1010)
  self.assertEqual(scan([a]),sample['ref'])
  for r in [[],[a,a],[dict(a,active=False)],[dict(a,until_ms=1010)],[dict(a,start_ms=1011)],[dict(a,ref=dict(a['ref'],sku='x'))]]:
   with self.assertRaises(ValueError):scan(r)
  with self.assertRaises(ValueError):scan([a],'TEST-A')
 def test_same_type_different_id(self):
  b=sample['ref'];self.assertNotEqual(p.binding(b),p.binding(dict(b,subject='asset-002')))
  with self.assertRaises(ValueError):p.binding(dict(b,type='NM:VBAB'))
 def test_one_to_many(self):
  b=sample['ref']
  links=[('demo-a','fill-1',b),('demo-b','fill-2',b),('demo-a','fill-3',dict(b,subject='asset-002',type='PHY:BAGS'))]
  self.assertEqual(links[0][2],links[1][2]);self.assertNotEqual(links[0][2]['type'],links[2][2]['type'])
  self.assertEqual(len(set(i[1] for i in links)),3)
if __name__=='__main__':unittest.main(verbosity=2)
