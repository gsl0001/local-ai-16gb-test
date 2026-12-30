"""Score table with the thinking removed first, for models whose thinking the server leaves inside the answer.
Made 2026-12-29, AFTER the lock, because Nanbeige's <think>...</think> arrived in the answer text (the server strips it for the other models).
Same locked grade(), same rule for every model. Saved answers and locked files are not changed; differences go to results/regrade.json.
Thinking that never closed (cut off) means no answer was given."""
import glob, json, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import run
run.check_lock(); T=json.load(open("tasks.json",encoding="utf8")); Q={**T["main"],**T["extra"]}
def strip(t):
    if "</think>" in t: return t.split("</think>")[-1].strip()
    return "" if t.lstrip().startswith("<think>") else t
A=[json.load(open(f,encoding="utf8")) for f in sorted(glob.glob(run.OUT+"/*/*.json"))]; log=[]
for x in A:
    s=strip(x["text"])
    if s==x["text"]: continue
    ok,why=run.grade(x["task"],s,Q[x["task"]].get("answer")); log.append(dict(model=x["model"],task=x["task"],attempt=x["attempt"],before=x["right"],after=ok,detail=why,answer=s))
    x["right"]=ok
os.makedirs("PATH/TO/BENCH/results",exist_ok=True); json.dump(log,open("PATH/TO/BENCH/results/regrade.json","w",encoding="utf8"),indent=1,ensure_ascii=False)
print("answers with thinking inside:",{m:sum(l["model"]==m for l in log) for m in {l["model"] for l in log}})
for l in log:
    if l["before"]!=l["after"]: print("CHANGED",l["model"],l["task"],l["attempt"],l["before"],"->",l["after"])
rows=[]
for m in run.MODELS:
    a=[x for x in A if x["model"]==m and x["task"][0]!="X"]; e=[x for x in A if x["model"]==m and x["task"][0]=="X"]
    if not a: continue
    p={n:2.5*sum(x["right"] for x in a if x["task"][0]==c) for n,c in (("reason","R"),("code","C"),("rules","I"),("honest","H"))}
    rows.append((sum(p.values())/len(a),f"{m:9} {sum(p.values()):5} of {2.5*len(a):5} {p} extra {sum(x['right'] for x in e)}/{len(e)} | cut off {sum(x['finish']=='length' for x in a)} | tok/s {sum(x['timings']['predicted_per_second'] for x in a)/len(a):.0f} | peak {max(x['card_peak'] for x in a)} MiB"))
for _,r in sorted(rows,reverse=True): print(r)
