import unittest,csv,tempfile,statistics,time,json
from scene import Scene,j,Path
D=Path(__file__).parent
with (D/'cases.tsv').open(encoding='utf8') as f:
    CASES=list(csv.DictReader(f,delimiter='\t'))
def register(i,site=None):
    row=CASES[i%25]
    return dict(site=site or row['site'],issuer='sim',subject=str(i),eid=str(i),op='REGISTER',
        rev=1,at=1,until=1000,source='registry',nm='NM:'+row['nm'],phy='PHY:'+row['phy'],home='rack')
def event(i,n,op,**kw):
    src=dict(SIGHT='verified_track',USE='workflow',REFILL='fill_station',LEARN='independent_witness',
             FORGET='revocation',RETIRE='registry')
    return dict(site=CASES[i%25]['site'],issuer='sim',subject=str(i),eid=f'{i}-{n}',op=op,rev=n,
                at=n,until=n+20,source=src[op],**kw)
def digest():
    db=Scene()
    for i in range(25): db.apply(register(i))
    counts=[]
    for i,row in enumerate(CASES):
        r=register(i)
        global_codes=j.reverse[r['phy']]
        local=[k for k in global_codes if any(z['site']==r['site'] and k=='NM:'+z['nm'] and z['phy']==row['phy'] for z in CASES)]
        codes=db.candidates(r['site'],phy=r['phy'])['codes']
        assert set(codes)==set(global_codes) and set(codes[:len(local)])==set(local)
        counts.append([len(global_codes),len(local)])
    return counts
class Tests(unittest.TestCase):
    def setUp(self):
        self.s=Scene()
        self.s.apply(register(0))
    def gallery(self,key='blue',site='酒吧',now=10):
        return self.s.candidates(site,signature=key,now=now)['codes']
    def status(self,t):
        return self.s.state('酒吧','sim','0',t)
    def test_matrix(self):
        self.assertEqual(len(digest()),25)
        for i,r in enumerate(CASES):
            self.assertEqual(j.db[0]['NM:'+r['nm']]['path'][-1],r['name'])
            mem=Scene()
            mem.apply(register(i))
            mem.apply(event(i,2,'SIGHT',place='wrong'))
            self.assertEqual(mem.state(r['site'],'sim',str(i),3)['status'],'MISPLACED')
            mem.apply(event(i,3,'LEARN',signature='old'))
            mem.apply(event(i,4,'LEARN',signature='new'))
            for sig in ['old','new']:
                self.assertEqual(mem.candidates(r['site'],signature=sig,now=5)['codes'],['NM:'+r['nm']])
    def test_all_edges(self):
        for k,ps in j.links.items():
            for p in ps:self.assertIn(k,self.s.candidates('test',phy=p)['codes'])
    def test_repeated_error(self):
        for rev in range(2,102):self.s.apply(event(0,rev,'SIGHT',place='wrong'))
        self.assertEqual(self.status(101)['home'],'rack')
        self.assertEqual(self.status(101)['status'],'MISPLACED')
        self.assertEqual(self.status(121)['status'],'UNLOCATED')
        self.s.apply(dict(event(0,102,'SIGHT',place='rack'),at=122,until=142))
        self.assertEqual(self.status(122)['status'],'IN_PLACE')
    def test_scope(self):
        self.s.apply(event(0,2,'LEARN',signature='blue'))
        self.assertFalse(self.gallery(site='家庭'))
        self.assertFalse(self.gallery(now=22))
        self.assertEqual(self.s.state('家庭','sim','0',3)['status'],'HOLD')
    def test_unknown(self):
        self.assertEqual(self.s.candidates('酒吧',word='花瓶')['status'],'UNKNOWN')
        self.assertIn('NM:VBAH',self.s.candidates('酒吧',phy='PHY:BOTL')['codes'])
        self.assertEqual(self.s.candidates('酒吧',phy='PHY:GLOV',word='预调瓶')['status'],'CONFLICT')
    def test_reuse(self):
        self.s.apply(event(0,2,'SIGHT',place='rack'))
        self.s.apply(event(0,3,'LEARN',signature='blue'))
        self.s.apply(event(0,4,'REFILL',fill='lot-b'))
        self.assertFalse(self.gallery())
        self.assertEqual(self.status(5)['status'],'UNLOCATED')
        self.s.apply(event(0,5,'USE',usage='display'))
        self.assertEqual(self.status(6)['nm'],'NM:VBAB')
        self.assertIsNone(self.status(6)['last_fill'])
    def test_bounded(self):
        for rev in range(2,10):self.s.apply(event(0,rev,'LEARN',signature=str(rev)))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM gallery').fetchone()[0],3)
        self.assertFalse(self.gallery('6'))
        self.s.apply(event(0,10,'FORGET',signature='9'))
        self.assertFalse(self.gallery('9'))
    def test_poison(self):
        e=event(0,2,'LEARN',signature='blue')
        with self.assertRaises(ValueError):self.s.apply(dict(e,source='vision'))
        self.assertFalse(self.gallery())
    def test_same_look(self):
        self.s.apply(register(1))
        for i in [0,1]:self.s.apply(event(i,2,'LEARN',signature='blue'))
        self.assertEqual(len(self.gallery()),2)
        self.assertFalse(self.s.candidates('酒吧',signature='blue',now=3)['action_allowed'])
    def test_retire(self):
        self.s.apply(event(0,2,'LEARN',signature='blue'))
        self.s.apply(event(0,3,'RETIRE'))
        self.assertFalse(self.gallery())
        self.assertEqual(self.status(4)['status'],'HOLD')
        self.s.apply(register(25))
        self.assertEqual(self.s.state('酒吧','sim','25',5)['status'],'UNLOCATED')
    def test_replay(self):
        a=event(0,2,'SIGHT',place='rack')
        self.s.apply(a)
        self.assertEqual(self.s.apply(a)['status'],'DUPLICATE')
        with self.assertRaises(ValueError):self.s.apply(dict(a,place='else'))
        with self.assertRaises(ValueError):self.s.apply(dict(a,eid='x'))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'local.db'
            s=Scene(p);s.apply(register(0));s.db.close()
            s=Scene(p);self.assertEqual(s.state('酒吧','sim','0',2)['nm'],'NM:VBAB');s.db.close()
    def test_export(self):
        from export import export
        d=json.loads(json.dumps(export()))
        self.assertEqual(len(d['concepts']),796)
        self.assertEqual(len(d['reverse']),90)
        self.assertEqual(sum(map(len,d['links'].values())),904)
        self.assertFalse(d['action_allowed'])
        for k,v in d['terms'].items():self.assertIn(v,d['concepts'])
    def test_signature_conflict(self):
        self.s.apply(event(0,2,'LEARN',signature='blue'))
        self.assertEqual(self.s.candidates('酒吧',signature='blue',phy='PHY:TEXT',now=5)['status'],'CONFLICT')
    def test_same_word_two_types(self):
        for p in ('PHY:SHEE','PHY:TEXT'):
            self.assertEqual(self.s.candidates('餐厅',word='餐巾',phy=p)['codes'],['NM:PHDB'])
if __name__=='__main__':unittest.main()
