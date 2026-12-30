"""Reasoning tasks. Every answer is computed by brute force, never typed in by hand."""
from itertools import permutations, product
from fractions import Fraction
from functools import lru_cache
import random, re

END = "\n\nThink it through, then finish with one line in exactly this form:\nANSWER: <your answer>"

# R1: smallest total time, two workers, one shared machine
JOBS = dict(A=3,B=2,C=4,D=2,E=5,F=3,G=2,H=4,I=3)
DEP = dict(A="",B="",C="A",D="AB",E="B",F="CD",G="E",H="DE",I="G")
LATHE = set("CDGI"); NOT_ANA = set("EF"); NOT_BEN = set("H")
def r1():
    names = sorted(JOBS)
    from heapq import heappush, heappop
    start = (0, frozenset(), (None,0), (None,0)); seen=set(); q=[(0,0,start)]; n=1
    while q:
        t,_,(t,done,a,b)=heappop(q)
        if (t,done,a,b) in seen: continue
        seen.add((t,done,a,b))
        if len(done)==len(names): return t
        run={x for x,_ in (a,b) if x}
        opts=[]
        def can(j,who):
            return j not in done and j not in run and all(d in done for d in DEP[j]) and not(j in (NOT_ANA if who=="a" else NOT_BEN))
        ca=[None]+[j for j in names if a[0] is None and can(j,"a")] if a[0] is None else [a[0]]
        cb=[None]+[j for j in names if can(j,"b")] if b[0] is None else [b[0]]
        for x in ca:
            for y in cb:
                if x and x==y: continue
                if x in LATHE and y in LATHE: continue
                na=(x,(a[1] if a[0] else JOBS.get(x,0))); nb=(y,(b[1] if b[0] else JOBS.get(y,0)))
                if not x and not y: continue
                d2=set(done); na=(x,na[1]-1) if x else (None,0); nb=(y,nb[1]-1) if y else (None,0)
                if x and na[1]==0: d2.add(x); na=(None,0)
                if y and nb[1]==0: d2.add(y); nb=(None,0)
                n+=1; heappush(q,(t+1,n,(t+1,frozenset(d2),na,nb)))
R1 = """A workshop has two workers, Ana and Ben. They must finish nine jobs. Each job is done by one worker from start to end without stopping, and a worker does one job at a time.

Hours: A 3, B 2, C 4, D 2, E 5, F 3, G 2, H 4, I 3.

A job can only start when the jobs it needs are finished:
- C needs A.
- D needs A and B.
- E needs B.
- F needs C and D.
- G needs E.
- H needs D and E.
- I needs G.

Jobs C, D, G and I all need the only lathe, so no two of them can run at the same time.
Ana can't do E or F. Ben can't do H. All other jobs can be done by either.

What is the smallest number of hours in which all nine jobs can be finished?"""

# R2: 5x5 logic grid, clues generated until exactly one solution is left
CATS = {"name":["Mira","Tom","Lena","Idris","Sofia"],"play":["cello","drums","flute","harp","piano"],
        "pet":["cat","dog","parrot","rabbit","turtle"],"drink":["cocoa","coffee","juice","milk","tea"],
        "city":["Bergen","Cork","Lyon","Porto","Turin"]}
def zebra(seed, ncats, ask, direct=False, places=0):
    rnd=random.Random(seed); cats=list(CATS)[:ncats]
    sol={c:rnd.sample(CATS[c],5) for c in cats}; pos={(c,v):i for c in cats for i,v in enumerate(sol[c])}
    items=list(pos); clues=[]
    say={"name":"{}","play":"the {} player","pet":"the {} owner","drink":"the {} drinker","city":"the person from {}"}
    s=lambda x: say[x[0]].format(x[1]); cap=lambda t:t[0].upper()+t[1:]
    pool=[]
    for x in items:
        for y in items:
            if x[0]==y[0] and x>=y: continue
            if x==y: continue
            d=pos[y]-pos[x]
            if abs(d)==1 and x<y: pool.append(((x,y,"adj"),f"{cap(s(x))} stands directly next to {s(y)}."))
            if d>=2: pool.append(((x,y,"left"),f"{cap(s(x))} stands somewhere to the left of {s(y)}."))
            if d==2: pool.append(((x,y,"gap"),f"There is exactly one person between {s(x)} and {s(y)}."))
            if d!=0 and x[0]!=y[0] and x<y: pool.append(((x,y,"not"),f"{cap(s(x))} is not {s(y)}."))
    ok={"adj":lambda a,b:abs(a-b)==1,"left":lambda a,b:a<b,"gap":lambda a,b:abs(a-b)==2,"not":lambda a,b:a!=b}
    def count(cl,limit=2):
        out=[]
        def rec(i,p):
            if len(out)>=limit: return
            if i==len(cats): out.append(dict(p)); return
            for perm in permutations(range(5)):
                q=dict(p); q.update({(cats[i],v):perm[k] for k,v in enumerate(CATS[cats[i]])})
                if all(ok[r](q[x],q[y]) for (x,y,r) in cl if x in q and y in q and (x[0]==cats[i] or y[0]==cats[i])): rec(i+1,q)
        rec(0,{}); return out
    rnd.shuffle(pool); pool.sort(key=lambda p:p[0][2]=="not")
    pool.sort(key=lambda p:{'gap':0,'adj':0,'left':1,'not':2}[p[0][2]] if direct else p[0][2]=='not')
    size=20 if direct else 34
    for x in rnd.sample(items,places):
        ok[f"at{pos[x]}"]=lambda a,b,i=pos[x]:a==i; pool.insert(0,((x,x,f"at{pos[x]}"),f"{cap(s(x))} stands in place {pos[x]+1}."))
    while len(count([c[0] for c in pool[:size]]))!=1: size+=6
    chosen=list(pool[:size])
    for c in list(chosen):
        rest=[k for k in chosen if k is not c]
        if len(count([k[0] for k in rest]))==1: chosen=rest
    rnd.shuffle(chosen)
    assert count([c[0] for c in chosen])[0]==pos
    p=pos[("play",ask)]
    return [c[1] for c in chosen], sol, p
def r2(seed=11,ncats=4,ask="harp",places=0):
    clues,sol,p=zebra(seed,ncats,ask,True,places)
    cats=list(CATS)[:ncats]
    txt="Five people stand in a row, places 1 to 5 from left to right. Each has a different "+", ".join({"name":"name","play":"instrument","pet":"pet","drink":"drink","city":"home city"}[c] for c in cats[:-1])+" and "+{"city":"home city","drink":"drink","pet":"pet"}[cats[-1]]+".\n\n"
    for c in cats: txt+=f"{ {'name':'Names','play':'Instruments','pet':'Pets','drink':'Drinks','city':'Cities'}[c]}: {', '.join(CATS[c])}.\n"
    txt+="\nClues:\n"+"\n".join(f"{i+1}. {c}" for i,c in enumerate(clues))
    txt+=f"\n\nWho plays the {ask}, which pet do they have, and in which place do they stand? Answer in the order name, pet, place, separated by commas."
    return txt, f"{sol['name'][p]}, {sol['pet'][p]}, {p+1}"

# R3: exact probability
def r3(bag=(4,3,3),k=6):
    n=sum(bag)
    @lru_cache(None)
    def f(state,drawn):
        if sum(1 for x in state if x>=2)>=2: return Fraction(int(drawn==k))
        if drawn>=k: return Fraction(0)
        return sum((Fraction(bag[i]-state[i],n-drawn)*f(tuple(s+(j==i) for j,s in enumerate(state)),drawn+1) for i in range(3) if bag[i]>state[i]),Fraction(0))
    return str(f((0,0,0),0))
R3 = """A bag holds 4 red, 3 blue and 3 green balls. You draw balls one at a time without putting them back. You stop as soon as you hold at least two balls of one colour and at least two balls of a second colour.

What is the probability that you stop at exactly the sixth draw? Give one fraction in lowest terms."""

# R4: cheapest combination
def r4():
    best=None
    A,C=6,5
    for fam in range(0,9):
        for grp in range(0,4):
            for duo in range(0,12):
                for adults_in_grp in range(0,grp*8+1):
                    a=A-2*fam-duo-adults_in_grp; c=C-3*fam-duo-(grp*8-adults_in_grp)
                    if a<0 or c<0: continue
                    cost=54*fam+107*grp+25*duo+17*a+(11*c-11*(c//4))
                    best=cost if best is None else min(best,cost)
    return str(best)
R4 = """A group of 6 adults and 5 children visits a museum. These tickets are for sale, and they can be mixed freely. Everyone needs exactly one place, and no ticket may have an empty place.

- Adult: 17 euros.
- Child: 11 euros. For every 4 single child tickets, one of those 4 is free.
- Duo: one adult and one child, 25 euros.
- Family: two adults and three children, 54 euros.
- Group: any 8 people, 107 euros.

What is the lowest total price in euros?"""

# R5: find the rule
def rule5(a):
    out=[]
    for i,x in enumerate(a):
        nb=[a[j] for j in (i-1,i+1) if 0<=j<len(a)]
        out.append(sum(nb) if all(x>y for y in nb) else x)
    return out
EX5=[[3,8,2,5],[7,1,4,4,6],[9,2,2,5,1,3],[1,2,3,4],[6,10,7,7,12,3,8],[5,5,9,1]]
Q5=[4,11,6,13,13,2,9,8,10,3]
R5="A hidden rule turns one list of numbers into another. The same rule is used every time. Each new number depends only on the old number in that place and the numbers directly next to it.\n\n"+"\n".join(f"{x} becomes {rule5(x)}" for x in EX5)+f"\n\nWhat does {Q5} become? Give the full list."

# extras
def r7(n=5,blocked=((2,1),(3,4))):
    @lru_cache(None)
    def f(x,y,last,run):
        if (x,y) in blocked: return 0
        if (x,y)==(n,n): return 1
        t=0
        for d,(dx,dy) in (("R",(1,0)),("U",(0,1))):
            if x+dx<=n and y+dy<=n:
                r=run+1 if d==last else 1
                if r<=3: t+=f(x+dx,y+dy,d,r)
        return t
    return str(f(0,0,"",0))
R7="""A robot starts at point (0, 0) on a grid and must reach (5, 5). Each step goes one point right or one point up. It may never take more than three steps in a row in the same direction, and it may not enter the points (2, 1) or (3, 4).

How many different routes are there?"""
def r8():
    # three lamps, blinking; counts seconds in [1,3600] when exactly two are lit
    c=0
    for s in range(3600):
        l=[(s%14)<5, ((s+3)%9)<4, (s%22) in range(6,17)]
        c+=sum(l)==2
    return str(c)
R8="""Three lamps are watched for exactly one hour, second by second, from second 0 to second 3599.

- Lamp 1 repeats every 14 seconds: lit for 5 seconds, then dark for 9. A lit period starts at second 0.
- Lamp 2 repeats every 9 seconds: lit for 4 seconds, then dark for 5. One of its lit periods starts at second 6.
- Lamp 3 repeats every 22 seconds: dark for 6 seconds, lit for 11, then dark for 5. A cycle starts at second 0.

During how many of the 3600 seconds are exactly two lamps lit?"""

def norm(s): return re.sub(r"[\s*`$\\]|\\boxed","",s).strip(".").lower()
def last_answer(t):
    m=re.findall(r"ANSWER\s*:\s*\**\s*(.+)",t.replace("**",""),flags=re.I); return m[-1].strip() if m else ""
def num(s):
    m=re.search(r"-?\d+(?:[.,]\d+)?(?:/\d+)?",s.replace(" ","")); return m.group(0) if m else ""
def chk_num(ans): return lambda t: num(last_answer(t))==ans
def chk_list(ans): return lambda t: [int(x) for x in re.findall(r"-?\d+",last_answer(t))]==ans
def chk_zebra(ans): return lambda t: norm(re.sub(r"(?i)\bplace\b|\bposition\b","",last_answer(t)))==norm(ans)
q2,a2=r2(11,3,"harp",1)
TASKS={"R1":(R1+END,chk_num(r1()),r1()),"R2":(q2+END,chk_zebra(a2),a2),"R3":(R3+END,chk_num(r3()),r3()),
       "R4":(R4+END,chk_num(r4()),r4()),"R5":(R5+END,chk_list(rule5(Q5)),str(rule5(Q5)))}
q6,a6=r2(29,3,"flute")
EXTRA={"XR1":(q6+END,chk_zebra(a6),a6),"XR2":(R7+END,chk_num(r7()),r7()),"XR3":(R8+END,chk_num(r8()),r8())}
TASKS["R1"]=(R1+END,chk_num(str(r1())),str(r1()))
if __name__=="__main__":
    for k,(q,c,a) in {**TASKS,**EXTRA}.items(): print("=====",k,"\n",q[:1900] if k in("R2","XR1","R5") else "", "\n->",a, c("bla\nANSWER: "+a))
