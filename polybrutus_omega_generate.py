"""PolyBrutus Omega: exact symbolic labelled metric, no external dependencies."""
import argparse
import json
from fractions import Fraction as Q

X = [(0,0,1),(Q(1,2),0,Q(1,2)),(-Q(1,4),Q(3,4),Q(1,2)),
     (-Q(1,4),-Q(3,4),Q(1,2)),(0,0,-1),(Q(1,2),0,-Q(1,2)),
     (-Q(1,2),0,-Q(1,2))]
EXCEPTIONS = []
for i, a in enumerate(X):
    for j in range(i+1, 7):
        b = X[j]
        k = 8*(1-(3*a[0]*b[0]+a[1]*b[1]+a[2]*b[2]))
        if k != 8:
            assert int(k) == k
            EXCEPTIONS.append([i+1,j+1,int(k)])
for i in range(8,13):
    for j in range(i+1,13):
        EXCEPTIONS.append([i,j,10])
assert len(EXCEPTIONS)==31

def generate(d):
    if d < 7:
        raise ValueError("D must be >= 7")
    n=d+5
    p=n*(n-1)//2
    return dict(dimension=d,vertices=n,affine_rank=d,pairs=p,
                distance_squared_unit="1/4",diagonal_k=0,default_k=8,
                exceptions_1_based=EXCEPTIONS,
                sum_squared_distances=str(Q(8*p+47,4)))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dimension",type=int)
    parser.add_argument("--end",type=int,help="inclusive last dimension")
    a=parser.parse_args()
    end=a.dimension if a.end is None else a.end
    if a.dimension<7 or end<a.dimension:
        parser.error("require 7 <= dimension <= end")
    for d in range(a.dimension,end+1):
        print(json.dumps(generate(d),separators=(",",":")))
