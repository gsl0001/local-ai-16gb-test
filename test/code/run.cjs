// node --permission ... run.cjs <task> <answer.js>: prints {"pass":n,"total":n,"first":"..."}; the answer runs in a bare vm context
const vm=require("node:vm"),fs=require("node:fs");
const [,,task,file]=process.argv; const T=require("./tests.cjs")[task]; const src=fs.readFileSync(file,"utf8");
let pass=0,first="",fns=null;
try{ const ctx=vm.createContext({console:{log(){},error(){},warn(){}}},{codeGeneration:{strings:false,wasm:false}});
  fns=vm.runInContext(src+`\n;({${T.names.map(n=>`${n}:typeof ${n}==="undefined"?undefined:${n}`).join(",")}})`,ctx,{timeout:4000});
}catch(e){first="load: "+e.message}
const n=T.t(fns||Object.fromEntries(T.names.map(x=>[x,class{}])));
if(fns) n.forEach((f,i)=>{const t=Date.now();try{f();if(Date.now()-t>1500)throw new Error("slow");pass++}catch(e){first=first||`test ${i+1}: ${String(e&&e.message).slice(0,160)}`}});
process.stdout.write(JSON.stringify({pass,total:n.length,first}));
