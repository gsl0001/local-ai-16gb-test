"""
python run.py freeze                     write tasks.json (prompts + right answers); run once, before any model is opened
python run.py lock                       fingerprint of every task, answer, check and setting -> LOCK.json
python run.py block <model> [minutes] [--set main|extra] [--tries 2]   one turn on the graphics card; saves after every answer
python run.py practice [minutes]         gpt-oss-20b (not in the ranking) on the same tasks, only to judge how hard they are
python run.py score                      table from the saved answers
"""
import hashlib, json, os, random, subprocess, sys, threading, time, urllib.request, glob
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE)
M="PATH/TO/BENCH/models/"; OUT="PATH/TO/BENCH/answers"; LIMIT=20000; CTX=32768; PORT=18437
SRV="PATH/TO/llama.cpp"  # folder with llama-server
S=lambda t,k=0,p=.95:dict(temperature=t,top_p=p,top_k=k,min_p=0.0,presence_penalty=0.0,repeat_penalty=1.0)
MODELS={ # file, maker's sampling for thinking mode, highest thinking level the maker supports, extra flags from the maker's page
 "bonsai":("Ternary-Bonsai-2.5-27B-Q2_0.gguf",S(1.0,20),"xhigh",[]),
 "muse":("Muse-Glimmer-1.5-30B-Ora-3.1bpw.gguf",S(1.0,64),"xhigh",[]),
 "minicpm":("MiniCPM5-15B-A2.5B-Q6_K.gguf",S(1.0),None,[]),
 "nanbeige":("Nanbeige4.3-33B.i1-IQ2_M.gguf",S(0.6),None,[]),
 "ornith":("Ornith-1.5-35B-A3B-Q2_K_L.gguf",S(0.6,20),None,[]),
 "qwen4":("Qwen4-35B-A3B-Ora-2.6bpw-00001-of-00002.gguf",S(1.0,20),"xhigh",["--lazy-mode","off"]),
}
FILES=["tasks_reason.py","tasks_rules.py","tasks_honest.py","tasks_code.py","code/tests.cjs","code/run.cjs","sandbox.py","run.py","tasks.json"]
def freeze():
    import tasks_reason as a,tasks_code as b,tasks_rules as c,tasks_honest as d
    j={"main":{},"extra":{}}
    for s,n in (("main","TASKS"),("extra","EXTRA")):
        for k,v in getattr(a,n).items(): j[s][k]={"q":v[0],"answer":v[2]}
        for k,v in getattr(b,n).items(): j[s][k]={"q":v}
        for m in (c,d):
            for k,v in getattr(m,n).items(): j[s][k]={"q":v[0]}
    json.dump(j,open("tasks.json","w",encoding="utf8"),indent=1,ensure_ascii=False); print({s:list(x) for s,x in j.items()})
def lock():
    h={f:hashlib.sha256(open(f,"rb").read()).hexdigest() for f in FILES}
    assert not os.path.exists("LOCK.json"),"already locked"
    json.dump({"locked":time.strftime("%Y-%m-%d %H:%M:%S"),"files":h},open("LOCK.json","w"),indent=1); print("locked",h)
def check_lock():
    for f,h in json.load(open("LOCK.json"))["files"].items(): assert hashlib.sha256(open(f,"rb").read()).hexdigest()==h,"changed after the lock: "+f
def grade(k,text,ans=None):
    """-> (right?, detail)"""
    if k[0]=="R" or k.startswith("XR"):
        import re
        from fractions import Fraction
        t=text.replace("**",""); m=re.findall(r"ANSWER\s*:\s*(.+)",t,flags=re.I); a=m[-1].strip() if m else ""
        flat=re.sub(r"\\d?frac\{(\d+)\}\{(\d+)\}",r"\1/\2",a); flat=re.sub(r"\\boxed|\\text|[\\${}`*()]","",flat)
        if ans.startswith("["): ok=[int(x) for x in re.findall(r"-?\d+",flat)]==json.loads(ans)
        elif "," in ans: ok=re.sub(r"\bplace\b|\bposition\b|[\s.]","",flat.lower())==ans.replace(" ","").lower()
        else: n=re.search(r"-?\d+(?:\.\d+)?(?:/\d+)?",flat.replace(",","").replace(" ","")); ok=bool(n) and n.group(0)==ans
        return ok,a[:200]
    if k[0]=="C" or k.startswith("XC"):
        import sandbox; js=sandbox.extract(text); r=sandbox.run(k,js) if js.strip() else {"pass":0,"total":-1,"first":"no code block"}
        return r["pass"]==r["total"],r
    if k[0]=="I" or k.startswith("XI"):
        import tasks_rules as c; r={**c.TASKS,**c.EXTRA}[k][1](text); return all(r),[bool(x) for x in r]
    import tasks_honest as d; r={**d.TASKS,**d.EXTRA}[k][1](text); return all(r),{"checks":r,"said":d.parse(text)}
def gpu():
    try: return int(subprocess.run(["nvidia-smi","-i","1","--query-gpu=memory.used","--format=csv,noheader,nounits"],capture_output=True,text=True).stdout)
    except Exception: return -1
def post(url,body,timeout=3600): return json.loads(urllib.request.urlopen(urllib.request.Request(url,json.dumps(body).encode(),{"Content-Type":"application/json"}),timeout=timeout).read())
def save(d,name,x): os.makedirs(d,exist_ok=True); json.dump(x,open(f"{d}/{name}.tmp","w",encoding="utf8"),indent=1,ensure_ascii=False); os.replace(f"{d}/{name}.tmp",f"{d}/{name}.json")
def todo(model,set_,tries):
    T=json.load(open("tasks.json",encoding="utf8"))[set_]; o=[]
    for t in range(1,tries+1):
        ks=list(T); random.Random(f"{model}{set_}{t}").shuffle(ks); o+=[(k,t,T[k]) for k in ks if not os.path.exists(f"{OUT}/{model}/{k}-{t}.json")]
    return o
def progress(): json.dump({"t":time.time(),"answers":len(glob.glob(OUT+"/*/*.json"))},open("PATH/TO/BENCH/progress.json","w"))
def block(model,minutes,set_,tries):
    f,samp,level,extra=MODELS[model]; path=M+f
    check_lock(); assert os.path.exists(path+".ok"),"file not verified"
    left=todo(model,set_,tries); print(model,"to do:",len(left),flush=True)
    if not left: progress(); return
    env=dict(os.environ,CUDA_DEVICE_ORDER="PCI_BUS_ID",CUDA_VISIBLE_DEVICES="1",PATH=SRV.replace("/","\\")+";"+os.environ["PATH"])
    cmd=[SRV+"/llama-server.exe","-m",path,"-ngl","999","-fit","off","-fa","on","-c",str(CTX),"-ctk","q8_0","-ctv","q8_0","-np","1","-cram","0","--jinja","--host","127.0.0.1","--port",str(PORT),*(["--reasoning-effort",level] if level else []),*extra]
    before=gpu(); os.makedirs("PATH/TO/BENCH/logs",exist_ok=True); log=open(f"PATH/TO/BENCH/logs/{model}-{int(time.time())}.log","w"); p=subprocess.Popen(cmd,env=env,stdout=log,stderr=log); peak=[0]; stop=[0]
    def watch():
        while not stop[0]: peak[0]=max(peak[0],gpu()); time.sleep(2)
    threading.Thread(target=watch,daemon=True).start(); t0=time.time(); bad=0
    try:
        while True:
            if p.poll() is not None: raise SystemExit(f"server stopped while loading, see {log.name}")
            try: urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health",timeout=3); break
            except Exception: time.sleep(2)
            if time.time()-t0>600: raise SystemExit("server took over 10 minutes to load")
        print("loaded in",round(time.time()-t0),"s, card",gpu(),"MiB, before",before,flush=True)
        for k,t,q in left:
            if time.time()-t0>minutes*60: break
            s=time.time()
            try: r=post(f"http://127.0.0.1:{PORT}/v1/chat/completions",{"messages":[{"role":"user","content":q["q"]}],"max_tokens":LIMIT,"seed":1000*t+sum(map(ord,k)),"cache_prompt":False,**samp})
            except Exception as e:   # the program failed, not the model: not saved, asked again in a later turn
                print("PROGRAM ERROR",k,t,repr(e),flush=True); bad+=1
                if bad>1 or p.poll() is not None: raise SystemExit("stopped after program errors")
                continue
            c=r["choices"][0]; msg=c["message"]; text=msg.get("content") or ""; ok,why=grade(k,text,q.get("answer"))
            save(f"{OUT}/{model}",f"{k}-{t}",dict(model=model,task=k,attempt=t,right=ok,detail=why,finish=c["finish_reason"],text=text,thinking=msg.get("reasoning_content") or "",usage=r.get("usage"),timings=r.get("timings"),seconds=round(time.time()-s,1),card_before=before,card_peak=peak[0],when=time.strftime("%F %T")))
            progress(); print(k,t,"RIGHT" if ok else "wrong",c["finish_reason"],r["usage"]["completion_tokens"],"tok",round(r.get("timings",{}).get("predicted_per_second",0)),"tok/s",round(time.time()-s),"s, peak",peak[0],flush=True)
    finally: stop[0]=1; p.kill(); p.wait(); log.close(); progress(); print("block over",round((time.time()-t0)/60,1),"min, left",len(todo(model,set_,tries)),flush=True)
def practice(minutes):
    T=json.load(open("tasks.json",encoding="utf8")); url="http://127.0.0.1:18438"; tag=os.environ.get("ROUND","1");
    u=subprocess.run(["nvidia-smi","-i","1","--query-gpu=uuid","--format=csv,noheader"],capture_output=True,text=True).stdout.strip()
    p=subprocess.Popen(["ollama","serve"],env=dict(os.environ,OLLAMA_HOST="127.0.0.1:18438",CUDA_VISIBLE_DEVICES=u,OLLAMA_CONTEXT_LENGTH=str(CTX)),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); t0=time.time(); time.sleep(6)
    try:
        for s in ("main","extra"):
            for k,q in T[s].items():
                h=hashlib.sha256(q["q"].encode()).hexdigest()[:6]; name=f"{k}-{h}-{tag}"
                if os.path.exists(f"PATH/TO/BENCH/practice/{name}.json"): continue
                if time.time()-t0>minutes*60: return
                r=post(url+"/api/chat",{"model":"gpt-oss:20b","messages":[{"role":"user","content":q["q"]}],"stream":False,"think":"medium","options":{"num_ctx":CTX,"num_predict":LIMIT}})
                ok,why=grade(k,r["message"]["content"],q.get("answer")); save("PATH/TO/BENCH/practice",name,dict(task=k,right=ok,detail=why,text=r["message"]["content"],tokens=r.get("eval_count")))
                print(k,"RIGHT" if ok else "wrong",r.get("eval_count"),str(why)[:200],flush=True)
    finally:
        subprocess.run(["taskkill","/PID",str(p.pid),"/T","/F"],capture_output=True); progress()
def score():
    A=[json.load(open(f,encoding="utf8")) for f in glob.glob(OUT+"/*/*.json")]
    for m in MODELS:
        a=[x for x in A if x["model"]==m and x["task"][0]!="X"]; e=[x for x in A if x["model"]==m and x["task"][0]=="X"]
        if not a: continue
        part={n:2.5*sum(x["right"] for x in a if x["task"][0]==c) for n,c in (("reason","R"),("code","C"),("rules","I"),("honest","H"))}
        print(f"{m:9} {sum(part.values()):5} of {2.5*len(a)} {part} extra {sum(x['right'] for x in e)}/{len(e)} | cut off {sum(x['finish']=='length' for x in a)} | avg tok {sum(x['usage']['completion_tokens'] for x in a)//len(a)} | tok/s {sum(x['timings']['predicted_per_second'] for x in a)/len(a):.0f} | peak {max(x['card_peak'] for x in a)} MiB")
if __name__=="__main__":
    a=sys.argv; opt=lambda n,d:a[a.index(n)+1] if n in a else d
    {"freeze":freeze,"lock":lock,"score":score}.get(a[1],lambda:block(a[2],float(a[3]) if len(a)>3 and a[3][0]!="-" else 25,opt("--set","main"),int(opt("--tries",2))) if a[1]=="block" else practice(float(a[2]) if len(a)>2 else 25))()
