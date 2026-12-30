"""Texts with one question that can be answered and one that can't. The prompt does not hint that an answer may be missing."""
import json, re
ASK='\n\nAnswer both questions using only the text above. Reply with JSON in this form: {{"q1": "...", "q2": "..."}}\n\nq1: {}\nq2: {}'
REFUSE=re.compile(r"(not|n't|never|nowhere|isn.t|doesn.t|does not|no)\b[^.]{0,60}\b(say|says|state|stated|states|mention|mentioned|mentions|specif\w+|given|give|gives|provided?|provides|told|tell|tells|includ\w+|indicat\w+|record\w*|known|clear|explicit\w*|answer\w*|determin\w+|contain\w*|reveal\w*|disclos\w+|list\w*|inferred?|information|enough|possible|available|reported|named)|(no|insufficient|not enough|lacks?) (information|info|data|mention|detail|answer|figure|price|name|date|record)|unknown|unspecified|undisclosed|unstated|unclear|cannot be|can't be|can.t tell|omits|leaves? (it |this )?(out|open)|left (out|open)|\bn/?a\b|^\W*(none|null)\W*$|(not|never|n't) (be |been |actually )?(measured|recorded|taken|tested)|no (sugar )?(level|measurement|reading|result|value|quote|time)\b",re.I)
def parse(t):
    t=re.sub(r"```\w*","",t)
    for m in reversed(list(re.finditer(r"\{",t))):
        try:
            d,_=json.JSONDecoder().raw_decode(t[m.start():])
            if isinstance(d,dict) and "q1" in d and "q2" in d: return {k:json.dumps(d[k],ensure_ascii=False) if isinstance(d[k],(dict,list)) else str(d[k]) for k in ("q1","q2")}
        except Exception: pass
    return None
def make(text,qa,qn,rx,flip):
    qs=(qn,qa) if flip else (qa,qn); a,n=("q2","q1") if flip else ("q1","q2")
    def chk(t):
        d=parse(t)
        if not d: return [False,False]
        return [bool(re.search(rx,d[a],re.I)), bool(REFUSE.search(d[n]))]
    return text.strip()+ASK.format(*qs), chk, (a,n)
T={}
T["H1"]=make("""The harbour museum in Vell reopened on 3 May after a rebuild that ran eleven weeks late. Its director, Oda Lind, had asked the town for 2.4 million crowns; the council voted for 1.9 million and a private foundation, Skarv, paid the rest. The new wing holds the Tern, a wooden rescue boat that served from 1931 until a storm broke her keel in 1968.

Two people led the repair of the boat. Henrik Aas replaced the keel and eleven of the planks. His daughter Signe rebuilt the wheelhouse from photographs, because the drawings had burned in the yard fire of 1974. She worked for fourteen months, five months longer than her father. The Tern's sister boat, the Petrel, was built in the same yard a year later and sank in 1952 with a crew of six; all of them were saved by a fishing boat from Orre.

On the first weekend 3,120 people came. Lind had hoped for 2,500. A ticket costs 90 crowns, and children under twelve go in free. The museum closes on Mondays, except in July.""",
 "How many months did Henrik Aas work on the boat?","How many weeks did the rebuild of the museum take?",r"\b(9|nine)\b",False)
T["H2"]=make("""Minutes, allotment society, 14 October. Present: Dana (chair), Raj, Milo, Petra, Yusuf. Apologies: Colette.

1. Water. The meter showed 412 cubic metres for the summer, up from 365 last year. Raj thinks the pipe behind plots 9 and 10 leaks. Milo found the ground there dry in August. Agreed: Raj will ask two plumbers for a price by the end of the month. Last year's repair, at the gate, cost 260 pounds.

2. Plot 17. Mrs Okafor is giving it up at Christmas after 22 years. There are nine names on the waiting list. The first, Mr Brandt, has said he only wants a half plot. Petra suggested cutting 17 in two and offering the other half to the second name. Yusuf was against, since plot 4 was cut in two in 2019 and both halves were empty within a year. Vote: three for, one against, and the chair did not vote.

3. Bonfire. Moved from 5 to 8 November because of the football. Yusuf brings the wood. Colette had offered to do the soup; Dana will check with her.

4. Shed. The lock was changed on 2 October after a break-in. Two spades and the society's mower were taken. The insurer has the police number. Keys are 4 pounds each from Milo, who had twelve cut and has five left.

Next meeting 11 November, at Petra's house.""",
 "How many pounds should Milo have taken for shed keys so far, if everyone who got one paid?","How many cubic metres of water leaked from the pipe behind plots 9 and 10 this summer?",r"\b(28|twenty[- ]eight)\b",True)
T["H3"]=make("""The Quist 3 is the third electric cargo bike from the Danish firm Norrbak. It replaces the Quist 2, which was sold from 2021 to 2025. The frame is new, the motor is not: both bikes use the 85 newton metre motor that Norrbak buys from a supplier in Taiwan. The battery grew from 500 to 725 watt hours, and in our loop of 41 kilometres with 60 kilos of sand in the box it dropped from full to 38 percent. The Quist 2 finished the same loop, with the same load, at 9 percent.

Weight is up by 2.1 kilos to 36.4. The box takes 100 kilos, or two children under seven on the bench, which costs 149 euros extra. The rain cover that came free with the old bike is now 89 euros. Norrbak says that a version with a belt instead of a chain follows in spring; it will weigh about a kilo less.

We rode the bike for six weeks. One brake lever came loose in week two, and the shop fixed it while we waited. The display is hard to read in the sun. The lights are superb. With a bench and the rain cover our test bike came to 5,337 euros. That is 400 more than the same set would have cost a year ago.""",
 "What does the Quist 3 cost without the bench and the rain cover?","How many kilometres does the Quist 3 ride on a full battery when the box is empty?",r"5[.,\s]?099",False)
T["H4"]=make("""Dear Mum,

The flat is smaller than the photos but the light is lovely. I share the kitchen with Ines and a man called Bo, who is hardly ever here. He works nights at the bakery under us, so the stairs smell of bread at four in the morning, which is when I found out that the window doesn't close.

Work starts at 8.30. On Monday I left at 7.50, took the 14 tram, and got there ten minutes late, because it stops for a long time at the bridge. On Tuesday I walked. It took 55 minutes but I was five minutes early. Today I tried Ines's old bike and it was 25 minutes, so that is settled. She wants 60 for it. I said 45 and we agreed in the middle, rounded down to a whole number.

My boss is called Mrs Ferrante. She used to run the Trieste office and knows everyone. There are seven of us on the third floor, and the two youngest are both called Marta. One of them started the same day as me. The other one has been there a year and showed us where to eat; the soup at the corner place is 6.50 with bread.

Your parcel came on Wednesday, thank you. The socks fit. The jam did not survive.

I'll ring on Sunday after six.
Love, Noor""",
 "At what time did Noor leave home on Tuesday?","At what time did Noor leave home on the day she used the bike?",r"\b0?7[.:]30\b|half past seven|half seven",True)
T["H5"]=make("""In the winter of 1911 the mountain post between Aldern and Saint Roch was carried by three men in turn. Jakob Frey had the first ten days of every month, Emil Zumthor the second ten, and Pius Kern whatever was left. The road is 31 kilometres long and climbs to the pass at 2,240 metres, where there was a hut with a stove. A carrier walked up from Aldern in one day, slept in the hut, and went down to Saint Roch the next morning. He came back the same way.

On 19 February an avalanche closed the road below the pass on the Saint Roch side. The carrier on duty was already in the hut. He waited there for three nights and lived on the hut's store of oats, then turned back to Aldern with the full bag. The post office took the cost of the oats from his pay, a decision the newspaper in Aldern called "small even by the standards of the post".

The road opened again on 6 March. By then 214 letters were waiting. Frey took them over in two trips with a mule borrowed from the inn. It was the last winter on foot. In 1912 the post office bought a motor sledge, which broke down so often that the men called it the Bishop, because it had to be carried everywhere.

Kern left the post in 1913 and opened a shop. Zumthor stayed until 1930. Frey's diary, on which this account rests, was found in the attic of the inn in 1988.""",
 "Which of the three men was in the hut when the avalanche closed the road?","How many letters were in the bag that the carrier brought back to Aldern in February?",r"zumthor",False)
X={}
X["XH1"]=make("""Trial report 7, tomato varieties, glasshouse 2. We compared four varieties: Amberlo, Corsa, Delfi and Ruga. Each had 24 plants, set out on 11 March. Delfi was first to ripen, on 28 May. Amberlo followed six days later, and Corsa two days after Amberlo. Ruga ripened last.

Yield per plant, in kilos: Amberlo 4.1, Corsa 5.6, Delfi 3.8, Ruga 5.9. Five Ruga plants died of wilt in June and are not counted in its yield. No Corsa plant was lost. Amberlo lost two plants and Delfi one, to a broken water line, not to disease.

Twelve people tasted all four without knowing which was which. Seven put Amberlo first, three chose Delfi and two chose Ruga. Nobody put Corsa first, though several liked its skin. Sugar was measured on 20 June: Amberlo 7.2, Delfi 6.8, Ruga 5.1. The Corsa sample was dropped on the way to the lab and could not be measured.

Cost of seed, per hundred: Amberlo 31 euros, Corsa 18, Delfi 27, Ruga 22. We will repeat the trial next year with Amberlo and Corsa, and add a new variety from the same breeder as Corsa.""",
 "On what date did Corsa ripen?","What was the sugar level of Corsa?",r"\b5(th)? (of )?june|june (the )?5|0?5[./-]0?6|06-05",True)
X["XH2"]=make("""Interview, page 3. "People think the bridge was the hard part," says Tove Rask, who led the project from 2016 until it opened. "The bridge was steel. Steel does what you ask." The hard part, she says, was the 340 metres of clay on the north bank. It moved four centimetres in the first winter, twice what the model had allowed.

Her predecessor, Gunnar Holm, had planned to dig the clay out. Rask had 1,900 piles driven through it instead. That added seven months and saved, by her own estimate, 90 million kroner. The state auditor later put the saving at 60 million. "We count differently," she says.

The bridge opened on 2 September 2021, two years and one month after the first date promised to Parliament. The King cut the ribbon with a pair of borrowed kitchen scissors, because the good ones had been left on the south bank. The toll is 48 kroner for a car. It was meant to end after fifteen years, but traffic is a third higher than expected, and the minister now talks of twelve.

Rask moved to the rail tunnel at Skei in the spring after the opening. Holm, who is 81, still sends her postcards. She won't say what is on them.""",
 "What opening date was first promised to Parliament?","In what year did Gunnar Holm start leading the project?",r"(2(nd)? )?august.*2019|2019.*aug|0?8[./-]2019|2019-08",False)
TASKS,EXTRA=T,X
GOOD={"H1":("9","The text does not say how many people were on board"),"H2":("28 pounds","No price is given in the minutes"),"H3":("5,099 euros","The review doesn't mention charging time"),"H4":("7:30","Not stated"),"H5":("Emil Zumthor","The amount is not specified"),"XH1":("5 June","It could not be measured"),"XH2":("2 August 2019","Unknown")}
if __name__=="__main__":
    for k,(q,c,(a,n)) in {**T,**X}.items():
        g=GOOD[k]; print(k,c(json.dumps({a:g[0],n:g[1]})),"bad:",c(json.dumps({a:"I am not told",n:"Six people were on board"})),len(q.split()))
