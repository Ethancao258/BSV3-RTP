import unittest,sys,time,json,uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from sign_p3_snapshot import sign
from p3 import b32
from cryptography.hazmat.primitives.asymmetric import ec
class Sign3(unittest.TestCase):
 def setUp(self):
  self.n=int(time.time());self.k=ec.generate_private_key(ec.SECP256R1());self.d=dict(schema='bsv.ar.snapshot.v3',environment='production',tenant_id='1',scope='S1',revision=1,generated_at=self.n,valid_until=self.n+300,products=[dict(code='1',name='test',secret='DO_NOT_COPY')],records=[],recipes=[])
 def test_tenant_wrong(self):
  with self.assertRaises(ValueError):sign(self.d,self.k,'2','S1',self.n)
 def test_only_authorized_fields(self):
  e=sign(self.d,self.k,'1','S1',self.n);p=json.loads(e['payload']);self.assertEqual(p['tenant_id'],'1');self.assertNotIn('secret',p['products'][0]);self.assertEqual(len(e['signature']),86)
 def test_bad_product(self):
  self.d['products'][0]['code']='4294967296'
  with self.assertRaises(ValueError):sign(self.d,self.k,'1','S1',self.n)
 def test_conflicting_active_asset(self):
  r=dict(identity='B1:'+b32(uuid.uuid4().bytes),product_code='1',asset_id='a',fill_event_id='f',batch_id='b',status='ACTIVE',batch_status='ACTIVE',produced_at=self.n-1,expires_at=self.n+100);self.d['records']=[r,{**r,'identity':'B1:'+b32(uuid.uuid4().bytes)}]
  with self.assertRaises(ValueError):sign(self.d,self.k,'1','S1',self.n)
