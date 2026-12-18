"""Synthetic QR-P3 TEST namespace only. No printing, networking or hardware."""
import json,struct,base64,uuid,math,sys,platform,importlib.metadata as md
from collections import Counter
import numpy as np, cv2 as cv, zxingcpp as zx,qrcode
cv.setNumThreads(1)
def token(i):
    # fixed synthetic fixtures, never issue
    raw=struct.pack('>QI16sII',2**64-1,99,uuid.UUID(int=i,version=4).bytes,800000000,800086400)
    return 'BSVT3:'+base64.b32encode(raw).decode().rstrip('=')
def qr(s):
    q=qrcode.QRCode(version=4,error_correction=qrcode.constants.ERROR_CORRECT_Q,box_size=12,border=4)
    q.add_data(s,optimize=0);q.make(fit=False)
    assert len(s)==64 and q.modules_count==33
    return np.where(np.array(q.get_matrix()),0,255).astype('uint8').repeat(12,0).repeat(12,1)
def view(q,dots,mm,angle,shift):
    # 1920 wide, 70 deg horizontal FOV. Centred 320 px crop. 3x supersampling.
    f=960/math.tan(math.radians(35));r=math.radians(angle)
    corner=np.float32([[0,0],[492,0],[492,492],[0,492]])
    x,y=((corner/492-.5)*41*dots*25.4/203).T
    dst=3*(160+shift+np.stack((x*math.cos(r),y),1)*f/(mm+x[:,None]*math.sin(r)))
    img=cv.warpPerspective(q,cv.getPerspectiveTransform(corner,dst.astype('float32')),(960,960),borderValue=255)
    return cv.GaussianBlur(cv.resize(img,(320,320),interpolation=cv.INTER_AREA),(3,3),.55)
def decode(img):
    z=[x.text for x in zx.read_barcodes(img,formats=zx.BarcodeFormat.QRCode)]
    c=cv.QRCodeDetector().detectAndDecodeMulti(img)[1]
    single=cv.QRCodeDetector().detectAndDecode(img)[0]
    return z,[x for x in c if x],[single] if single else []
def score(seq,t):
    if not seq:return 'miss'
    if len(seq)>1:return 'ambiguous'
    return 'exact' if seq[0]==t else 'wrong'
def main():
    counts={}; records=[]
    for i in range(1,5):
        t=token(i);q=qr(t)
        for dots in [4,5]:
            for mm in (150,200,250,300,350,400,500):
                for ang in (0,30,45):
                    for off in (0,.35,.7):
                        img=view(q,dots,mm,ang,off)
                        a,b,c=[score(v,t) for v in decode(img)]
                        records.append([i,dots,mm,ang,off,a,b,c])
    for dot in (4,5):
        for mm in (150,200,250,300,350,400,500):
            rows=[r for r in records if r[1:3]==[dot,mm]]
            counts[f'{dot}/{mm}']=[sum(r[j]=='exact' for r in rows) for j in (5,6,7)]
    data=dict(versions={k:md.version(k) for k in ('opencv-python-headless','zxing-cpp','numpy','qrcode')},
      python=platform.python_version(),summary=counts,totals=[dict(Counter(r[j] for r in records)) for j in (5,6,7)],
      columns='fixture dots range_mm yaw_deg shift_px zxing opencv_multi opencv_single'.split(),rows=records)
    print(json.dumps({k:v for k,v in data.items() if k!='rows'}))
    if '--save' in sys.argv:
        with open('result.json','w') as f:json.dump(data,f,separators=(',',':'))
if __name__=='__main__':main()
