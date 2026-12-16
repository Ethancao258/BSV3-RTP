from pathlib import Path
import sys,json,uuid,base64,random
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from p3 import encode
from label import qr
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True);rng=random.Random(77);cases=[]
for i in range(40):
 tokens=[];canvas=Image.new('RGBA',(960,540),'white')
 for j in range(3):
  u=uuid.UUID(int=rng.getrandbits(128),version=4);identity='T1:'+base64.b32encode(u.bytes).decode().rstrip('=');token=encode('demo',str(i+1),str(j+1),identity,1797460000,1797550000+j);tokens.append(token);im=qr(token,5).convert('RGBA');canvas.paste(im,(45+j*310,140))
 file=f'{i}.rgba';(out/file).write_bytes(canvas.tobytes());cases.append(dict(file=file,width=960,height=540,tokens=tokens))
# Include actual demo scene used by the employee experience.
im=Image.open(ROOT/'web/demo-scene.png').convert('RGBA');file='scene.rgba';(out/file).write_bytes(im.tobytes());cases.append(dict(file=file,width=im.width,height=im.height,tokens=json.loads((ROOT/'tests/demo_labels/tokens.json').read_text())))
(out/'cases.json').write_text(json.dumps(cases))
