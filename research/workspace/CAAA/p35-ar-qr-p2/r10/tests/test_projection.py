import sys,unittest,copy,json,base64
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from bsv1_projection import AuthContext,project,export_signed
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from cryptography.hazmat.primitives import hashes
NOW=1797460000
A=AuthContext('10001','STORE-X')

def row(**kwargs):return {'tenant_id':A.tenant_id,'scope':A.scope,**kwargs}
def source():
    return {'tenant_id':A.tenant_id,'scope':A.scope,'complete':True,'source_revision':'test-1',
     'bindings':[row(source_kind='material',source_id='same-key',product_code='7',approved=True),row(source_kind='semifinished',source_id='same-key',product_code='8',approved=True)],
     'objects':[row(source_kind='material',source_id='same-key',approved=True,labelable=True,name='测试原料'),row(source_kind='semifinished',source_id='same-key',approved=True,labelable=True,name='测试预调')],
     'labels':[row(source_kind='semifinished',source_id='same-key',issued=True,identity='B1:CI2FM6ASGRBDJERUCI2FM6E2XQ',asset_id='a',fill_event_id='f',batch_id='b',produced_at=NOW-10,expires_at=NOW+1000,status='ACTIVE',batch_status='ACTIVE')],
     'recipes':[row(id='approved-path-1',name='测试成品（预调）',version='r1',finished_product_id='same-key',preparation_path='premix',approved=True,released=True,complete=True,ingredients=[{'source_kind':'semifinished','source_id':'same-key','amount':50,'unit':'mL'}])]}

def p(s):return project(s,A,revision=1,generated_at=NOW,valid_until=NOW+100)
class Projection(unittest.TestCase):
 def test_namespace(self):
    s,_=p(source());self.assertEqual(s['records'][0]['product_code'],'8');self.assertEqual(s['recipes'][0]['ingredients'][0]['product_code'],'8');self.assertEqual(len(s['products']),2)
 def test_signed(self):
    k=ec.generate_private_key(ec.SECP256R1());e,a=export_signed(source(),A,revision=1,generated_at=NOW,valid_until=NOW+100,now=NOW,private_key=k);sig=base64.urlsafe_b64decode(e['signature']+'==');k.public_key().verify(encode_dss_signature(int.from_bytes(sig[:32],'big'),int.from_bytes(sig[32:],'big')),e['payload'].encode(),ec.ECDSA(hashes.SHA256()));self.assertEqual(json.loads(e['payload'])['scope'],A.scope);self.assertEqual(a['counts']['records'],1)
 def test_no_private_fields(self):
    x=source();x['objects'][0]['cost']=123;x['recipes'][0]['private_note']='private';s,_=p(x);self.assertNotIn('cost',str(s));self.assertNotIn('private_note',str(s))
 def test_wrong_tenant(self):
    x=source();x['labels'][0]['tenant_id']='10002';self.assertRaises(ValueError,p,x)
 def test_wrong_store(self):
    x=source();x['objects'][0]['scope']='other';self.assertRaises(ValueError,p,x)
 def test_incomplete(self):
    x=source();x['complete']=False;self.assertRaises(ValueError,p,x)
 def test_collision(self):
    x=source();x['bindings'][1]['product_code']='7';self.assertRaises(ValueError,p,x)
 def test_unmapped(self):
    x=source();x['bindings'].pop();self.assertRaises(ValueError,p,x)
 def test_draft(self):
    x=source();x['recipes'][0]['released']=False;self.assertRaises(ValueError,p,x)
 def test_unissued(self):
    x=source();x['labels'][0]['issued']=False;self.assertRaises(ValueError,p,x)
 def test_nonphysical(self):
    x=source();x['objects'][0]['labelable']=False;self.assertRaises(ValueError,p,x)
 def test_duplicate_recipe(self):
    x=source();x['recipes'].append(copy.deepcopy(x['recipes'][0]));self.assertRaises(ValueError,p,x)
 def test_unit(self):
    x=source();x['recipes'][0]['ingredients'][0]['unit']='oz';self.assertRaises(ValueError,p,x)
 def test_stable_sort(self):
    x=source();s,a=p(x);x['objects'].reverse();x['bindings'].reverse();self.assertEqual((s,a),p(x))
 def test_blocked_batch_preserved(self):
    x=source();x['labels'][0]['batch_status']='BLOCKED';s,_=p(x);self.assertEqual(s['records'][0]['batch_status'],'BLOCKED')
if __name__=='__main__':unittest.main()
