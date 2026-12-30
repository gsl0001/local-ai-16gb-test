"""Runs a model's JavaScript: node permission mode (no network, no other files, no child programs), empty environment, 20 s, 256 MB."""
import subprocess, json, re, os, uuid, shutil
HERE=os.path.dirname(os.path.abspath(__file__)); CODE=os.path.join(HERE,"code"); BOX="PATH/TO/BENCH/box"
NODE=shutil.which("node")
def extract(t):
    b=re.findall(r"```(?:js|javascript|typescript|ts)?[^\S\n]*\n(.*?)```",t,re.S|re.I)
    return "\n".join(b[-1:]) if b else ""
def run(task,js):
    d=f"{BOX}/{uuid.uuid4().hex[:10]}"; os.makedirs(d)
    for f in ("run.cjs","tests.cjs"): shutil.copy(os.path.join(CODE,f),d)
    open(d+"/answer.js","w",encoding="utf8").write(js)
    try:
        r=subprocess.run([NODE,"--permission",f"--allow-fs-read={os.path.normpath(d)}\\*","--max-old-space-size=256","run.cjs",task,"answer.js"],cwd=d,env={"SystemRoot":os.environ["SystemRoot"]},capture_output=True,text=True,timeout=20)
        return json.loads(r.stdout) if r.stdout.startswith("{") else {"pass":0,"total":-1,"first":"crash: "+r.stderr[-300:]}
    except subprocess.TimeoutExpired: return {"pass":0,"total":-1,"first":"time limit"}
    finally: shutil.rmtree(d,ignore_errors=True)
