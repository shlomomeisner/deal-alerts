#!/usr/bin/env python3
import hashlib,json,os,re,time,urllib.parse,urllib.request
from watcher import fetch,parse_feed,trim_deals
import sms
ROOT=os.path.dirname(os.path.abspath(__file__))
WATCHES=os.path.join(ROOT,'watches.json')
DEALS=os.path.join(ROOT,'deals.json')
HUNTED=os.path.join(ROOT,'hunted.json')
WANTS_TOPIC=os.environ.get('WANTS_TOPIC','steal-watch-wants-c7e2a80833')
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
MAX_WATCHES=300
CHECKS_PER_SCAN=25
HEX64=re.compile('^[0-9a-f]{64}$')
STOP={'the','a','an','for','and','or','with','of','in','on','to','new','deal','sale'}
def load(path,default):
	try:
		with open(path,encoding='utf-8')as A:return json.load(A)
	except(FileNotFoundError,json.JSONDecodeError):return default
def now_iso():return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def words(q):return[A for A in re.findall("[a-z0-9]+(?:[-'][a-z0-9]+)?",q.lower())if A not in STOP]
SYN=[['cologne','fragrance','perfume','parfum','edt','edp','toilette','eau','elixir','scent'],['sneakers','sneaker','trainers','trainer','shoes','shoe','runners'],['loafers','loafer','moccasin','moccasins','drivers'],['sunglasses','sunglass','shades','eyewear'],['watch','watches','timepiece','chronograph'],['bag','bags','handbag','purse','tote','crossbody'],['headphones','earbuds','buds','earphones'],['jacket','coat','parka','puffer','outerwear'],['hoodie','sweatshirt'],['boots','boot'],['belt','belts'],['wallet','cardholder','card holder']]
GENERIC={B for A in SYN for B in A}|{'men','mens','women','womens','oz','ml','spray','pour','homme','femme','intense','size','pair','black','white','brown','blue'}
CAT_OF={'cologne':'fragrance','sunglasses':'fashion','sneakers':'fashion','loafers':'fashion','watch':'watches','bag':'fashion','headphones':'tech','jacket':'fashion','boots':'fashion'}
def alts(w):
	for A in SYN:
		if w in A or w.rstrip('s')in A:return A
	return[w]
def matches(title,q):B=' '+re.sub('[^a-z0-9]+',' ',title.lower())+' ';return all(any(f" {A} "in B or len(A)>4 and A in B for A in alts(A))for A in words(q))
def core(q):return' '.join(A for A in words(q)if A not in GENERIC)
def kind(q):
	for B in words(q):
		A=alts(B)
		if len(A)>1:return A[0]
	return''
def price_of(title):A=re.search('\\$\\s?(\\d{1,3}(?:,\\d{3})*(?:\\.\\d{1,2})?|\\d+(?:\\.\\d{1,2})?)',title);return float(A.group(1).replace(',',''))if A else None
def pull_requests(state):
	A=state;C=A.get('since')or'all';F=f"{SERVER.rstrip("/")}/{WANTS_TOPIC}/json?poll=1&since={C}"
	try:D=fetch(F).decode('utf-8','ignore')
	except Exception as G:print('WARN wants topic:',G);D=''
	E=[A for(B,A)in inbox_pull('wants',A)]
	for H in D.splitlines():
		try:B=json.loads(H)
		except json.JSONDecodeError:continue
		if B.get('event')!='message':continue
		A['since']=B.get('id',C)
		try:E.append(json.loads(B.get('message','')))
		except(json.JSONDecodeError,TypeError):continue
	return E
def apply_requests(watches,reqs):
	E=watches;F={A['id']:A for A in E}
	for A in reqs:
		if not isinstance(A,dict):continue
		if A.get('action')=='search':
			B=re.sub('\\s+',' ',str(A.get('q',''))).strip()[:60]
			if len(words(B)):
				G=next((A for A in SEARCHES if A['q'].lower()==B.lower()),None)
				if G:G['at']=now_iso();G['watch']=G.get('watch')or bool(A.get('watch'))
				else:SEARCHES.append({'q':B,'at':now_iso(),'done':0,'watch':bool(A.get('watch'))})
			continue
		C=str(A.get('id',''))[:40]
		if not re.match('^[A-Za-z0-9_-]{4,40}$',C):continue
		if A.get('action')=='remove':
			D=F.get(C);K=str(A.get('token',''))[:128]
			if D and hashlib.sha256(K.encode()).hexdigest()==D['owner']:E.remove(D);F.pop(C)
			continue
		H,J=str(A.get('owner','')),str(A.get('contact',''))
		if not HEX64.match(H)or not re.match('^[A-Za-z0-9+/=]{300,400}$',J):continue
		B=re.sub('\\s+',' ',str(A.get('q',''))).strip()[:80]
		try:I=round(float(A.get('max')),2)
		except(TypeError,ValueError):continue
		if len(words(B))==0 or not 0<I<100000 or C in F:continue
		if sum(1 for A in E if A['owner']==H)>=25 or len(E)>=MAX_WATCHES:continue
		D={'id':C,'q':B,'max':I,'owner':H,'contact':J,'created':now_iso(),'checked':'','hits':[],'seen':[]};E.append(D);F[C]=D;print(f"new price alert: {B!r} under ${I}")
SEARCHES=[]
AUTO_PER_SCAN=12
BRANDS=['Rolex','Breitling','Omega','Tudor','Cartier','TAG Heuer','IWC','Valentino','Gucci','Prada','Saint Laurent','Bottega Veneta','Ferragamo','Balenciaga','Burberry','Tom Ford','Moncler','Canada Goose','Golden Goose','Loro Piana','Brunello Cucinelli','Louboutin','Versace','Fendi','Givenchy','Dior','Chanel','Hermes','Celine','Loewe','Montblanc','Stone Island','Amiri','Common Projects','Ralph Lauren','UGG','Birkenstock','Allen Edmonds','On Cloud','Hoka','Ray-Ban','Oakley','Persol','Oliver Peoples','Maui Jim','Lululemon','Alo Yoga','Creed','Parfums de Marly','Le Labo','Byredo','Maison Francis Kurkdjian','Xerjoff','Kilian']
TECH=['AirPods Pro','AirPods Max','iPhone','iPad Pro','MacBook Air','MacBook Pro','Apple Watch Ultra','Beats','JBL','Sony WH-1000XM','Bose QuietComfort','Sonos','PS5 Pro','PlayStation 5','Xbox Series X','Nintendo Switch 2','DualSense','Ray-Ban Meta','LG OLED','Sony Bravia OLED','Samsung Galaxy S','Dyson','DJI','GoPro','Garmin','Trek bike','Specialized bike','Lectric e-bike','Aventon e-bike']
TRIPS=['St Maarten','Turks and Caicos','Aruba','Punta Cana','Jamaica','Bahamas','Puerto Rico','Cancun','St Lucia','Barbados','Curacao','Costa Rica','Hawaii','Cayman Islands','Virgin Islands']
def auto_queries():
	A=[]
	for C in BRANDS:A+=[f"{C} sale",f"{C} price drop"]
	for B in TECH:A+=[f"{B} deal",f"{B} record low"]
	for B in TRIPS:A+=[f"New York to {B} flight deal"]
	A+=['designer sale extra off','luxury watch price drop','error fare New York','lululemon we made too much','Nordstrom designer sale','Saks designer sale','Woot Apple deal','Costco watch deal'];return A
def run_searches(state):
	E=state;from watcher import load as P,first_price as X,guess_category as Y,max_percent_off as Z;L=P(os.path.join(ROOT,'config.json'),{});Q=[A.lower()for A in L.get('junk_words',[])];B={}
	for A in E.get('searches',[]):B.setdefault(A['q'].lower(),A)
	for A in SEARCHES:
		D=A['q'].lower()
		if D in B:B[D]['at']=max(B[D]['at'],A['at']);B[D]['watch']=bool(B[D].get('watch')or A.get('watch'))
		else:B[D]=A
	a=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-604800));b=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-3888000));c=[A for A in B.values()if A['at']>=(b if A.get('watch')else a)];E['searches']=sorted(c,key=lambda x:x['at'])[-150:];I=sorted(E['searches'],key=lambda x:x.get('last',''))[:8];J=auto_queries();R=int(E.get('auto_i',0))%len(J);d=[{'q':J[(R+A)%len(J)],'auto':True}for A in range(AUTO_PER_SCAN)];E['auto_i']=(R+AUTO_PER_SCAN)%len(J);I=I+d;F=P(DEALS,[]);M={A['id']for A in F};S={re.sub('\\W+',' ',(A.get('title')or'').lower()).strip()for A in F};G=0
	for A in I:
		N=urllib.parse.quote_plus(' '.join(words(A['q'])));T=[];U=[f"https://slickdeals.net/newsearch.php?q={N}&searcharea=deals&searchin=first&rss=1"]
		if not A.get('auto'):U+=[f"https://news.google.com/rss/search?q={N}+when:7d&hl=en-US&gl=US&ceid=US%3Aen",f"https://www.bing.com/news/search?q={N}&format=rss&qft=interval%3d%228%22"]
		for e in U:
			try:T+=parse_feed(fetch(e))
			except Exception as f:print('WARN search feed',f)
		H=A['q']
		if A.get('auto'):H=re.sub('(?i)\\b(sale|price drop|deal|record low|flight deal|extra off)\\b','',H).strip();H=re.sub('(?i)^new york to ','',H)
		for K in T[:25]:
			C=K['title']
			if not matches(C,H)or not re.search('\\$\\s?\\d|\\d+%\\s*off',C,re.I):continue
			if A.get('auto')and re.search('(?i)\\b(best|top \\d+|\\d+ best|review|vs\\.?|how to|guide|stock|shares|earnings|lawsuit)\\b',C):continue
			if any(re.search('(?<![a-z0-9])'+re.escape(A)+'(?![a-z0-9])',C.lower())for A in Q):continue
			O=hashlib.sha1(('search|'+K['id']).encode()).hexdigest()[:16];V=re.sub('\\W+',' ',C.lower()).strip()
			if O in M or V in S:continue
			M.add(O);S.add(V);W=f"{C} {K["text"]}";F.append({'id':O,'title':C,'url':K['link'],'why':''if A.get('auto')else f"Found for your search “{A["q"]}”",'category':Y(W,{'category':'everything'},L),'source':('Web search: 'if A.get('auto')else'Search: ')+A['q'],'urgent':False,'hot':False,'pct':Z(W)or None,'price':X(C),'found_at':now_iso()});G+=1
		if not A.get('auto'):G+=similar_and_news(A,F,M,L,Q);A['last']=now_iso()
	if G:
		with open(DEALS,'w',encoding='utf-8')as g:json.dump(trim_deals(F),g,indent=1,ensure_ascii=False)
	print(f"searches: {len(I)} run, {G} deals added");return G
SALE_WORDS=re.compile('(?i)\\b(sale|% off|\\d+% off|discount|markdown|clearance|early access|black friday|cyber monday|promo|price drop|price cut|event|blowout|semi-annual|friends (?:and|&) family)\\b')
UPCOMING=re.compile('(?i)\\b(starts?|starting|begins?|kicks? off|coming|upcoming|early access|announc\\w*|will|next week|this weekend|preview|dates?|countdown|returns?)\\b')
NOT_NEWS=re.compile('(?i)\\b(stock|shares|earnings|lawsuit|layoffs?|ceo|revenue|investor|recall|review)\\b')
def similar_and_news(x,deals,have,cfg,junk):
	from watcher import first_price as P,guess_category as Q,max_percent_off as R;K=0;C,L=core(x['q']),kind(x['q']);E=C.split()[0]if C else'';F=' '.join(A for A in(E,L)if A)if E and L and C!=E else E
	if F and F.lower()!=' '.join(words(x['q'])):
		D=urllib.parse.quote_plus(F)
		try:G=parse_feed(fetch(f"https://slickdeals.net/newsearch.php?q={D}&searcharea=deals&searchin=first&rss=1"))
		except Exception as I:G=[];print('WARN similar search',I)
		for B in G[:20]:
			A=B['title']
			if not matches(A,F)or not re.search('\\$\\s?\\d|\\d+%\\s*off',A,re.I):continue
			if any(re.search('(?<![a-z0-9])'+re.escape(B)+'(?![a-z0-9])',A.lower())for B in junk):continue
			J=hashlib.sha1(('search|'+B['id']).encode()).hexdigest()[:16]
			if J in have:continue
			have.add(J);M=f"{A} {B["text"]}";deals.append({'id':J,'title':A,'url':B['link'],'why':f"Similar to your search “{x["q"]}”",'category':Q(M,{'category':'everything'},cfg),'source':'Similar: '+x['q'],'urgent':False,'hot':False,'pct':R(M)or None,'price':P(A),'found_at':now_iso()});K+=1
	if C and(not x.get('news_at')or x['news_at']<time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-10800))):
		H,N=[],set()
		for D in dict.fromkeys([C,E]):
			if not D:continue
			S='https://news.google.com/rss/search?q='+urllib.parse.quote_plus(f'{D} sale OR discount OR "% off"')+'+when:14d&hl=en-US&gl=US&ceid=US%3Aen'
			try:G=parse_feed(fetch(S))
			except Exception as I:print('WARN sale news',I);continue
			for B in G[:30]:
				A=re.sub('\\s+-\\s+[^-]{2,60}$','',B['title']).strip();O=A.lower()[:80]
				if O in N or not matches(A,D)or not SALE_WORDS.search(A)or NOT_NEWS.search(A):continue
				N.add(O);H.append({'title':A[:160],'url':B['link'],'upcoming':bool(UPCOMING.search(A)),'exact':D==C})
			if len(H)>=6:break
		H.sort(key=lambda n:(not n['exact'],not n['upcoming']));x['news']=H[:6];x['news_at']=now_iso()
	return K
def candidates(w,collected):
	B=[];D=urllib.parse.quote_plus(' '.join(words(w['q'])))
	try:
		for C in parse_feed(fetch(f"https://slickdeals.net/newsearch.php?q={D}&searcharea=deals&searchin=first&rss=1")):B.append({'title':C['title'],'url':C['link'],'key':C['id']})
	except Exception as E:print('WARN search',w['q'],E)
	for A in collected:B.append({'title':A.get('title',''),'url':A.get('url',''),'key':A.get('id',''),'price':A.get('price')})
	return B
def main():
	C=load(WATCHES,{'since':'','watches':[]})
	if isinstance(C,list):C={'since':'','watches':C}
	E=C['watches'];apply_requests(E,pull_requests(C));run_searches(C);K=load(DEALS,[])+load(HUNTED,[]);E.sort(key=lambda w:w.get('checked',''));H=0
	if not(sms.configured()and os.environ.get('ALERT_KEY')):print('price alerts: Twilio / ALERT_KEY secrets not set yet — saving watches only');I=[]
	else:I=E[:CHECKS_PER_SCAN]
	for A in I:
		try:L=sms.decrypt(A['contact'])
		except Exception:print("WARN can't read a phone number; skipping",A['id']);continue
		M=not A.get('checked');F=set(A.get('seen',[]));G=[]
		for B in candidates(A,K):
			J=hashlib.sha1((B['key']or B['url']).encode()).hexdigest()[:12]
			if J in F or not matches(B['title'],A['q']):continue
			F.add(J);D=B.get('price')if B.get('price')and price_of(B['title'])is None else price_of(B['title'])
			if D is not None and D<=A['max']:G.append((D,B))
		G.sort(key=lambda x:x[0])
		for(D,B)in G[:1 if M else 3]:
			try:sms.send_sms(L,f"🎯 Price alert: {A["q"]} is ${D:g} (your price ${A["max"]:g})\n{B["title"][:120]}\n{B["url"]}\nStop: reply STOP");H+=1;A['hits']=(A.get('hits',[])+[{'title':B['title'],'price':D,'url':B['url'],'at':now_iso()}])[-5:];time.sleep(1)
			except Exception as N:print('WARN notify',N)
		A['seen']=list(F)[-400:];A['checked']=now_iso()
	C['texts_ready']=bool(sms.configured()and os.environ.get('ALERT_KEY'))
	with open(WATCHES,'w',encoding='utf-8')as O:json.dump(C,O,indent=1,ensure_ascii=False)
	print(f"price alerts: {len(E)} watching, {H} sent")
if __name__=='__main__':main()