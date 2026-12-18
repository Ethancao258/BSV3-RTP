import unittest,json
from pathlib import Path
from copy import deepcopy
import joint as j

class Joint(unittest.TestCase):
    def setUp(self):
        self.s=json.loads(Path(__file__).with_name('demo.json').read_text())
        self.data=self.s['snapshot']
        self.events=self.data['events']
        self.role=self.data['assignments'][0]
    def result(self,status):
        out=j.read(**self.s)
        self.assertIs(out['action_allowed'],False)
        self.assertEqual(out['status'],status,out)
        return out
    def test_all(self):
        self.assertEqual((len(j.links),len(j.types),len(j.blocks)),(796,90,72))
        for k,ps in j.links.items():
            self.assertEqual(j.query(k)['candidates'][0]['phy_candidates'],ps)
            for p in ps:self.assertIn(k,j.reverse[p])
    def test_prefix(self):
        self.assertEqual(len(j.query('NM:VBA')['candidates']),14)
        self.assertEqual(len(j.query('PHY:BOTL')['candidates']),14)
        self.assertEqual(j.query('瓶')['status'],'AMBIGUOUS')
        self.assertEqual(j.query('宇航钛合金手套')['status'],'UNKNOWN')
    def test_glass(self):
        self.assertIn('BREAKAGE_REVIEW',self.result('OBSERVATIONS_ONLY')['flags'])
    def test_polymer(self):
        self.events[3]['value']='polymer'
        self.events[4]['value']='reviewed_other'
        self.assertNotIn('DEFORMATION_REVIEW',self.result('OBSERVATIONS_ONLY')['flags'])
        self.events[2]['value']='compliant'
        self.assertIn('DEFORMATION_REVIEW',self.result('OBSERVATIONS_ONLY')['flags'])
        del self.events[2]
        self.assertIn('wall_response',self.result('INCOMPLETE')['missing'])
    def test_surface(self):
        self.events[1]['value']='wet'
        self.assertIn('SLIP_REVIEW',self.result('OBSERVATIONS_ONLY')['flags'])
    def test_token(self):
        self.s['token']='NM:VBAB'
        self.result('HOLD')
    def test_dup(self):
        self.data['assignments'].append(deepcopy(self.role))
        self.result('HOLD')
    def test_role(self):
        self.role['nm']='NM:VBAH'
        self.result('HOLD')
        self.s['expected_nm']=None
        self.assertEqual(self.result('OBSERVATIONS_ONLY')['nm'],'NM:VBAH')
    def test_pair(self):
        self.role['nm']=self.s['expected_nm']='NM:FWAA'
        self.result('HOLD')
    def test_revision(self):
        self.role['ref']['revision']='2'
        self.result('HOLD')
    def test_version(self):
        self.role['nm_version']='2.0.0'
        self.result('HOLD')
    def test_outdated(self):
        self.events[2]['until_ms']=self.s['now']
        self.result('HOLD')
    def test_context(self):
        self.s['context']='refilled'
        self.result('HOLD')
    def test_wrong_bottle(self):
        self.events[1]['ref']['subject']='asset-002'
        self.result('HOLD')
    def test_vision(self):
        self.events[2]['method']='vision'
        self.result('HOLD')
    def test_invalid(self):
        self.s['snapshot']={}
        self.result('HOLD')

if __name__=='__main__':unittest.main()
