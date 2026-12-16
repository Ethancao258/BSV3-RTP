"""QR-P3 additive adapter. No issuance, no database writes, no production activation."""
from datetime import datetime, timezone
from uuid import UUID
import qrcode
from qrcode.util import QRData, MODE_ALPHA_NUM
from PIL import Image
from p3 import encode, parse, b32, _uuid


def seconds(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None or dt.microsecond:
        raise ValueError('timezone and exact seconds required')
    delta = dt.astimezone(timezone.utc) - datetime(1970,1,1,tzinfo=timezone.utc)
    if delta.microseconds:
        raise ValueError('UTC instant must be an exact second')
    return delta.days*86400 + delta.seconds


def token_from_record(record, mapping):
    # Records and mappings must come from an authorized upstream transaction, never scan input.
    if record['environment'] != mapping['environment'] or record['tenant_id'] != mapping['tenant_id']:
        raise ValueError('tenant/environment conflict')
    if record['original_product_id'] != mapping['original_product_id'] or mapping['status'] != 'ACTIVE':
        raise ValueError('product conflict')
    if record['environment'] != 'demo':
        raise PermissionError('candidate does not authorize production issuance')
    if record['revoked'] is not False or record['status'] not in ('ISSUED','FILLED','ATTACHED'):
        raise ValueError('inactive label')
    u = _uuid(UUID(record['label_uuid']).bytes)
    identity = 'T1:' + b32(u.bytes)
    return encode('demo', record['tenant_id'], mapping['product_id'], identity,
                  seconds(record['made']), seconds(record['expiry']))


def raster(token, dots=4, mask=None):
    parse(token)
    if type(dots) is not int or dots not in (4,5):
        raise ValueError('dots must be 4 or 5')
    qr = qrcode.QRCode(version=4, error_correction=qrcode.constants.ERROR_CORRECT_Q,
                       box_size=dots, border=4, mask_pattern=mask)
    qr.add_data(QRData(token, mode=MODE_ALPHA_NUM), optimize=0)
    qr.make(fit=False)
    return qr.make_image().convert('1')


def overlay(master, token, zone, dots=4, margin=12):
    # The caller supplies a verified pre-QR master. This function never erases existing ink.
    if master.mode != '1' or master.size != (400,320):
        raise ValueError('master must be 400x320 1-bit')
    if type(margin) is not int or margin < 12:
        raise ValueError('minimum clear exterior margin is 12 dots')
    if len(zone)!=4 or any(type(v) is not int for v in zone):
        raise ValueError('invalid zone')
    qr = raster(token,dots)
    x,y,r,b = zone
    if (r-x,b-y)!=qr.size or x<margin or y<margin or r+margin>400 or b+margin>320:
        raise ValueError('P3_LAYOUT_BLOCKED')
    if master.crop((x-margin,y-margin,r+margin,b+margin)).convert('L').getextrema()!=(255,255):
        raise ValueError('P3_LAYOUT_BLOCKED: protected ink')
    result=master.copy()
    result.paste(qr,(x,y))
    return result
