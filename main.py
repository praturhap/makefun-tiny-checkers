R=range
ST=[[],[],[]];J=[[],[],[]]
for k in R(3):
 for r in R(8):
  for c in R(4):
   f=2*c+r%2;a=[];j=[]
   for dr in(1,-1):
    if k>1 or dr==(1,-1)[k]:
     for df in(1,-1):
      x=r+dr;y=f+df;u=x+dr;w=y+df
      if 0<=x<8>y>=0:
       n=x*4+y//2;a.append((1<<n,n))
       if 0<=u<8>w>=0:j.append((1<<n,1<<u*4+w//2,u*4+w//2))
   ST[k].append(a);J[k].append(j)
CR=(0xF0000000,15)
M=((0xFFFFF000,0xFFF00000),(0xFFFFF,0xFFF),(6,0x60000000))
CE=0x666600
def jm(q,k,P,O,K,s,pa,out):
 f=0
 for ob,db,d in J[k][q]:
  if O&ob and not(P|O)&db:
   f=1
   if k<2 and db&CR[s]:out.append((P|db,O^ob,K&~ob|db,pa+(d,)))
   else:jm(d,k,P,O^ob,K&~ob,s,pa+(d,),out)
 if not f and len(pa)>1:out.append((P|1<<q,O,K|(1<<q)*(k>1),pa))
def gen(P,O,K,s):
 out=[];m=P
 while m:
  b=m&-m;m^=b;q=b.bit_length()-1
  jm(q,2 if K&b else s,P^b,O,K&~b,s,(q,),out)
 if out:return out,1
 occ=P|O;m=P
 while m:
  b=m&-m;m^=b;q=b.bit_length()-1;k=2 if K&b else s
  for db,d in ST[k][q]:
   if not occ&db:out.append((P^b|db,O,K&~b|(db if k>1 or db&CR[s] else 0),(q,d)))
 return out,0
RC=[(q//4,2*(q%4)+q//4%2) for q in R(32)]
def ev(P,O,K,s):
 v=0
 for p,t,z in(P,s,1),(O,s^1,-1):
  k=p&K;m=p^k
  v+=z*(100*m.bit_count()+155*k.bit_count()+6*((m&M[t][0]).bit_count()+(m&M[t][1]).bit_count())+9*(m&CE).bit_count()+9*(m&M[2][t]).bit_count()+3*(k&CE).bit_count())
 if (P|O).bit_count()<9 and abs(v)>50:
  d=0
  for p in R(32):
   if P>>p&1:
    for o in R(32):
     if O>>o&1:d+=abs(RC[p][0]-RC[o][0])+abs(RC[p][1]-RC[o][1])
  v-=(2 if v>0 else -2)*d
 return v
N=0;LIM=0;T={}
class X(Exception):0
def sr(P,O,K,s,d,a,b,pl):
 global N
 N+=1
 if N>LIM:raise X
 mv,c=gen(P,O,K,s)
 if not mv:return pl-9999
 if d<=0 and not c:return ev(P,O,K,s)
 e=T.get((P,O,K,s));bm=0
 if e:
  bm=e[3]
  if e[0]>=d>0:
   if e[1]==0 or e[1]==1 and e[2]>=b or e[1]==2 and e[2]<=a:return e[2]
  mv.sort(key=lambda m:m[3]!=bm)
 a0=a;v=-99999;bm=0
 for i,m in enumerate(mv):
  x=-sr(m[1],m[0],m[2],s^1,d-1,-a-1 if i else -b,-a,pl+1)
  if i and a<x<b:x=-sr(m[1],m[0],m[2],s^1,d-1,-b,-a,pl+1)
  if x>v:v=x;bm=m[3]
  if v>a:a=v
  if a>=b:break
 T[P,O,K,s]=(d,1 if v>=b else 0 if v>a0 else 2,v,bm)
 return v
def pick(P,O,K,s,lim):
 global N,LIM
 N=0;LIM=lim;mv,c=gen(P,O,K,s)
 if len(mv)<2:return mv[0][3]
 if len(T)>300000:T.clear()
 best=mv[0][3]
 for d in R(1,40):
  try:
   v=sr(P,O,K,s,d,-99999,99999,0)
  except X:break
  best=T[P,O,K,s][3]
  if abs(v)>9000:break
 return best
import json,os,sys,urllib.request as U
E=os.environ["MAKEFUN_ENV_URL"]
def post(p,b):return json.load(U.urlopen(U.Request(E+p,json.dumps(b).encode(),{"content-type":"application/json"})))
def nm(q):return"abcdefgh"[2*(q%4)+q//4%2]+str(q//4+1)
import time
TT=0
while 1:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  p,t,_=g["position"].split();B=W=K=0
  for i,c in enumerate(p):
   if c!=".":
    if c in"bB":B|=1<<i
    else:W|=1<<i
    if c in"BW":K|=1<<i
  s=t=="w"
  m="".join(nm(q) for q in pick(*((W,B) if s else (B,W)),K,int(s),6000))
  if m not in g["legal_moves"]:m=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":m})
