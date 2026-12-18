#!/usr/bin/env python3
import hashlib,json,os,re,time,urllib.parse,urllib.request
ROOT=os.path.dirname(os.path.abspath(__file__))
SUBS=os.path.join(ROOT,'push.json')
FILES=[os.path.join(ROOT,'deals.json'),os.path.join(ROOT,'hunted.json')]
TOPIC=os.environ.get('PUSH_TOPIC','steal-watch-push-9b3e51d7a2')
SERVER=os.environ.get('NTFY_SERVER','https://ntfy.sh').strip()or'https://ntfy.sh'
INBOX_URL=os.environ.get('INBOX_URL','https://script.google.com/macros/s/AKfycbwdKBcjZLMCnlB-AOLTmEKTGrnNBE4G2Wcn-SZieJ4d115d1830F2o9hrOmc29h9UtQ/exec')
def inbox_pull(box,state):
	B=state;A=box;E=os.environ.get('STATSPASS','').strip()
	if not(INBOX_URL and E):return[]
	I=int(B.get('inbox_since')or 0)
	try:J=urllib.parse.urlencode({'k':E,'since':I});K=urllib.request.Request(f"{INBOX_URL}?{J}",headers={'User-Agent':'deal-alerts/1.0'});C=json.loads(urllib.request.urlopen(K,timeout=25).read().decode('utf-8','ignore'))
	except Exception as L:print(f"WARN inbox ({A}):",str(L)[:80]);return[]
	if not isinstance(C,dict)or'notes'not in C:print(f"WARN inbox ({A}): not unlocked (READKEY must match STATSPASS)");return[]
	F=[]
	for G in C['notes']:
		H=int(G.get('time')or 0);B['inbox_since']=max(int(B.get('inbox_since')or 0),H)
		try:D=json.loads(G.get('note')or'{}')
		except ValueError:continue
		if isinstance(D,dict)and D.pop('box',None)==A:F.append((H/1000,D))
	return F
PAGE='https://shlomomeisner.github.io/deal-alerts/'
CONTACT=os.environ.get('VAPID_SUB',PAGE)
DIGEST_EVERY=10800
MAX_SUBS=500
MAX_PER_SCAN=4
SYN=[['cologne','fragrance','perfume','parfum','edt','edp','toilette','eau','elixir','scent'],['sneakers','sneaker','trainers','trainer','shoes','shoe','runners'],['loafers','loafer','moccasin','moccasins','drivers'],['sunglasses','sunglass','shades','eyewear'],['watch','watches','timepiece','chronograph'],['bag','bags','handbag','purse','tote','crossbody'],['headphones','earbuds','buds','earphones'],['jacket','coat','parka','puffer','outerwear'],['hoodie','sweatshirt'],['boots','boot'],['belt','belts'],['wallet','cardholder']]
STOP={'the','and','for','with','new'}
def load(path,default):
	try:
		with open(path,encoding='utf-8')as A:return json.load(A)
	except(FileNotFoundError,json.JSONDecodeError):return default
def now_iso(t=None):return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t if t is not None else time.time()))
def words(q):return[A for A in re.split('[^a-z0-9]+',str(q).lower())if len(A)>1 and A not in STOP]
def alts(w):
	for A in SYN:
		if w in A or w.rstrip('s')in A:return A
	return[w]
def hits(title,q):B=' '+re.sub('[^a-z0-9]+',' ',title.lower())+' ';A=words(q);return bool(A)and all(any(A in B if len(A)>3 else f" {A} "in B for A in alts(A))for A in A)
def pull(state):
	A=state;C=A.get('since')or'all'
	try:F=urllib.request.Request(f"{SERVER.rstrip("/")}/{TOPIC}/json?poll=1&since={C}",headers={'User-Agent':'deal-alerts/1.0'});D=urllib.request.urlopen(F,timeout=20).read().decode('utf-8','ignore')
	except Exception as G:print('WARN push topic:',G);D=''
	E=[A for(B,A)in inbox_pull('push',A)]
	for H in D.splitlines():
		try:
			B=json.loads(H)
			if B.get('event')=='message':A['since']=B.get('id',C);E.append(json.loads(B.get('message','')))
		except(ValueError,TypeError):continue
	return E
def clean_sub(s):
	if not isinstance(s,dict):return
	A,B=str(s.get('endpoint','')),s.get('keys')or{}
	if not re.match('^https://[A-Za-z0-9.-]+(:\\d+)?/\\S{10,900}$',A):return
	C,D=str(B.get('p256dh','')),str(B.get('auth',''))
	if not re.match('^[A-Za-z0-9_-]{80,100}=*$',C)or not re.match('^[A-Za-z0-9_-]{16,30}=*$',D):return
	return{'endpoint':A,'keys':{'p256dh':C,'auth':D}}
def clean_watches(ws):
	C=[]
	for A in(ws if isinstance(ws,list)else[])[:30]:
		if not isinstance(A,dict):continue
		D=re.sub('\\s+',' ',str(A.get('q',''))).strip()[:60]
		try:B=float(A['max'])if A.get('max')not in(None,'')else None
		except(TypeError,ValueError):B=None
		if words(D):C.append({'q':D,'max':B if B and 0<B<100000 else None})
	return C
def apply(subs,msgs):
	A=subs
	for B in msgs:
		if not isinstance(B,dict):continue
		E=clean_sub(B.get('sub'))
		if not E:continue
		C=hashlib.sha256(E['endpoint'].encode()).hexdigest()[:20]
		if B.get('action')=='off':A.pop(C,None);continue
		if C not in A and len(A)>=MAX_SUBS:continue
		D=A.get(C,{});A[C]={'sub':E,'watches':clean_watches(B.get('watches')),'hot':bool(B.get('hot',True)),'since':D.get('since')or now_iso(),'seen':D.get('seen',[]),'digest_at':D.get('digest_at',0),'fails':0,'updated':now_iso()}
		if not D:A[C]['welcome']=True;print('new phone signed up for alerts')
def price(d):
	try:return float(d.get('price'))
	except(TypeError,ValueError):return
def pct(d):
	try:
		if d.get('pct'):return float(d['pct'])
		A,B=price(d),float(d.get('was')or 0);return round((1-A/B)*100)if A and B>A else 0
	except(TypeError,ValueError,ZeroDivisionError):return 0
def link(d):return d.get('url')if d.get('url')and d.get('exact')is not False else PAGE
def pick(s,deals):
	H,I=set(s.get('seen',[])),s.get('since','');C=[A for A in deals if A.get('id')not in H and str(A.get('found_at',''))>=I and not A.get('muted')and not A.get('store_off')];A=[]
	for D in C:
		for B in s.get('watches',[]):
			F=price(D)
			if hits(str(D.get('title','')),B['q'])and(not B['max']or F is not None and F<=B['max']):A.append(('watch',D,B));break
	if s.get('hot'):
		E={B['id']for(A,B,A)in A};A+=[('urgent',A,None)for A in C if A.get('urgent')and A['id']not in E]
		if time.time()-s.get('digest_at',0)>=DIGEST_EVERY:
			E={B['id']for(A,B,A)in A};G=sorted((A for A in C if A['id']not in E and(A.get('hot')or pct(A)>=50)and A.get('category')in('fashion','watches','fragrance','tech','flights','amazon')),key=pct,reverse=True)
			if G:A.append(('digest',G[:3],None))
	return A[:MAX_PER_SCAN]
def message(kind,d,w):
	if kind=='digest':C=f"🔥 {len(d)} new steal{"s"if len(d)>1 else""}";D='\n'.join(f"• {A.get("title","")[:70]}"for A in d);return{'title':C,'body':D,'url':PAGE,'tag':'digest'}
	A=price(d);B=str(d.get('title',''))[:110]
	if kind=='watch':E=f"🎯 On sale: {w["q"]}"+(f" · ${A:g}"if A else'');return{'title':E,'body':B,'url':link(d),'tag':'w'+d['id']}
	return{'title':'🚨 Price error'+(f" · ${A:g}"if A else''),'body':B,'url':link(d),'tag':'u'+d['id']}
def main():
	D=load(SUBS,{});B=D.setdefault('subs',{});apply(B,pull(D));H=os.environ.get('VAPID_PRIVATE_KEY','').strip()
	try:from pywebpush import webpush as I,WebPushException as Q
	except ImportError:I=None
	if not H or I is None:print(f"push: {len(B)} phones signed up; sending off ({"no VAPID_PRIVATE_KEY secret"if not H else"pywebpush not installed"})");D['ready']=False
	else:
		D['ready']=True;E=[]
		for J in FILES:L=load(J,[]);E+=L if isinstance(L,list)else[]
		M={}
		for C in E:
			if C.get('id'):M.setdefault(C['id'],C)
		E=sorted(M.values(),key=lambda d:str(d.get('found_at','')),reverse=True)[:800];N=0
		for(F,A)in list(B.items()):
			O=[('welcome',None,None)]if A.pop('welcome',False)else[];O+=pick(A,E)
			for(K,C,R)in O:
				S={'title':'🔔 Steal Watch alerts are on','body':"You'll get your watches here the moment they go on sale, plus price errors and the best steals.",'url':PAGE,'tag':'hello'}if K=='welcome'else message(K,C,R)
				try:I(subscription_info=A['sub'],data=json.dumps(S),vapid_private_key=H,vapid_claims={'sub':CONTACT},ttl=21600,timeout=15);N+=1;A['fails']=0
				except Q as G:
					P=getattr(getattr(G,'response',None),'status_code',0)
					if P in(404,410):B.pop(F,None);break
					A['fails']=A.get('fails',0)+1;print('WARN push',P,str(G)[:120]);continue
				except Exception as G:A['fails']=A.get('fails',0)+1;print('WARN push',str(G)[:120]);continue
				if K=='digest':A['digest_at']=time.time();A['seen']=(A.get('seen',[])+[A['id']for A in C])[-600:]
				elif C is not None:A['seen']=(A.get('seen',[])+[C['id']])[-600:]
			if F in B and B[F].get('fails',0)>=20:B.pop(F,None)
		print(f"push: {len(B)} phones, {N} notifications sent")
	with open(SUBS,'w',encoding='utf-8')as J:json.dump(D,J,indent=1,ensure_ascii=False)
if __name__=='__main__':main()