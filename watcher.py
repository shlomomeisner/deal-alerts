#!/usr/bin/env python3
import base64,hashlib,io,json,lzma,os,re,shutil,subprocess,sys,tarfile,tempfile
APP='sals'
SLOTS=['LOCK','SERPAPI_KEY']
STEPS=[['watcher.py',1500,True]]
SUB=''
PUBLIC=['deals.json','hunted.json','status.json','watches.json','tp.json','stats.enc','popular.json','deals.lite.json','deals.first.lite.json','hunted.lite.json','q00.json','q01.json','q02.json','q03.json','q04.json','q05.json','q06.json','q07.json','q08.json','q09.json','q10.json','q11.json','q12.json','q13.json','q14.json','q15.json','q16.json','q17.json','q18.json','q19.json','q20.json','q21.json','q22.json','q23.json','q24.json','q25.json','q26.json','q27.json','q28.json','q29.json','q30.json','q31.json','q32.json','q33.json','q34.json','q35.json','q36.json','q37.json','q38.json','q39.json','q40.json','q41.json','q42.json','q43.json','q44.json','q45.json','q46.json','q47.json','q48.json','q49.json','q50.json','q51.json','q52.json','q53.json','q54.json','q55.json','q56.json','q57.json','q58.json','q59.json','q60.json','q61.json','q62.json','q63.json']
INONLY=['removed.json','hand.json']
PRIVATE=['seen.json','stores.json','taste.json','push.json','outbox.json','costco_index.json','sources.json']
HERE=os.path.dirname(os.path.abspath(__file__))
def x():from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey as A,X25519PublicKey as B;from cryptography.hazmat.primitives.ciphers.aead import AESGCM as C;return A,B,C
def keys():
	A,B=os.path.join(os.environ.get('RUNNER_TEMP')or tempfile.gettempdir(),'.k'),[]
	if os.path.exists(A):return[(A,x()[0].from_private_bytes(bytes.fromhex(B)))for(A,B)in json.load(open(A))]
	for C in SLOTS:
		D=(os.environ.get(C)or'').strip()
		if D:B.append((C,hashlib.scrypt(D.encode(),salt=f"lock:{APP}:{C}".encode(),n=2**20,r=8,p=1,maxmem=2**31-1,dklen=32).hex()))
	with open(os.open(A,os.O_WRONLY|os.O_CREAT,384),'w')as E:json.dump(B,E)
	return[(A,x()[0].from_private_bytes(bytes.fromhex(B)))for(A,B)in B]
def raw(pub):return pub.public_bytes_raw()
def mix(shared,a,b):return hashlib.blake2b(shared+a+b,digest_size=32,person=b'lock-v1').digest()
def seal(pub,data):D,E,F=x();A,B=D.generate(),os.urandom(12);C=raw(A.public_key());return C+B+F(mix(A.exchange(E.from_public_bytes(pub)),C,pub)).encrypt(B,lzma.compress(data),None)
def unseal(priv,box):A=box;F,C,D=x();B,E=A[:32],A[32:44];return lzma.decompress(D(mix(priv.exchange(C.from_public_bytes(B)),B,raw(priv.public_key()))).decrypt(E,A[44:],None))
def openbox(path):
	A=open(path,'rb').read()
	for(C,B)in keys():
		try:return unseal(B,A)
		except Exception:0
def pack(files):
	A=io.BytesIO()
	with tarfile.open(fileobj=A,mode='w')as D:
		for(E,B)in files.items():C=tarfile.TarInfo(E);C.size=len(B);D.addfile(C,io.BytesIO(B))
	return A.getvalue()
def unpack(data,to):
	with tarfile.open(fileobj=io.BytesIO(data))as A:A.extractall(to,filter='data')
def why(text):
	A=[]
	for B in re.split('Traceback \\(most recent call last\\):',text)[1:]:D=re.findall('File "[^"]*?([\\w-]+)\\.py", line (\\d+)',B);C=re.search('^([A-Za-z_][\\w.]*(?:Error|Exception|Exit|Interrupt|Expired))\\b',B,re.M);A.append(f"{C.group(1)if C else"error"} at {" < ".join(f"{A}:{B}"for(A,B)in D[::-1][:3])}")
	return'; '.join(dict.fromkeys(A))[:600]
def go(cmd,cwd,log,limit):
	A={A:B for(A,B)in os.environ.items()if A!='LOCK'};A.update(PYTHONDONTWRITEBYTECODE='1',LOCKED='1')
	try:return subprocess.run(cmd,cwd=cwd,env=A,stdout=log,stderr=subprocess.STDOUT,timeout=limit).returncode
	except subprocess.TimeoutExpired:return'too slow'
def run(data,state):
	H=state;D=data
	if not keys():sys.exit('no key is set')
	I=openbox(os.path.join(HERE,'app.bin'))
	if I is None:sys.exit('the lock was made for another key: run the lock job, then publish again')
	B=tempfile.mkdtemp(prefix='w')
	try:
		unpack(I,B);C=os.path.join(B,SUB);os.makedirs(C,exist_ok=True);E,J=os.path.join(H,'state.bin'),os.path.exists(os.path.join(H,'state.bin'))
		if J:
			K=openbox(E)
			if K is None:print('saved memory was made with another key: starting it fresh')
			else:unpack(K,C)
		for A in PUBLIC+INONLY+([]if J else PRIVATE):
			if os.path.exists(os.path.join(D,A)):shutil.copy(os.path.join(D,A),os.path.join(C,A))
		L=False
		with open(os.path.join(B,'.log'),'w+',encoding='utf-8',errors='replace')as F:
			for(M,N,O)in STEPS:
				P=go([sys.executable,os.path.join(B,M),C],B,F,N);F.flush()
				if P:
					print('step',STEPS.index([M,N,O])+1,'stopped:',P)
					if O:L=True;break
			F.seek(0)
			if(R:=why(F.read())):print('problems:',R)
		Q=os.path.join(B,'health.txt')
		if os.path.exists(Q):print('health:',re.sub('[^\\w :,./%-]','',open(Q).read())[:600])
		if L:sys.exit('scan failed')
		for A in PUBLIC:
			G,S=(open(A,'rb').read()if os.path.exists(A)else None for A in(os.path.join(C,A),os.path.join(D,A)))
			if G is not None and G!=S:open(os.path.join(D,A),'wb').write(G)
		T={A:open(os.path.join(C,A),'rb').read()for A in PRIVATE if os.path.exists(os.path.join(C,A))}
		with open(E+'.new','wb')as A:A.write(seal(raw(keys()[0][1].public_key()),pack(T)))
		os.replace(E+'.new',E)
		for A in PRIVATE:
			if os.path.exists(os.path.join(D,A)):os.remove(os.path.join(D,A))
		print('scan ok')
	finally:shutil.rmtree(B,ignore_errors=True)
def key():
	A=[{'slot':A,'pub':base64.b64encode(raw(B.public_key())).decode()}for(A,B)in keys()]
	if not A:sys.exit('no key is set')
	json.dump({'v':1,'keys':A},open(os.path.join(HERE,'lock.json'),'w'),indent=1);print('keys ready:',len(A))
def check():
	B=openbox(os.path.join(HERE,'check.bin'))
	if B is None:sys.exit("can't open the test")
	A=tempfile.mkdtemp(prefix='w');unpack(B,A);os.makedirs(os.path.join(A,'out'),exist_ok=True)
	with open(os.path.join(A,'out','log.txt'),'w')as E:print('test finished:',go([sys.executable,os.path.join(A,'main.py')],A,E,780))
	C={}
	for(F,I,G)in os.walk(os.path.join(A,'out')):
		for H in G:D=os.path.join(F,H);C[os.path.relpath(D,os.path.join(A,'out'))]=open(D,'rb').read()
	open(os.path.join(HERE,'out.bin'),'wb').write(seal(open(os.path.join(A,'reply.pub'),'rb').read(),pack(C)))
if __name__=='__main__':m=sys.argv[1]if len(sys.argv)>1 else'run';{'key':key,'check':check}[m]()if m!='run'else run(sys.argv[2],sys.argv[3])