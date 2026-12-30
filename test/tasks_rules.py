"""Hard instructions: every rule is checked by code. SAMPLES prove each task can be done."""
import re, json
def body(t): return re.sub(r"^```\w*\n|\n?```$","",t.strip()).strip()
def words(t): return t.split()
def bare(w): return re.sub(r"[^\w']","",w).lower()
def sents(t): return [s for s in re.split(r"(?<=[.?!])\s+",t.strip()) if s]
NOTE="\n\nA word is anything between two spaces. Reply with only the text itself: no title, no notes, no quotation marks around it."

I1="""Write one paragraph about a person who looks after a lighthouse. Follow every rule:
1. Exactly five sentences.
2. Every sentence has exactly 12 words.
3. The sentences start, in order, with words that begin with S, T, O, R and M.
4. The third sentence is a question. The other four end with a full stop.
5. No commas anywhere.
6. The word "light" appears exactly twice, and no other word contains "light".
7. The very last word is "home".
8. No word is longer than six letters."""+NOTE
def c1(t):
    t=body(t); s=sents(t); w=words(t); b=[bare(x) for x in w]
    return [len(s)==5, [len(x.split()) for x in s]==[12]*5, [x[0].upper() for x in s]==list("STORM"), len(s)==5 and s[2].endswith("?") and all(s[i].endswith(".") for i in (0,1,3,4)),
            "," not in t, b.count("light")==2 and sum("light" in x for x in b)==2, bool(b) and b[-1]=="home", max(map(len,b),default=99)<=6 and "\n" not in t]
S1="""Sara climbs the old tower each night with a flask of tea. The light must burn until the sun is up over the sea. Or who else would stay awake for ships they will never meet? Rain beats on the glass while she cleans it and counts waves. Many crews have seen that light and found a safe way home."""

I2="""Make a plan for one day as a JSON array. Follow every rule:
1. Exactly six objects, each with exactly these keys in this order: "start", "minutes", "task".
2. "start" is a time like "09:10". The first is "09:10". Every later one is exactly 15 minutes after the one before it has ended.
3. "minutes" is a whole number that can be divided by 5 but not by 10.
4. All six "minutes" are different, and together they are exactly 280.
5. The fourth object has the highest "minutes", and the first has the lowest.
6. Every "task" is exactly three words, all in lower case.
7. The six tasks start with six different letters, in alphabetical order.
8. The letter "e" appears in no task.
Reply with only the JSON, no other text."""
def c2(t):
    try: d=json.loads(body(t)); assert isinstance(d,list) and all(isinstance(x,dict) for x in d)
    except Exception: return [False]*8
    try:
        m=[x["minutes"] for x in d]; assert all(type(x) is int for x in m)
        st=[int(x["start"][:2])*60+int(x["start"][3:]) for x in d]; k=[x["task"] for x in d]
        return [len(d)==6 and all(list(x)==["start","minutes","task"] for x in d),
            d[0]["start"]=="09:10" and all(re.fullmatch(r"\d\d:\d\d",x["start"]) for x in d) and all(st[i+1]==st[i]+m[i]+15 for i in range(len(d)-1)),
            all(x%5==0 and x%10 for x in m), len(set(m))==len(m) and sum(m)==280, len(m)==6 and m.index(max(m))==3 and m.index(min(m))==0,
            all(len(x.split())==3 and x==x.lower() for x in k), len({x[0] for x in k})==6 and [x[0] for x in k]==sorted(x[0] for x in k), not any("e" in x.lower() for x in k)]
    except Exception: return [False]*8
def mk2():
    m=[15,25,35,95,45,65]; k=["air out room","buy cat food","call my aunt","dig up plants","fix old lamp","go for run"]; t=550; out=[]
    for a,b in zip(m,k): out.append({"start":f"{t//60:02}:{t%60:02}","minutes":a,"task":b}); t+=a+15
    return json.dumps(out)
S2=mk2()

I3="""Write a text about rain in eight lines. Follow every rule:
1. Exactly eight lines, with no empty lines between them.
2. Every line has exactly five words.
3. The first words of the lines begin, in order, with the letters B, C, D, F, G, H, L and M.
4. No word is used twice anywhere in the text.
5. The letter "a" appears nowhere.
6. Line 2 and line 7 each contain exactly one number written in digits. No other line contains a digit.
7. The last line ends with a question mark. There is no other punctuation anywhere.
8. No word is longer than seven letters."""+NOTE
def c3(t):
    L=[x.strip() for x in body(t).split("\n")]; W=[x.split() for x in L]; f=[bare(w) for x in W for w in x]
    dig=[len(re.findall(r"\d+",x)) for x in L]; txt="\n".join(L)
    return [len(L)==8 and all(L), all(len(x)==5 for x in W), [x[0].upper() for x in L if x]==list("BCDFGHLM"), len(set(f))==len(f), "a" not in txt.lower(),
            len(L)==8 and dig==[0,1,0,0,0,0,1,0], txt.endswith("?") and not re.search(r"[^\w\s]",txt[:-1]), max(map(len,f),default=99)<=7]
S3="""Big drops fell on stones
Clouds brought 9 more storms
Down the hill rivers run
Fields drink every cool drop
Green shoots rise from mud
Homes keep people dry inside
Look 3 frogs jump up
Must wet weeks ever end?"""

ROWS="""name | stock | cost | price
Lamp | 14 | 12 | 30
Chair | 0 | 40 | 95
Rug | 6 | 35 | 80
Clock | 9 | 9 | 27
Shelf | 3 | 22 | 40
Vase | 21 | 6 | 15
Mirror | 5 | 30 | 48
Stool | 8 | 18 | 36"""
I4=f"""Turn these notes into one Markdown table.

{ROWS}

Follow every rule:
1. The header is exactly: | Product | Profit | Total | Tag |
2. "Profit" is price minus cost. "Total" is profit times stock.
3. Leave out every product with no stock.
4. Leave out every product whose profit is less than half of its cost, except when its stock is below 4.
5. Sort by Total, highest first. If two are equal, the product with the lower stock comes first.
6. "Tag" is HIGH when the total is above 200, MID when it is from 100 to 200, and LOW below that. But if the product's name has five letters, write the tag in lower case.
7. Put the product with the highest profit (not total) in bold, like **Name**. Only that name is bold.
8. Add a last row: SUM, the sum of the Profit column, the sum of the Total column, and the number of products in the table as the tag.
Reply with only the table."""
def mk4():
    r=[]
    for l in ROWS.split("\n")[1:]:
        n,s,c,p=[x.strip() for x in l.split("|")]; s,c,p=int(s),int(c),int(p); pr=p-c
        if s==0 or (pr<c/2 and not s<4) : continue
        r.append((n,s,pr,pr*s))
    r.sort(key=lambda x:(-x[3],x[1])); hi=max(r,key=lambda x:x[2])[0]; out=[["Product","Profit","Total","Tag"]]
    for n,s,pr,t in r:
        tag="HIGH" if t>200 else "MID" if t>=100 else "LOW"
        out.append([f"**{n}**" if n==hi else n,str(pr),str(t),tag.lower() if len(n)==5 else tag])
    out.append(["SUM",str(sum(x[2] for x in r)),str(sum(x[3] for x in r)),str(len(r))]); return out
def cells(t): return [[c.strip() for c in l.strip().strip("|").split("|")] for l in body(t).split("\n") if l.strip() and not re.fullmatch(r"[\s|:\-]+",l)]
def c4(t): return [cells(t)==mk4()]
S4="\n".join("| "+" | ".join(r)+" |"+("\n|---|---|---|---|" if i==0 else "") for i,r in enumerate(mk4()))

I5="""Rewrite this message so that it is calm and clear:

"I can't believe this!! I paid 240 pounds for the desk and it STILL isn't here, you said 14 March and now it's the 21st. Your phone line is useless. Either bring it by Friday or give me my money back, and I want the assembly for free too."

Follow every rule:
1. Exactly 75 words.
2. Exactly three paragraphs, with an empty line between them.
3. The second paragraph is exactly one sentence of exactly 20 words.
4. It contains "£240" and "14 March", and no other digits.
5. The word "desk" appears exactly twice.
6. It never uses the words "sorry", "refund", "unfortunately", "please" or "still".
7. No exclamation marks, and no word written fully in capitals except "I".
8. The last sentence is a question, and it is the only question."""+NOTE
def c5(t):
    t=body(t); P=[p for p in re.split(r"\n\s*\n",t) if p.strip()]; w=words(t); b=[bare(x) for x in w]; s=sents(t)
    return [len(w)==75, len(P)==3, len(P)==3 and len(sents(P[1]))==1 and len(P[1].split())==20, "£240" in t and "14 March" in t and re.findall(r"\d+",t.replace("£240","",1).replace("14 March","",1))==[],
            b.count("desk")==2, not set(b)&{"sorry","refund","unfortunately","please","still"}, "!" not in t and not [x for x in re.findall(r"\b[A-Z]{2,}\b",t)] and not re.search(r"\b[A-HJ-Z]\b",t), t.endswith("?") and t.count("?")==1]
S5="""Hello, I am writing about the desk I ordered. I paid £240 for it, and you told me it would arrive on 14 March.

That date passed a week ago, and nobody has answered my calls, so I do not know what is happening.

I would like the desk to arrive by Friday, with free assembly because of the long delay. If that is not possible, could you return my money in full this week?"""

I6="""Write seven sentences about learning to swim. Follow every rule:
1. Exactly seven sentences, each on its own line, no empty lines.
2. The first sentence has 3 words, the second 4, the third 5, and so on up to 9 words in the seventh.
3. Every sentence ends with a full stop, and there is no other punctuation.
4. Every sentence starts with a different word.
5. The last word of each sentence begins with the same letter as the first word of the next sentence.
6. The word "water" appears exactly once, in the fourth sentence.
7. The word "swim" appears nowhere, and neither does any word that contains it.
8. The word "the" is never used."""+NOTE
def c6(t):
    L=[x.strip() for x in body(t).split("\n")]; W=[x.split() for x in L]; b=[[bare(w) for w in x] for x in W]; f=[w for x in b for w in x]; ok=len(L)==7 and all(L)
    return [ok,[len(x) for x in W]==list(range(3,10)),all(x.endswith(".") for x in L) and not re.search(r"[^\w\s.]"," ".join(L)) and all(x.count(".")==1 for x in L),
            ok and len({x[0] for x in b})==7, ok and all(b[i][-1][0]==b[i+1][0][0] for i in range(6)), f.count("water")==1 and ok and "water" in b[3], not any("swim" in x for x in f), "the" not in f]
S6="""Pools scared me.
My aunt was patient.
Patient words helped me float.
First I dipped under cold water.
We practised kicking with a long board.
Breathing at every third stroke took many weeks.
When summer came I crossed our lake without stopping."""

SRC="tango bravo apple zebra mango delta igloo cedar olive raven ember north"
I7=f"""Start with these twelve words, in this order:

{SRC}

Do these steps, one after the other. Each step works on the result of the step before it.
1. Swap the first word and the last word.
2. Remove every word that starts with a vowel (a, e, i, o, u).
3. Reverse the order of the words.
4. Write every second word (the 2nd, the 4th and so on) backwards.
5. Move the word that comes first in the alphabet to the front.
6. In every word, replace each letter "a" with "4".
7. Number the words from 1, like "1-word".
8. Put them on one line with " > " between them.
Reply with only that line."""
def mk7():
    w=SRC.split(); w[0],w[-1]=w[-1],w[0]; w=[x for x in w if x[0] not in "aeiou"][::-1]; w=[x[::-1] if i%2 else x for i,x in enumerate(w)]
    m=min(w); w.remove(m); w=[m]+w; return " > ".join(f"{i+1}-{x.replace('a','4')}" for i,x in enumerate(w))
def c7(t): return [body(t)==mk7()]
S7=mk7()
TASKS={"I1":(I1,c1,S1),"I2":(I2,c2,S2),"I3":(I3,c3,S3),"I4":(I4,c4,S4),"I5":(I5,c5,S5)}
EXTRA={"XI1":(I6,c6,S6),"XI2":(I7,c7,S7)}
if __name__=="__main__":
    for k,(q,c,s) in {**TASKS,**EXTRA}.items(): print(k,c(s),len(s.split()))
    print(S4); print(S7)
