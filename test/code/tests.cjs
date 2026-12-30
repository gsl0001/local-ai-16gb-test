// name -> (load) => list of test functions. load(names) evaluates the answer and gives its functions.
const assert=require("node:assert");
const eq=(a,b)=>assert.deepStrictEqual(JSON.parse(JSON.stringify(a===undefined?"__u":a)),b===undefined?"__u":b);
const near=(a,b)=>assert(typeof a==="number"&&Math.abs(a-b)<1e-9,`${a} != ${b}`);
const bad=f=>{let ok=false;try{f()}catch(e){ok=!(e instanceof RangeError&&/stack/.test(e.message))}assert(ok,"should throw")};
module.exports={
C1:{names:["freeSlots"],t:({freeSlots:f})=>[
 ()=>eq(f([[540,600],[60,120]],0,1000,30),[[0,60],[120,540],[600,1000]]),
 ()=>eq(f([[100,400],[150,200]],0,500,10),[[0,100],[400,500]]),
 ()=>eq(f([[100,200],[230,300]],100,300,30),[[200,230]]),
 ()=>eq(f([[0,50],[900,1100]],100,1000,10),[[100,900]]),
 ()=>eq(f([[1200,1300]],100,1000,10),[[100,1000]]),
 ()=>eq(f([[0,2000]],100,1000,0),[]),
 ()=>eq(f([[100,200],[200,300]],100,300,0),[]),
 ()=>{const b=[[500,600],[90,100]];f(b,0,700,1);eq(b,[[500,600],[90,100]])},
 ()=>eq(f([],10,20,10),[[10,20]]),
 ()=>eq(f([[1200,1300],[50,60]],0,1000,10),[[0,50],[60,1000]])]},
C2:{names:["calc"],t:({calc:c})=>[
 ()=>near(c("2^3^2"),512),()=>near(c("-2^2"),-4),()=>near(c("2^-1"),.5),()=>near(c(" 1 + 2*3 - 4/8 "),6.5),()=>near(c("--3+-+2"),1),
 ()=>near(c("max(1, min(5,3)*2, -7)"),6),()=>near(c("(1+2)*.5"),1.5),()=>near(c("2*-3"),-6),()=>near(c("2^-2^2"),1/16),()=>near(c("10-4-3"),3),()=>near(c("min(4)"),4),()=>near(c("-(2)^2*3"),-12),
 ()=>["","  ","1+","(1","1)","1 2","1..2","foo(1)","min()","min(1,)","max","MIN(1)","1,2","*3","2**3","1 . 5","()"].forEach(x=>bad(()=>c(x))),
 ()=>bad(()=>c("1/0")),()=>bad(()=>c("5/(2-2)"))]},
C3:{names:["TtlCache"],t:({TtlCache:T})=>{const mk=(m)=>{const k={t:0};k.c=new T(m,()=>k.t);return k};return[
 ()=>{const k=mk(2);k.c.set("a",1,10);k.c.set("b",2,10);k.c.get("a");k.c.set("c",3,10);eq(k.c.keys(),["a","c"]);eq(k.c.get("b"),undefined)},
 ()=>{const k=mk(2);k.c.set("a",1,10);k.t=9;eq(k.c.get("a"),1);k.t=10;eq(k.c.get("a"),undefined);eq(k.c.has("a"),false);eq(k.c.size(),0)},
 ()=>{const k=mk(2);k.c.set("a",1,100);k.c.set("b",2,5);k.c.get("a");k.c.get("b");k.t=6;k.c.set("c",3,100);eq(k.c.keys(),["a","c"])},
 ()=>{const k=mk(2);k.c.set("a",1,100);k.c.set("b",2,100);k.c.set("a",9,5);eq(k.c.keys(),["b","a"]);eq(k.c.size(),2);k.t=5;eq(k.c.keys(),["b"])},
 ()=>{const k=mk(2);k.c.set("a",undefined,10);k.c.set("b",1,10);eq(k.c.has("a"),true);k.c.get("a");k.c.set("c",1,10);eq(k.c.has("a"),true);eq(k.c.has("b"),false)},
 ()=>{const k=mk(2);k.c.set("a",1,10);k.c.set("b",1,10);k.c.has("a");k.c.set("c",1,10);eq(k.c.has("a"),false)},
 ()=>{const k=mk(3);const o={};k.c.set(1,"n",10);k.c.set("1","s",10);k.c.set(o,"o",10);eq(k.c.get(1),"n");eq(k.c.get("1"),"s");eq(k.c.get(o),"o");eq(k.c.get({}),undefined)},
 ()=>{const k=mk(1);k.c.set("a",1,3);k.t=3;k.c.set("a",2,3);eq(k.c.get("a"),2);k.t=5;eq(k.c.size(),1);k.t=6;eq(k.c.size(),0)},
 ()=>{const k=mk(3);k.c.set("a",1,2);k.c.set("b",1,50);k.c.set("c",1,2);k.t=3;eq(k.c.size(),1);k.c.set("d",1,50);k.c.set("e",1,50);eq(k.c.keys(),["b","d","e"])}]}},
C4:{names:["sheet"],t:({sheet:s})=>[
 ()=>eq(s({A1:5,B1:"=A1*2+SUM(A1:A3)",C1:"hello"}),{A1:5,B1:15,C1:"hello"}),
 ()=>eq(s({A1:"=B1",B1:"=C1+1",C1:"=2*(3-1)"}),{A1:5,B1:5,C1:4}),
 ()=>eq(s({A1:"=B1",B1:"=A1",C1:"=A1+1",D1:7}),{A1:"#CYCLE",B1:"#CYCLE",C1:"#CYCLE",D1:7}),
 ()=>eq(s({A1:"=1/0",B1:"=A1+1",C1:"=SUM(A1:B1)"}),{A1:"#DIV",B1:"#DIV",C1:"#DIV"}),
 ()=>eq(s({A1:"x",B1:"=A1",C1:"=A1+1",D1:"=-A1",E1:"=B1*2"}),{A1:"x",B1:"x",C1:"#VALUE",D1:"#VALUE",E1:"#VALUE"}),
 ()=>eq(s({A1:1,A2:"t",B1:2,B2:3,C9:"=SUM(B2:A1)",C8:"=SUM( A2 : A2 )"}),{A1:1,A2:"t",B1:2,B2:3,C9:6,C8:0}),
 ()=>eq(s({A1:"x",B1:"=A1+1/0",B2:"=1/0+A1",C1:"=C1",B3:"=1/0+C1",B4:"=C1+A1"}),{A1:"x",B1:"#DIV",B2:"#DIV",C1:"#CYCLE",B3:"#CYCLE",B4:"#CYCLE"}),
 ()=>eq(s({A1:"= - ( 2 + 3 ) * 2",A2:"=10-3-2",A3:"=8/2/2",A4:"=2--3"}),{A1:-10,A2:5,A3:2,A4:5}),
 ()=>eq(s({A1:"=SUM(A1:A3)",A2:1}),{A1:"#CYCLE",A2:1}),
 ()=>eq(s({A1:"=Z99+1",A10:4,B1:"=A10*2"}),{A1:1,A10:4,B1:8}),
 ()=>{const c={A1:"=1+1"};s(c);eq(c,{A1:"=1+1"})}]},
C5:{names:["nextRun"],t:({nextRun:n})=>[
 ()=>eq(n("*/20 * * * *","2026-03-01T10:15:30Z"),"2026-03-01T10:20:00Z"),
 ()=>eq(n("15 10 * * *","2026-03-01T10:15:00Z"),"2026-03-02T10:15:00Z"),
 ()=>eq(n("0 0 29 2 *","2026-03-01T00:00:00Z"),"2028-02-29T00:00:00Z"),
 ()=>eq(n("0 0 30 2 *","2026-03-01T00:00:00Z"),null),
 ()=>eq(n("0 9 13 * 5","2026-03-01T00:00:00Z"),"2026-03-06T09:00:00Z"),
 ()=>eq(n("0 9 * * 7","2026-03-02T00:00:00Z"),"2026-03-08T09:00:00Z"),
 ()=>eq(n("5-59/20 22-23 31 12 *","2026-12-31T23:45:00Z"),"2027-12-31T22:05:00Z"),
 ()=>eq(n("0,30 8-10 1 1,7 *","2026-01-01T10:30:00Z"),"2026-07-01T08:00:00Z"),
 ()=>eq(n("0 12 */10 * *","2026-01-21T12:00:00Z"),"2026-01-31T12:00:00Z"),
 ()=>eq(n("0 0 1 * 1-3/2","2026-08-01T00:00:00Z"),"2026-08-03T00:00:00Z"),
 ()=>eq(n("59 23 * * 5-7","2026-12-27T23:58:59Z"),"2026-12-27T23:59:00Z"),
 ()=>eq(n("0 0 */2 * 1","2026-02-28T00:00:00Z"),"2026-03-01T00:00:00Z")]},
XC1:{names:["parseCsv"],t:({parseCsv:p})=>[
 ()=>eq(p("a,b\nc,d\n"),[["a","b"],["c","d"]]),()=>eq(p(""),[]),()=>eq(p("a,,\r\n"),[["a","",""]]),()=>eq(p('"a,1","b\r\nx","c""d"'),[["a,1","b\r\nx",'c"d']]),
 ()=>eq(p('a"b, c '),[['a"b'," c "]]),()=>eq(p("a\n\nb"),[["a"],[""],["b"]]),()=>eq(p('""\n"",'),[[""],["",""]]),()=>eq(p("\n"),[[""]]),
 ()=>bad(()=>p('"a')),()=>bad(()=>p('"a"b')),()=>bad(()=>p('"a" ,b')),()=>eq(p(' "a"'),[[' "a"']])]},
XC2:{names:["shortest"],t:({shortest:f})=>[
 ()=>eq(f([["a","b",5],["a","c",1],["c","b",1]],"a","b"),2),()=>eq(f([["b","a",3]],"a","b"),3),()=>eq(f([],"a","a"),0),()=>eq(f([],"a","b"),null),()=>eq(f([["a","b",1]],"a","z"),null),
 ()=>eq(f([["a","b",10],["a","c",1],["c","d",1],["d","b",1],["b","e",1]],"a","e"),4),()=>eq(f([["a","b",0],["b","c",0],["a","c",4]],"a","c"),0),
 ()=>eq(f([["constructor","toString",2],["toString","__proto__",3]],"constructor","__proto__"),5),()=>eq(f([["a","b",.5],["a","b",.25]],"a","b"),.25),
 ()=>eq(f([["a","b",4],["a","c",1],["c","b",1],["b","d",1],["a","d",9]],"a","d"),3)]},
XC3:{names:["wrap"],t:({wrap:w})=>[
 ()=>eq(w("the quick  brown fox",9),["the quick","brown fox"]),()=>eq(w("",5),[""]),()=>eq(w("a\n\n  \nb",5),["a","","","b"]),()=>eq(w("ab abcdefghij",5),["ab ab","cdefg","hij"]),
 ()=>eq(w("abcd efghijk",5),["abcd","efghi","jk"]),()=>eq(w("a well-known fact",7),["a well-","known","fact"]),()=>eq(w("abcde well-known",7),["abcde","well-","known"]),
 ()=>eq(w("x mother-in-law y",12),["x mother-in-","law y"]),()=>eq(w("  lead trail  ",20),["lead trail"]),()=>eq(w("abc",1),["a","b","c"]),()=>eq(w("one two",3),["one","two"])]}
};
