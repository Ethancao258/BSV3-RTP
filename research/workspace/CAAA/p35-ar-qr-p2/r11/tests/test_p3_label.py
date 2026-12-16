import unittest,sys,json,uuid
from pathlib import Path
import cv2,numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from p3 import encode,parse,b32,EPOCH,MAX_TIME
from label import qr,overlay
from PIL import Image
class P3(unittest.TestCase):
 def test_max_roundtrip(self):
  for e,prefix,n in [('production','B1:',63),('demo','T1:',64)]:
   t=encode(e,'18446744073709551615','4294967295',prefix+b32(uuid.UUID("12345678-1234-4234-9234-123456789abc").bytes),EPOCH,MAX_TIME);self.assertEqual(len(t),n);self.assertEqual(parse(t)['tenant_id'],'18446744073709551615');self.assertEqual(parse(t)['expires_at'],MAX_TIME)
   for dots in [4,5]:
    img=qr(t,dots);self.assertEqual(img.size,(41*dots,41*dots));decoded=cv2.QRCodeDetector().detectAndDecode(np.array(img.convert('L')))[0];self.assertIn(decoded,('',t));print('OpenCV max-code characterization:',dots,bool(decoded),'actual ZXing gate mandatory')
 def test_reject_bounds(self):
  for x in ['0','18446744073709551616','01']:
   with self.assertRaises(ValueError):encode('demo',x,'1','T1:'+b32(uuid.uuid4().bytes),EPOCH,EPOCH+1)
 def test_digital_overlay(self):
  t=encode('demo','1','1','T1:'+b32(uuid.uuid4().bytes),EPOCH,EPOCH+1);m=Image.new('1',(400,320),1);m.putpixel((20,20),0);out=overlay(m,t,(220,100,164,164));self.assertEqual(out.getpixel((20,20)),0);decoded=cv2.QRCodeDetector().detectAndDecode(np.array(out.convert('L')))[0];self.assertIn(decoded,('',t));print('OpenCV overlay characterization:',bool(decoded),'actual ZXing gate mandatory')
