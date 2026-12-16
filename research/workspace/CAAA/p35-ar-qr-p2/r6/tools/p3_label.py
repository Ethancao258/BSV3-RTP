"""P35 renderer bridge. Server issues and persists authorized data before rendering.
No issuance, DB write, or printer I/O is performed here.
"""
from p3 import encode,parse
from label import overlay,qr

def render_label(master,*,environment,tenant_id,product_id,identity,produced_at,expires_at,zone,dots=4):
    token=encode(environment,tenant_id,product_id,identity,produced_at,expires_at)
    return token,overlay(master,token,zone,dots)

def render_existing_token(master,token,zone,dots=4,*,environment='production',tenant_id):
    record=parse(token)
    if record['environment']!=environment or record['tenant_id']!=tenant_id:raise ValueError('tenant/environment mismatch')
    return overlay(master,token,zone,dots)
