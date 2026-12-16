import sys,unittest,json,time,base64
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from sign_snapshot import sign
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from cryptography.hazmat.primitives import hashes
class TestSign(unittest.TestCase):
 def setUp(self):
  self.now=int(time.time());self.key=ec.generate_private_key(ec.SECP256R1());self.snap={'schema':'bsv.ar.snapshot.v2','environment':'production','scope':'TEST','revision':1,'generated_at':self.now,'valid_until':self.now+1000,'products':[{'code':'ABC','name':'test','secret':'no'}],'records':[],'recipes':[],'private':'no'}
 def test_sign_and_minimize(self):
  e=sign(self.snap,self.key,'TEST',self.now);p=json.loads(e['payload']);self.assertNotIn('secret',p['products'][0]);self.assertNotIn('private',p);b=base64.urlsafe_b64decode(e['signature']+'==');self.key.public_key().verify(encode_dss_signature(int.from_bytes(b[:32],'big'),int.from_bytes(b[32:],'big')),e['payload'].encode(),ec.ECDSA(hashes.SHA256()))
 def test_wrong_scope(self):
  with self.assertRaises(ValueError):sign(self.snap,self.key,'OTHER',self.now)
 def test_stale(self):
  with self.assertRaises(ValueError):sign(self.snap,self.key,'TEST',self.now+1001)
if __name__=='__main__':unittest.main()
