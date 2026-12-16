"""QR-P2 candidate renderer. Never issue production IDs or overwrite a master."""
import base64, re, uuid, datetime as dt, argparse
import qrcode
from PIL import Image
ALPHA='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def b36(n):
    if type(n) is not int or not 946684800<=n<=4102444800: raise ValueError('UTC epoch seconds outside supported range')
    s=''
    while n:n,r=divmod(n,36);s=ALPHA[r]+s
    return s.zfill(7)
def encode(identity, code, produced, expires):
    if not re.fullmatch(r'[BT]1:[A-Z2-7]{26}',identity) or not re.fullmatch(r'[A-Z0-9]{1,12}',code) or expires<=produced:raise ValueError('invalid identity/product/times')
    raw=base64.b32decode(identity[3:]+'======');u=uuid.UUID(bytes=raw)
    if u.version!=4 or u.variant!=uuid.RFC_4122 or base64.b32encode(raw).decode().rstrip('=')!=identity[3:]:raise ValueError('invalid UUID')
    return identity[0]+'2:'+identity[3:]+':'+code+':'+b36(produced)+':'+b36(expires)
def qr(token,dots=4):
    if dots not in (4,5):raise ValueError('only 4 or 5 dots/module')
    q=qrcode.QRCode(version=4,error_correction=qrcode.constants.ERROR_CORRECT_Q,box_size=dots,border=4);q.add_data(token,optimize=0);q.make(fit=False);return q.make_image(fill_color='black',back_color='white').convert('1')
def overlay(master,token,zone,dots=4):
    if master.size!=(400,320) or master.mode!='1':raise ValueError('master must be 400x320 1-bit')
    x,y,w,h=zone;img=qr(token,dots)
    if min(x,y)<12 or x+w>388 or y+h>308 or min(w,h)<img.width or master.crop((x,y,x+w,y+h)).convert("L").getextrema()!=(255,255):raise ValueError('approved white zone too small or occupied')
    result=master.copy();result.paste(img,(x,y));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('identity');p.add_argument('code');p.add_argument('produced',type=int);p.add_argument('expires',type=int);p.add_argument('output');p.add_argument('--dots',type=int,default=4);a=p.parse_args()
    if not a.identity.startswith('T1:'):p.error('CLI is demo only; production issuance must use authorized P35 adapter')
    qr(encode(a.identity,a.code,a.produced,a.expires),a.dots).save(a.output)
