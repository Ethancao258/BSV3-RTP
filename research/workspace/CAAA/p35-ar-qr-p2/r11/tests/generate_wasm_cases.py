from pathlib import Path
import sys,json,uuid,base64,random
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from p3 import encode
from label import qr,overlay,encode as legacy_encode
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True);rng=random.Random(77);cases=[]
for i in range(40):
 tokens=[];canvas=Image.new('RGBA',(960,540),'white')
 for j in range(3):
  u=uuid.UUID(int=rng.getrandbits(128),version=4);identity='T1:'+base64.b32encode(u.bytes).decode().rstrip('=');token=encode('demo',str(i+1),str(j+1),identity,1797460000,1797550000+j);tokens.append(token);im=qr(token,5).convert('RGBA');canvas.paste(im,(45+j*310,140))
 file=f'{i}.rgba';(out/file).write_bytes(canvas.tobytes());cases.append(dict(file=file,width=960,height=540,tokens=tokens))
# Include actual demo scene used by the employee experience.
im=Image.open(ROOT/'web/demo-scene.png').convert('RGBA');file='scene.rgba';(out/file).write_bytes(im.tobytes());cases.append(dict(file=file,width=im.width,height=im.height,tokens=json.loads((ROOT/'tests/demo_labels/tokens.json').read_text())))
# Mandatory actual product decoder checks of boundary values and the observed OpenCV failure.
uid=uuid.UUID("12345678-1234-4234-9234-123456789abc");b=base64.b32encode(uid.bytes).decode().rstrip('=');from p3 import EPOCH,MAX_TIME
boundary=[encode(e,'18446744073709551615','4294967295',p+b,EPOCH,MAX_TIME) for e,p in [('production','B1:'),('demo','T1:')]]
boundary.append('BSV3:7777777777777777777UMROLAHB5UTXRVMYWOZPXZKIQYAAAAAAP777774') # observed historical OpenCV miss, synthetic only
boundary.append(legacy_encode('T1:'+b,'ABCDEFGHIJKL',1797460000,1797550000))
for i,t in enumerate(boundary):
 for dots in (4,5):
  im=qr(t,dots).convert('RGBA');file=f'boundary-{i}-{dots}.rgba';(out/file).write_bytes(im.tobytes());cases.append(dict(file=file,width=im.width,height=im.height,tokens=[t]))
  master=Image.new('1',(400,320),1);master.putpixel((20,20),0);im=overlay(master,t,(160,65,205,205),dots).convert('RGBA');file=f'overlay-{i}-{dots}.rgba';(out/file).write_bytes(im.tobytes());cases.append(dict(file=file,width=im.width,height=im.height,tokens=[t]))
(out/'cases.json').write_text(json.dumps(cases))
