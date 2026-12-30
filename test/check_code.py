import glob,os
from sandbox import run
for f in sorted(glob.glob("ref/*.js")): k=os.path.basename(f)[:-3]; print(k,run(k,open(f,encoding="utf8").read()))
import re, tasks_code as t
for k,q in (("C1",t.C1),("XC2",t.XC2)): print("as given, buggy",k,run(k,re.search(r"```js\n(.*?)```",q,re.S)[1]))
esc='const P=console.log.constructor("return process")();'
for n,js in {"loop":"while(true){}","loop in fn":"function freeSlots(){while(true){}}","fs":"require('fs').readFileSync('C:/Windows/win.ini')",
 "escape":"const P=console.log.constructor('return process')();","fetch":"fetch('http://127.0.0.1')"}.items(): print(n,run("C1",js+";function freeSlots2(){}"))
