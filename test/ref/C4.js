function sheet(cells){const val={},deps={},toks={};const names=Object.keys(cells);
const tk=s=>s.replace(/\s+/g,"").match(/SUM|[A-Z]\d+|\d+\.?\d*|\.\d+|[-+*/():]/g);
const rect=(a,b)=>{const o=[];const [c1,c2]=[a.charCodeAt(0),b.charCodeAt(0)].sort((x,y)=>x-y),[r1,r2]=[+a.slice(1),+b.slice(1)].sort((x,y)=>x-y);for(let r=r1;r<=r2;r++)for(let c=c1;c<=c2;c++)o.push(String.fromCharCode(c)+r);return o};
for(const n of names){const v=cells[n];if(typeof v==="string"&&v[0]==="="){const t=toks[n]=tk(v.slice(1));deps[n]=[];for(let i=0;i<t.length;i++){if(t[i]==="SUM"){deps[n].push(...rect(t[i+2],t[i+4]));i+=5}else if(/^[A-Z]/.test(t[i]))deps[n].push(t[i])}}}
const st={},cyc={};const reach=(n)=>{const seen=new Set(),q=[...(deps[n]||[])];while(q.length){const x=q.pop();if(seen.has(x))continue;seen.add(x);q.push(...(deps[x]||[]))}return seen};
const inLoop=new Set(Object.keys(deps).filter(n=>reach(n).has(n)));for(const n of Object.keys(deps))if(inLoop.has(n)||[...reach(n)].some(x=>inLoop.has(x)))val[n]="#CYCLE";
const get=n=>{if(n in val)return val[n];if(!Object.hasOwn(cells,n))return 0;if(!toks[n])return val[n]=cells[n];return val[n]=ev(toks[n])};const err=x=>typeof x==="string"&&x[0]==="#";
const ev=t=>{let p=0;const op=(a,o,b)=>{if(err(a))return a;if(err(b))return b;if(typeof a==="string"||typeof b==="string")return "#VALUE";if(o==="/"&&b===0)return "#DIV";return o==="+"?a+b:o==="-"?a-b:o==="*"?a*b:a/b};
const E=()=>{let v=M();while(t[p]==="+"||t[p]==="-"){const o=t[p++];v=op(v,o,M())}return v},M=()=>{let v=U();while(t[p]==="*"||t[p]==="/"){const o=t[p++];v=op(v,o,U())}return v},U=()=>{if(t[p]==="-"){p++;return op(0,"-",U())}return A()},A=()=>{const x=t[p++];if(x==="("){const v=E();p++;return v}if(x==="SUM"){const l=rect(t[p+1],t[p+3]);p+=5;let s=0;for(const c of l){const v=get(c);if(err(v))return v;if(typeof v==="number")s+=v}return s}if(/^[A-Z]/.test(x))return get(x);return +x};return E()};
const out={};for(const n of names)out[n]=get(n);return out}
