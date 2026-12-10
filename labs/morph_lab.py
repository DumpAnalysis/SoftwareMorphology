#!/usr/bin/env python3
"""Deterministic teaching fixtures, no third-party dependencies."""
import argparse
import csv
import itertools
import random
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
REC = struct.Struct('<IIII')
NULL = 0xffffffff


def make_memory():
    # Record: id, next byte offset, live, value. 16 bytes each.
    for name, next1, live2 in [('normal', 16, 1), ('fault', 16, 0), ('fixed', 32, 0)]:
        data = b''.join(REC.pack(*r) for r in [(1,next1,1,100),(2,32,live2,200),(3,NULL,1,300)])
        (HERE / (name+'.bin')).write_bytes(data)
    (HERE/'lifetime.csv').write_text('seq,op,id,target,file\n1,alloc,1,,\n2,alloc,2,,\n3,alloc,3,,\n4,link,1,2,\n5,link,2,3,\n6,snapshot,,,normal.bin\n7,free,2,,\n8,snapshot,,,fault.bin\n9,relink,1,3,\n10,snapshot,,,fixed.bin\n')


def inspect(name):
    data = (HERE / (name+'.bin')).read_bytes()
    assert len(data) % REC.size == 0
    rows = {i:REC.unpack_from(data,i) for i in range(0,len(data),REC.size)}
    print(f'(inspect) {name}.bin: {len(data)} bytes')
    print('offset id next live value')
    invalid=[]
    for off,(ident,nxt,live,val) in rows.items():
        ns='NULL' if nxt==NULL else f'{nxt:04x}'
        print(f'{off:04x}   {ident}  {ns:4s}  {live}    {val}')
        if live and nxt!=NULL and (nxt not in rows or not rows[nxt][2]):
            invalid.append(('RELEASED',ident,rows[nxt][0]) if nxt in rows else ('INVALID-OFFSET',ident,f'0x{nxt:x}'))
    for kind,a,b in invalid: print(f'LIVE-TO-{kind}: {a} -> {b}')
    print('violations:',len(invalid))
    return len(invalid)


def make_trace():
    # Integer bins of one second; exactly one observation of count per bin.
    x=[0,0,1,0,0,4,4,4,0,4,4,4,0,0,1,0,0]
    with (HERE/'trace.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['second','retries','covered'])
        w.writerows((i,v,1) for i,v in enumerate(x))
    with (HERE/'events.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['second','ordinal','request','event'])
        w.writerows((i,j+1,f'r{j+1}','retry') for i,v in enumerate(x) for j in range(v))
    return x


def dilate(A,R):
    return set().union(*(R[u] for u in A))


def erode(B,R):
    return {u for u in R if R[u] <= B}


def opening(A,R): return dilate(erode(A,R),R)
def closing(A,R): return erode(dilate(A,R),R)


def grayscale(x,r=1):
    n=len(x); R={i:set(range(max(0,i-r),min(n,i+r+1))) for i in range(n)}
    def d(a): return [max(a[j] for j in R[i]) for i in range(n)]
    def e(a): return [min(a[j] for j in R[i]) for i in range(n)]
    op=d(e(x));cl=e(d(x))
    return op,cl,[a-b for a,b in zip(x,op)],[a-b for a,b in zip(cl,x)]


def trace():
    x=make_trace();n=len(x)
    R={i:set(range(max(0,i-1),min(n,i+2))) for i in range(n)}
    A={i for i,v in enumerate(x) if v>=1}
    op,cl,white,black=grayscale(x)
    mask=lambda a: ''.join('#' if i in a else '.' for i in range(n))
    print('(trace) 1 s bins; covered=1')
    print('bins   01234567890123456')
    print('raw   ',mask(A));print('open  ',mask(opening(A,R)));print('close ',mask(closing(A,R)))
    print('counts',''.join(map(str,x)));print('open f',''.join(map(str,op)));print('close f',''.join(map(str,cl)))
    print('white ',' '.join(map(str,white)));print('black ',' '.join(map(str,black)))
    print('gap candidate:', sorted(closing(A,R)-A))
    assert opening(A,R)=={5,6,7,9,10,11}
    assert 8 in closing(A,R)-A
    assert x[8]==0 # zero retries observed, not a missing record
    assert white[2]==white[14]==1 and black[8]==4


def interval_profile(A, sizes):
    # Known-empty padding: union all length-s intervals entirely in A.
    return [len(set().union(*(set(range(i,i+s)) for i in A
             if set(range(i,i+s)) <= A))) for s in sizes]


def chapter_examples():
    # Appendix D1: decode the released node and reference relation from the fixture.
    data=(HERE/'fault.bin').read_bytes()
    rows={i:REC.unpack_from(data,i) for i in range(0,len(data),REC.size)}
    R={row[0]:{row[0]} | ({rows[row[1]][0]} if row[1] in rows else set())
       for row in rows.values()}
    rev={v:{u for u in R if v in R[u]} for v in R}
    assert dilate({2},rev)=={1,2} and dilate({2},R)=={2,3}
    print('D1 reverse/forward:',sorted(dilate({2},rev)),sorted(dilate({2},R)))
    # D2 and Chapter 39: use the actual fixture counts.
    with (HERE/'trace.csv').open(newline='') as f:
        A={int(r['second']) for r in csv.DictReader(f) if int(r['retries'])>=1}
    profile=interval_profile(A,range(1,5));assert profile==[8,6,6,0]
    print('D2 interval profile:',profile)
    # Chapter 18: clipped neighborhood vs known-empty padding.
    U=set(range(11));A={1,2,3,7,9}
    R={i:{j for j in U if abs(i-j)<=1} for i in U}
    E=erode(A,R);O=opening(A,R);C=closing(A,R)
    assert E=={2} and O=={1,2,3} and C=={0,1,2,3,7,8,9,10}
    W=set(range(-2,13));Rp={i:{j for j in W if abs(i-j)<=1} for i in W}
    Cp=closing(A,Rp)&U;assert Cp=={1,2,3,7,8,9}
    print('Ch18 erosion/opening:',sorted(E),sorted(O))
    print('Ch18 clipped/padded closing:',sorted(C),sorted(Cp))
    lo={1:{1},2:{2}};hi={1:{1,2},2:{2}}
    assert dilate({1},lo)=={1} and dilate({1},hi)=={1,2}
    print('Ch37 two-unit bounds:',sorted(dilate({1},lo)),sorted(dilate({1},hi)))
    G={2,6,7,8};profile=interval_profile(G,range(1,5));assert profile==[4,3,3,0]
    print('Ch37 missing fraction: 4/12; gap profile:',profile)
    # Exhaustive three-valued hit-or-miss: compare with every admissible completion.
    U=set(range(5));subs=[set(s) for k in range(6) for s in itertools.combinations(U,k)]
    Rpos={u:{u} for u in U};Rneg={u:{u+1} & U for u in U}
    hit=lambda A:{u for u in U if Rpos[u]<=A and not Rneg[u]&A}
    cases=0
    for P in subs:
        for N in subs:
            if P&N:continue
            completions=[hit(X) for X in subs if P<=X and not N&X]
            definite={u for u in U if Rpos[u]<=P and Rneg[u]<=N}
            possible={u for u in U if not Rpos[u]&N and not Rneg[u]&P}
            assert definite==set.intersection(*completions)
            assert possible==set.union(*completions)
            cases+=1
    print(f'Ch18 hit-or-miss: {cases} three-valued masks checked')


def properties():
    U = set(range(3))
    edges = list(itertools.product(sorted(U), repeat=2))
    subs = [set(s) for k in range(4) for s in itertools.combinations(U,k)]
    def relation(e): return {u:{v for v in U if (u,v) in e} for u in U}
    for bits in range(512):
        R = relation({e for i,e in enumerate(edges) if bits & (1<<i)})
        for a in subs:
            op,cl=opening(a,R),closing(a,R)
            assert op<=a<=cl
            assert opening(op,R)==op and closing(cl,R)==cl
            for b in subs:
                assert (dilate(a,R)<=b)==(a<=erode(b,R))
                if a<=b:
                    assert opening(a,R)<=opening(b,R)
                    assert closing(a,R)<=closing(b,R)
    print('32768 adjunction pairs; 512 relations; operator checks passed')
    rng=random.Random(12345)
    for _ in range(60000):
        upper={e for e in edges if rng.randrange(2)}
        actual={e for e in upper if rng.randrange(2)}
        lower={e for e in actual if rng.randrange(2)}
        Q={u for u in U if rng.randrange(2)}
        X={u for u in Q if rng.randrange(2)}
        P={u for u in X if rng.randrange(2)}
        lo,R,hi=map(relation,(lower,actual,upper))
        assert dilate(P,lo)<=dilate(X,R)<=dilate(Q,hi)
        assert erode(P,hi)<=erode(X,R)<=erode(Q,lo)
        assert dilate(erode(P,hi),lo)<=opening(X,R)<=dilate(erode(Q,lo),hi)
        assert erode(dilate(P,lo),hi)<=closing(X,R)<=erode(dilate(Q,hi),lo)
    print('uncertain-relation bounds passed')


def main():
    p=argparse.ArgumentParser();p.add_argument('mode',nargs='?',default='all',choices=['all','memory','trace','test']);a=p.parse_args()
    if a.mode in ('all','memory'):
        make_memory();assert inspect('normal')==0;assert inspect('fault')==1;assert inspect('fixed')==0
    if a.mode in ('all','trace'):trace()
    if a.mode=='all':chapter_examples()
    if a.mode in ('all','test'):properties()

if __name__=='__main__':main()
