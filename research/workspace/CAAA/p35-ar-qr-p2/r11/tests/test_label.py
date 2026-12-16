import unittest,sys,base64,uuid,json
from pathlib import Path
import cv2,numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from label import encode,qr,overlay
class LabelTests(unittest.TestCase):
 def setUp(self):self.token=encode('T1:'+base64.b32encode(uuid.uuid4().bytes).decode().rstrip('='),'ABCDEFGHIJKL',1797460000,1797550000)
 def test_length_capacity(self):
  self.assertEqual(len(self.token),58)
  self.assertEqual(qr(self.token,4).size,(164,164));self.assertEqual(qr(self.token,5).size,(205,205))
 def test_roundtrip_both_sizes(self):
  for dots in (4,5):
   decoded=cv2.QRCodeDetector().detectAndDecode(np.array(qr(self.token,dots).convert('L')))[0];self.assertIn(decoded,('',self.token));print('OpenCV legacy characterization:',dots,bool(decoded),'actual ZXing gate mandatory')
 def test_master_preserved(self):
  master=Image.new('1',(400,320),1);master.putpixel((10,10),0);out=overlay(master,self.token,(220,100,164,164));self.assertEqual(out.getpixel((10,10)),0);self.assertEqual(master.convert("L").getpixel((250,150)),255);self.assertEqual(out.size,master.size)
 def test_unsafe_zone_rejected(self):
  master=Image.new('1',(400,320),1);master.putpixel((250,150),0)
  with self.assertRaises(ValueError):overlay(master,self.token,(220,100,164,164))
  with self.assertRaises(ValueError):overlay(master,self.token,(250,100,164,164))
 def test_bad_input(self):
  with self.assertRaises(ValueError):encode('T1:AAAAAAAAAAAAAAAAAAAAAAAAAA','X',1797460000,1797550000)
  with self.assertRaises(ValueError):encode('T1:'+base64.b32encode(uuid.uuid4().bytes).decode().rstrip('='),'A B',1797460000,1797550000)
 def test_three_code_image_opencv_characterization(self):
  tokens=json.loads((ROOT/'tests/demo_labels/tokens.json').read_text());canvas=Image.new('L',(1000,420),255)
  for i,t in enumerate(tokens):canvas.paste(qr(t,5).convert('L'),(45+i*310,100))
  canvas.save(ROOT/'tests/demo_labels/three_codes.png');ok,vals,points,_=cv2.QRCodeDetector().detectAndDecodeMulti(np.array(canvas));actual={v for v in vals if v};self.assertFalse(actual-set(tokens));print(f'OpenCV characterization (not product decoder): {len(actual)}/3 correct; mandatory ZXing WASM gate runs separately')
if __name__=='__main__':unittest.main(verbosity=2)
