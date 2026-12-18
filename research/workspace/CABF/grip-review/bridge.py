"""Optional PR9 integration. Run with optical-screen on PYTHONPATH."""
from review import fixture,review,replace
from replay import simulate,decode,qr,view,token,sqlite3
db=sqlite3.connect(':memory:')
db.execute('CREATE TABLE runs(job TEXT PRIMARY KEY NOT NULL, stage TEXT NOT NULL)')
codes=[decode(view(qr(token(i)),4,200,30,.35))[0] for i in (1,2)]
def check(job,images,masses,fault=None):
    for i,labels in enumerate(images):
        d=fixture(token(i+1))
        d['observations']=[replace(d['plan'],label=s) for s in labels]
        if i==1 and fault:
            d['frames'][1]=replace(d['frames'][1],**fault)
        result=review(**d)
        if result!='TRACE_ONLY': return result
    return simulate(db,job,images,masses)
for job,images,masses,fault,expect in [
    ('ok',codes,[50000,70000],None,'SIM_REVIEW'),
    ('ok',codes,[50000,70000],None,'RECONCILE'),
    ('swap',codes[::-1],[50000,70000],None,'BLOCK_BINDING'),
    ('mix',codes,[53000,70000],None,'HOLD_MASS'),
    ('wet',codes,[50000,70000],dict(slip=True),'BLOCK_SLIP'),
    ('peak',codes,[50000,70000],dict(left=26),'BLOCK_PEAK'),
    ('lost',codes,[50000,70000],dict(healthy=False),'BLOCK_SIGNAL')]:
    actual=check(job,images,masses,fault)
    if actual!=expect: raise RuntimeError(job,actual)
    print(job,actual)
