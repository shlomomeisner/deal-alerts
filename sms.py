#!/usr/bin/env python3
import base64,hashlib,json,os,time,urllib.parse,urllib.request
ROOT=os.path.dirname(os.path.abspath(__file__))
OUTBOX=os.path.join(ROOT,'outbox.json')
PAGE='https://shlomomeisner.github.io/deal-alerts/'
DIGEST_EVERY=3600
def configured():return all(os.environ.get(A)for A in('TWILIO_SID','TWILIO_TOKEN','TWILIO_FROM'))
def send_sms(to,body):
	A,C,D=os.environ['TWILIO_SID'],os.environ['TWILIO_TOKEN'],os.environ['TWILIO_FROM'];E=urllib.parse.urlencode({'To':to,'From':D,'Body':body[:600]}).encode();B=urllib.request.Request(f"https://api.twilio.com/2010-04-01/Accounts/{A}/Messages.json",data=E);B.add_header('Authorization','Basic '+base64.b64encode(f"{A}:{C}".encode()).decode())
	with urllib.request.urlopen(B,timeout=20)as F:F.read()
def _mgf1(seed,length):
	B=length;A,C=b'',0
	while len(A)<B:A+=hashlib.sha256(seed+C.to_bytes(4,'big')).digest();C+=1
	return A[:B]
def decrypt(blob_b64):
	C=json.loads(os.environ['ALERT_KEY']);D,H=int(C['n']),int(C['d']);E=(D.bit_length()+7)//8;I=int.from_bytes(base64.b64decode(blob_b64),'big');B=pow(I,H,D).to_bytes(E,'big');A=32;J=bytes(A^B for(A,B)in zip(B[1:1+A],_mgf1(B[1+A:],A)));F=bytes(A^B for(A,B)in zip(B[1+A:],_mgf1(J,E-A-1)))
	if B[0]!=0 or F[:A]!=hashlib.sha256(b'').digest():raise ValueError('bad ciphertext')
	G=F[A:].lstrip(b'\x00')
	if not G.startswith(b'\x01'):raise ValueError('bad padding')
	return G[1:].decode()
def queue(items):A=_load();A['items']=(A['items']+items)[-50:];_save(A)
def _load():
	try:return json.load(open(OUTBOX,encoding='utf-8'))
	except(FileNotFoundError,json.JSONDecodeError):return{'last_sent':0,'items':[]}
def _save(box):
	with open(OUTBOX,'w',encoding='utf-8')as A:json.dump(box,A,indent=1,ensure_ascii=False)
def flush():
	D=os.environ.get('OWNER_PHONE','').strip();A=_load()
	if not A['items']or not D or not configured():return
	C=[A for A in A['items']if A.get('urgent')or A.get('now')]
	if not C and time.time()-A.get('last_sent',0)<DIGEST_EVERY:return
	B=(C or A['items'])[:3]
	if C:B=[A for A in B if A.get('now')]or B
	E=('✈️🌴 Flight deal: 'if all(A.get('now')for A in B)else'🚨 Price error: ')if C else f"🔥 {len(A["items"])} new steals: ";F=[f"• {A["title"][:90]}"+(f"\n{A["url"]}"if len(B)==1 else'')for A in B];G=E+'\n'+'\n'.join(F)+f"\nAll deals: {PAGE}"
	try:
		send_sms(D,G)
		if C:A['items']=[A for A in A['items']if A not in B]
		else:A={'last_sent':time.time(),'items':[]}
		_save(A);print('sms digest sent')
	except Exception as H:print('WARN sms',H)
if __name__=='__main__':flush()