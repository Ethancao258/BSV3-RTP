"""Offline log reviewer, NEVER a controller. Integers in ms, mN, Pa.
Frames span the loaded hold only. Input bounds come from independent fixtures.
"""
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Binding:
    bottle: str
    fill: str
    slot: str
    label: str
    version: int

@dataclass(frozen=True)
class Frame:
    t: int
    left: int
    right: int
    peak_pa: int
    slip: bool
    healthy: bool

@dataclass(frozen=True)
class Limits:
    floor: int
    ceiling: int
    overshoot: int
    peak_cap: int
    max_gap: int
    max_age: int
    duration: int

def natural(x):
    return type(x) is int and x >= 0

def valid(b):
    return (type(b) is Binding and natural(b.version) and b.version > 0
            and all(type(s) is str and s.strip() for s in
                    (b.bottle,b.fill,b.slot,b.label)))

def review(plan, observations, verified_at, now, expires, conflict, limits, frames, returned):
    if (not valid(plan) or type(observations) is not list or len(observations)!=1
        or not valid(observations[0]) or observations[0]!=plan or conflict is not False):
        return 'BLOCK_BINDING'
    if (type(limits) is not Limits or not all(natural(v) and v>0 for v in vars(limits).values())
        or limits.floor >= limits.ceiling-limits.overshoot):
        return 'BLOCK_WINDOW'
    if (not all(map(natural,(verified_at,now,expires))) or not verified_at<=now<expires
        or now-verified_at>limits.max_age):
        return 'BLOCK_TIME'
    if type(frames) is not list or not frames:
        return 'BLOCK_SIGNAL'
    last=None
    for f in frames:
        if (type(f) is not Frame or f.healthy is not True or type(f.slip) is not bool
            or not all(map(natural,(f.t,f.left,f.right,f.peak_pa))) or not f.peak_pa):
            return 'BLOCK_SIGNAL'
        if (not verified_at<=f.t<=now or
            (last is not None and not 0<f.t-last<=limits.max_gap)):
            return 'BLOCK_GAP'
        if max(f.left,f.right)+limits.overshoot>=limits.ceiling or f.peak_pa>=limits.peak_cap:
            return 'BLOCK_PEAK'
        if f.slip or min(f.left,f.right)<limits.floor:
            return 'BLOCK_SLIP'
        last=f.t
    if now-last>limits.max_gap or last-frames[0].t<limits.duration:
        return 'BLOCK_GAP'
    if not valid(returned) or returned!=plan:
        return 'BLOCK_RETURN'
    return 'TRACE_ONLY'

def fixture(label='A'):
    # Artificial units for software boundary tests only, no hardware setpoints.
    b=Binding('fixture-'+label,'lot-'+label,'slot-'+label,label,1)
    return dict(plan=b,observations=[b],verified_at=10,now=40,expires=45,conflict=False,
                limits=Limits(10,30,5,100,10,35,20),returned=b,
                frames=[Frame(t,15,17,50,False,True) for t in (20,30,40)])

def cases():
    d=fixture()
    b=d['plan']
    yield 'reference',{},'TRACE_ONLY'
    for k in vars(b):
        yield k,dict(observations=[replace(b,**{k:2 if k=='version' else 'X'})]),'BLOCK_BINDING'
    for k,v in [('duplicate',[b,b]),('missing',[])]:
        yield k,dict(observations=v),'BLOCK_BINDING'
    yield 'conflict',dict(conflict=True),'BLOCK_BINDING'
    yield 'expired',dict(expires=40),'BLOCK_TIME'
    yield 'stale',dict(verified_at=0),'BLOCK_TIME'
    yield 'no envelope',dict(limits=None),'BLOCK_WINDOW'
    yield 'no margin',dict(limits=replace(d['limits'],floor=25)),'BLOCK_WINDOW'
    yield 'wrong return',dict(returned=replace(b,slot='B')),'BLOCK_RETURN'
    yield 'empty',dict(frames=[]),'BLOCK_SIGNAL'
    yield 'short',dict(frames=d['frames'][1:]),'BLOCK_GAP'
    for key,val,reason in [('left',25,'PEAK'),('right',30,'PEAK'),('peak_pa',100,'PEAK'),
            ('left',9,'SLIP'),('slip',True,'SLIP'),('healthy',False,'SIGNAL'),
            ('t',20,'GAP'),('t',31,'GAP'),('right',float('nan'),'SIGNAL'),
            ('left',True,'SIGNAL'),('slip',None,'SIGNAL')]:
        fs=d['frames'].copy()
        fs[1]=replace(fs[1],**{key:val})
        yield key+'='+str(val),dict(frames=fs),'BLOCK_'+reason

if __name__=='__main__':
    for i,(name,delta,expect) in enumerate(cases(),1):
        actual=review(**(fixture()|delta))
        if actual!=expect: raise RuntimeError(name)
        print(i,name,actual)
