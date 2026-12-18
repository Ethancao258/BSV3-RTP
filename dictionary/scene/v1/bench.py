"""Synthetic, warm, single-process microbenchmark. Excludes cameras and hardware."""
from test_scene import *
import platform,sqlite3

def benchmark():
    summary=dict(python=platform.python_version(),sqlite=sqlite3.sqlite_version,counts=digest())
    known=[];hard=[];fallback=[]
    for i in range(25):
        r=register(i)
        s=Scene()
        for k in range(25):
            if k!=i:s.apply(register(k))
        seen=[k for k in range(25) if k!=i and register(k)['site']==r['site'] and register(k)['phy']==r['phy']]
        hard.append(any(register(k)['nm']==r['nm'] for k in seen))
        fallback.append(r['nm'] in s.candidates(r['site'],phy=r['phy'])['codes'])
        known.append(bool(seen))
    summary.update(holdout_known_type=sum(known),holdout_local_only=sum(hard),holdout_full=sum(fallback))
    with tempfile.TemporaryDirectory() as tmp:
        s=Scene(Path(tmp)/'sim.db')
        for i in range(2500):s.apply(register(i))
        methods={'full_scan':lambda p:sorted(k for k,vs in j.links.items() if p in vs),
            'reverse':lambda p:sorted(j.reverse[p]),
            'local_order':lambda p:s.candidates('酒吧',phy=p)['codes']}
        for label,fn in methods.items():
            timings=[]
            for i in range(5100):
                p='PHY:'+CASES[i%25]['phy']
                start=time.perf_counter_ns()
                result=fn(p)
                elapsed=(time.perf_counter_ns()-start)/1000
                if i>=100:timings.append(elapsed)
                assert sorted(result)==sorted(j.reverse[p])
            summary[label]=[round(statistics.median(timings),3),round(sorted(timings)[4749],3)]
        s.db.close()
    return summary
if __name__=='__main__':print(json.dumps(benchmark(),indent=2))
