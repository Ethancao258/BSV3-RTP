"""QR-P3 independent Python reference for authorized label/robot adapter."""
import base64, struct, re, uuid
EPOCH=946684800
MAX_TIME=EPOCH+2**32-1

def b32(b): return base64.b32encode(b).decode('ascii').rstrip('=')
def unb32(s,n):
    if not isinstance(s,str) or len(s)!=(8*n+4)//5 or not re.fullmatch('[A-Z2-7]+',s): raise ValueError('base32 syntax')
    b=base64.b32decode(s+'='*((-len(s))%8))
    if len(b)!=n or b32(b)!=s: raise ValueError('noncanonical base32')
    return b

def _uuid(b):
    u=uuid.UUID(bytes=b)
    if u.version!=4 or u.variant!=uuid.RFC_4122: raise ValueError('UUIDv4 required')
    return u

def _num(s,limit):
    if not isinstance(s,str) or not re.fullmatch('[1-9][0-9]{0,19}',s) or int(s)>limit: raise ValueError('id')
    return int(s)

def encode(environment,tenant_id,product_id,identity,produced_at,expires_at):
    if environment not in ('production','demo') or not identity.startswith('B1:' if environment=='production' else 'T1:') or type(produced_at)!=int or type(expires_at)!=int or not EPOCH<=produced_at<expires_at<=MAX_TIME: raise ValueError('fields')
    u=_uuid(unb32(identity[3:],16));t=_num(tenant_id,2**64-1);p=_num(product_id,2**32-1)
    return ('BSV3:' if environment=='production' else 'BSVT3:')+b32(struct.pack('>QI16sII',t,p,u.bytes,produced_at-EPOCH,expires_at-EPOCH))

def parse(s):
    if not isinstance(s,str): raise ValueError('syntax')
    m=re.fullmatch(r'(BSV3|BSVT3):([A-Z2-7]{58})',s)
    if not m: raise ValueError('syntax')
    t,p,u,made,exp=struct.unpack('>QI16sII',unb32(m[2],36));_uuid(u)
    if not t or not p or made>=exp: raise ValueError('fields')
    env='production' if m[1]=='BSV3' else 'demo'
    return dict(version=3,environment=env,tenant_id=str(t),product_id=str(p),identity=('B1:' if env=='production' else 'T1:')+b32(u),produced_at=EPOCH+made,expires_at=EPOCH+exp)
