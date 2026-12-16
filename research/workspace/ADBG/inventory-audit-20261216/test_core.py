import unittest,tempfile,io
from pathlib import Path
import qrcode
from PIL import Image
from core import *
ROOT=Path(__file__).resolve().parent
def image(codes):
    canvas=Image.new('RGB',(1200,900),'white')
    for i,code in enumerate(codes):
        qr=qrcode.make(code).convert('RGB').resize((260,260));canvas.paste(qr,(70+(i%3)*370,80+(i//3)*400))
    buf=io.BytesIO();canvas.save(buf,format='PNG');return buf.getvalue()
class Tests(unittest.TestCase):
    def setUp(self):self.db=connect(':memory:');seed(self.db)
    def test_actual_multi_decode(self):
        codes=['BSV3:I:BOTTLE-01','BSV3:I:BOTTLE-02','BSV3:I:BOTTLE-03'];self.assertEqual(set(codes),{x['code'] for x in decode(image(codes))})
    def test_container_decode(self):self.assertEqual(decode(image(['BSV3:C:FRIDGE-01']))[0]['code'],'BSV3:C:FRIDGE-01')
    def test_expiry_and_unknown(self):
        a=preview(self.db,['BSV3:I:BOTTLE-01','BSV3:I:BOTTLE-02','BSV3:I:BOTTLE-03']);self.assertEqual([x['status'] for x in a],['EXPIRED','VALID','UNKNOWN'])
    def test_commit_only_observed(self):
        a=preview(self.db,['BSV3:I:BOTTLE-01']);self.assertEqual(commit(self.db,'BSV3:C:FRIDGE-01',a)['changed'],1);self.assertEqual(self.db.execute('select location from objects where id="BOTTLE-02"').fetchone()[0],None);self.assertEqual(self.db.execute('select count(*) from movements').fetchone()[0],1)
        with self.assertRaises(ValueError):commit(self.db,'BSV3:C:FRIDGE-01',a)
    def test_duplicates_and_unknown(self):
        a=preview(self.db,['BSV3:I:BOTTLE-01']*2+['BSV3:I:NONEXISTENT','https://example.com']);self.assertEqual([x['status'] for x in a],['DUPLICATE_CODE','UNREGISTERED','FOREIGN_CODE'])
    def test_atomic_rollback(self):
        a=preview(self.db,['BSV3:I:BOTTLE-01']);a.append({'code':'BSV3:I:NONEXISTENT','version':0});
        with self.assertRaises(ValueError):commit(self.db,'BSV3:C:FRIDGE-01',a)
        self.assertEqual(self.db.execute('select location from objects where id="BOTTLE-01"').fetchone()[0],'SHELF-01')
if __name__=='__main__':
    (ROOT/'demo_container.png').write_bytes(image(['BSV3:C:FRIDGE-01']));(ROOT/'demo_bottles.png').write_bytes(image(['BSV3:I:BOTTLE-01','BSV3:I:BOTTLE-02','BSV3:I:BOTTLE-03']));unittest.main(verbosity=2)
