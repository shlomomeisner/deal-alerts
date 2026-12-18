#!/usr/bin/env python3
import base64,hashlib,json,os,time,urllib.parse,urllib.request
ROOT=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(ROOT,'stats.enc')
PASS=(os.environ.get('STATSPASS')or os.environ.get('STATS_PASS')or'').strip()
TOPIC=os.environ.get('STATS_TOPIC','steal-watch-stats-69459953de')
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
KEEP_DAYS=90
def _key(salt):return hashlib.pbkdf2_hmac('sha256',PASS.encode(),salt,200000,32)
def lock(obj):from cryptography.hazmat.primitives.ciphers.aead import AESGCM as D;B,C=os.urandom(16),os.urandom(12);E=D(_key(B)).encrypt(C,json.dumps(obj,ensure_ascii=False).encode(),None);A=lambda x:base64.b64encode(x).decode();return{'v':1,'salt':A(B),'iv':A(C),'ct':A(E)}
def unlock(box):from cryptography.hazmat.primitives.ciphers.aead import AESGCM as B;A=lambda k:base64.b64decode(box[k]);return json.loads(B(_key(A('salt'))).decrypt(A('iv'),A('ct'),None))
def main():
	if not PASS:print('stats: no STATSPASS secret yet, skipping (nothing is saved unlocked)');return
	try:A=unlock(json.load(open(OUT,encoding='utf-8')))
	except FileNotFoundError:A={}
	except Exception as G:print("stats: can't open saved stats (passcode changed?), starting fresh",str(G)[:60]);A={}
	A.setdefault('days',{});A.setdefault('people',{});A.setdefault('taps',{});P=A.get('since')or'12h';Q=f"{SERVER.rstrip("/")}/{TOPIC}/json?poll=1&since={P}"
	try:
		with urllib.request.urlopen(urllib.request.Request(Q,headers={'User-Agent':'steal-watch'}),timeout=20)as R:J=R.read().decode('utf-8','ignore').splitlines()
	except Exception as G:print('stats: old drop box not reachable',str(G)[:80]);J=[]
	H=[]
	for S in J:
		try:E=json.loads(S)
		except ValueError:continue
		if E.get('event')!='message':continue
		A['since']=E.get('id')or A.get('since')
		try:H.append((E.get('time'),json.loads(E.get('message')or'{}')))
		except ValueError:continue
	H+=inbox_pull('stats',A);K=0
	for(T,B)in H:
		if not isinstance(B,dict):continue
		F=str(B.get('v')or'')[:24]
		if not F:continue
		I=time.strftime('%Y-%m-%d',time.localtime(T or time.time()));C=A['days'].setdefault(I,{'visits':0,'people':[],'clicks':0,'devices':{},'from':{}});D=A['people'].setdefault(F,{'first':I,'visits':0,'clicks':0});D['last']=I;D['device']=str(B.get('dev')or D.get('device')or'')[:20]
		if F not in C['people']:C['people'].append(F)
		if B.get('t')=='visit':C['visits']+=1;D['visits']+=1;L=D['device']or'other';C['devices'][L]=C['devices'].get(L,0)+1;M=str(B.get('ref')or'direct')[:40];C['from'][M]=C['from'].get(M,0)+1
		elif B.get('t')=='click':C['clicks']+=1;D['clicks']+=1;N=f"{str(B.get("store")or"")[:30]}|{str(B.get("label")or"")[:80]}";A['taps'][N]=A['taps'].get(N,0)+1
		K+=1
	U=time.strftime('%Y-%m-%d',time.localtime(time.time()-KEEP_DAYS*86400));A['days']={A:B for(A,B)in A['days'].items()if A>=U};A['taps']=dict(sorted(A['taps'].items(),key=lambda kv:-kv[1])[:200]);V=time.strftime('%Y-%m-%d');O=time.strftime('%Y-%m-%d',time.localtime(time.time()-518400));A['summary']={'updated':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'people_all_time':len(A['people']),'people_today':len(A['days'].get(V,{}).get('people',[])),'people_7d':len({C for(A,B)in A['days'].items()if A>=O for C in B['people']}),'returning':sum(1 for A in A['people'].values()if A.get('visits',0)>1),'clicks_7d':sum(B['clicks']for(A,B)in A['days'].items()if A>=O)};json.dump(lock(A),open(OUT,'w',encoding='utf-8'));print(f"stats: {K} new notes (counts are in the private stats page)")
if __name__=='__main__':main()