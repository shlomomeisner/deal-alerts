#!/usr/bin/env python3
import json,math,os,re,time,urllib.parse,urllib.request
ROOT=os.path.dirname(os.path.abspath(__file__))
TASTE=os.path.join(ROOT,'taste.json')
CONFIG=os.path.join(ROOT,'config.json')
FILES=[os.path.join(ROOT,'deals.json'),os.path.join(ROOT,'hunted.json')]
TOPIC=os.environ.get('TASTE_TOPIC','steal-watch-taste-4f9a1c27e3')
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
MUTE_AT=-2.
MIN_EVIDENCE=3
STOP=set('the and for with new from off sale deal deals free shipping only just one all now get your you men mens women womens size sizes pack set color colors black white more up to in on at of a an or by w'.split())
def load(path,default):
	try:
		with open(path,encoding='utf-8')as A:return json.load(A)
	except(FileNotFoundError,json.JSONDecodeError):return default
def _brands():A=load(CONFIG,{});B=A.get('luxury_brands',[])+A.get('fashion_brands',[])+A.get('watch_words',[]);return sorted({A.lower()for A in B if len(A)>2},key=len,reverse=True)
BRANDS=_brands()
def band(p):
	try:p=float(p)
	except(TypeError,ValueError):return
	for(A,B)in((50,'<50'),(150,'50-150'),(500,'150-500'),(1500,'500-1500')):
		if p<A:return B
	return'1500+'
def features(d):
	C=str(d.get('title')or d.get('t')or'').lower();A=[]
	for B in BRANDS:
		if re.search('(?<![a-z0-9])'+re.escape(B)+'(?![a-z0-9])',C):A.append(('brand:'+B,'brand'));break
	D=(d.get('store')or d.get('s')or'').strip().lower()
	if D:A.append(('store:'+D,'store'))
	E=d.get('category')or d.get('c')
	if E:A.append(('cat:'+E,'cat'))
	B=band(d.get('price')if d.get('price')is not None else d.get('p'))
	if B:A.append(('price:'+B,'price'))
	F={A for A in re.findall("[a-z][a-z0-9'-]{2,}",re.sub('\\$[\\d,.]+',' ',C))if A not in STOP};A+=[('w:'+A,'word')for A in sorted(F)[:25]];return A
def build(votes):
	A=votes;B={}
	for C in A.values():
		D=0 if C['v']>0 else 1
		for(E,G)in features(C):F=B.setdefault(E,[0,0]);F[D]+=1
	return{'weights':{B:round(math.log((A[0]+1)/(A[1]+1)),3)for(B,A)in B.items()},'counts':B,'hidden_keys':sorted({key(A)for A in A.values()if A['v']<0}),'votes':len(A),'keeps':sum(1 for A in A.values()if A['v']>0)}
def key(d):A=str(d.get('title')or d.get('t')or'').lower();return re.sub('[^a-z0-9]+',' ',re.sub('\\$[\\d,.]+.*$','',A)).strip()[:60]
def score(model,d):
	E=model;B,G=E.get('weights',{}),E.get('counts',{})
	if not B:return .0,False
	A,D,H=.0,[],0
	for(C,F)in features(d):
		if C not in B:continue
		H+=sum(G.get(C,[0,0]))
		if F=='word':D.append(B[C])
		elif F=='price':A+=.5*B[C]
		else:A+=B[C]
	if D:A+=sum(D)/len(D)*1.5
	A=max(-5.,min(5.,A));I=False;return round(A,2),I
def load_model():return load(TASTE,{}).get('model',{})
def pull(state):
	A=state;C=A.get('since')or'all';F=f"{SERVER.rstrip("/")}/{TOPIC}/json?poll=1&since={C}"
	try:G=urllib.request.Request(F,headers={'User-Agent':'deal-alerts/1.0'});D=urllib.request.urlopen(G,timeout=20).read().decode('utf-8','ignore')
	except Exception as H:print('WARN taste topic:',H);D=''
	E=[A for(B,A)in inbox_pull('taste',A)]
	for I in D.splitlines():
		try:
			B=json.loads(I)
			if B.get('event')=='message':A['since']=B.get('id',C);E.append(json.loads(B.get('message','')))
		except(ValueError,TypeError):continue
	return E
def apply(votes,taps):
	C=votes;D=0
	for A in taps:
		if not isinstance(A,dict)or A.get('a')not in('keep','unkeep','hide','unhide'):continue
		B=re.sub('[^A-Za-z0-9_-]','',str(A.get('id','')))[:64]
		if not B:continue
		if A['a']in('unkeep','unhide'):C.pop(B,None)
		else:C[B]={'v':1 if A['a']=='keep'else-1,'t':str(A.get('t',''))[:160],'s':str(A.get('s',''))[:40],'c':str(A.get('c',''))[:20],'p':A.get('p')if isinstance(A.get('p'),(int,float))else None,'at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
		D+=1
	return D
def main():
	B=load(TASTE,{});C=B.get('votes',{});I=apply(C,pull(B));D=build(C)if I or'model'not in B else B['model'];B.update(votes=C,model=D,updated=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()));J=0
	for K in FILES:
		E=load(K,None)
		if not isinstance(E,list):continue
		L=False
		for A in E:
			F,G=score(D,A)if D.get('weights')else(.0,False)
			if A.get('taste')!=F or bool(A.get('muted'))!=G:
				L=True
				if F:A['taste']=F
				else:A.pop('taste',None)
				if G:A['muted']=True
				else:A.pop('muted',None)
			J+=G
		if L:
			with open(K,'w',encoding='utf-8')as H:json.dump(E,H,indent=1,ensure_ascii=False)
	with open(TASTE,'w',encoding='utf-8')as H:json.dump(B,H,indent=1,ensure_ascii=False)
	print(f"taste: {I} new taps, {len(C)} total ({D.get("keeps",0)} kept), {J} deals muted")
if __name__=='__main__':main()