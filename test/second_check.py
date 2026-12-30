"""Independent second method for the computed answers."""
import random, itertools
from fractions import Fraction
# R3: count orderings exactly instead of the recursion
def r3(bag):
    balls=[i for i,n in enumerate(bag) for _ in range(n)]; n=len(balls); hit=tot=0
    for p in itertools.product(range(3),repeat=6):
        w=1; left=list(bag); got=[0]*3; stop=None
        for i,c in enumerate(p):
            w*=left[c]; left[c]-=1
            if left[c]<0: w=0; break
            got[c]+=1
            if stop is None and sum(x>=2 for x in got)>=2: stop=i+1
        tot+=w; hit+=w*(stop==6)
    return Fraction(hit,tot)
print("R3",r3((4,3,3)))
# R1: random priority schedules, separately validated; and lower bound by total work
J=dict(A=3,B=2,C=4,D=2,E=5,F=3,G=2,H=4,I=3);D=dict(C="A",D="AB",E="B",F="CD",G="E",H="DE",I="G");L="CDGI"
best=(99,)
for _ in range(400000):
    order=list(J); random.shuffle(order); who={j:random.choice("ab") for j in J}; who.update(E="b",F="b",H="a")
    fin={};free=dict(a=0,b=0);lathe=0;pend=order[:];plan=[]
    while pend:
        j=next(x for x in pend if all(d in fin for d in D.get(x,""))); pend.remove(j)
        s=max([free[who[j]]]+[fin[d] for d in D.get(j,"")]+([lathe] if j in L else [])); e=s+J[j]; fin[j]=e; free[who[j]]=e; plan.append((j,who[j],s,e))
        if j in L: lathe=e
    if max(fin.values())<best[0]: best=(max(fin.values()),plan)
print("R1",best,"work/2 =",sum(J.values())/2)
