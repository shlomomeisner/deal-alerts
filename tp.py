#!/usr/bin/env python3
import json,os,re,time,urllib.parse,urllib.request,flights
ROOT=os.path.dirname(os.path.abspath(__file__))
FILES=[os.path.join(ROOT,'deals.json'),os.path.join(ROOT,'hunted.json')]
OUT=os.path.join(ROOT,'tp.json')
TOKEN=os.environ.get('TRAVELPAYOUTS_TOKEN','').strip()
MARKER=os.environ.get('TRAVELPAYOUTS_MARKER','').strip()or'824481'
API='https://api.travelpayouts.com/aviasales/v3/prices_for_dates'
REFRESH_HOURS=2
MAX_CALLS=90
DEADLINE=time.time()+180
HOLIDAYS={'lagbaomer':{'codes':['TLV'],'months':['2027-05','2027-06'],'arrive_from':'2027-05-10','day':'2027-05-24'}}
DESTS={'miami':['MIA'],'cancun':['CUN'],'panama':['PTY'],'costarica':['SJO','LIR'],'israel':['TLV'],'bahamas':['NAS'],'caribbean':['SJU','PUJ','AUA'],'la':['LAX','BUR','LGB']}
calls=0
def ask(origin,dest,month,direct=False):
	B=month;A=origin;global calls
	if calls>=MAX_CALLS or time.time()>DEADLINE:return
	calls+=1;C={'origin':A,'destination':dest,'departure_at':B,'one_way':'false','unique':'false','sorting':'price','direct':'true'if direct else'false','currency':'usd','limit':30,'page':1,'market':'us'};D=urllib.request.Request(API+'?'+urllib.parse.urlencode(C),headers={'X-Access-Token':TOKEN,'Accept-Encoding':'identity'})
	try:
		with urllib.request.urlopen(D,timeout=20)as E:F=json.loads(E.read().decode('utf-8','ignore'))
	except Exception as G:print('tp: ask failed',A,dest,B,str(G)[:80]);return
	return F.get('data')or[]
NYC_AIRPORTS={'JFK','LGA','EWR'}
def from_nyc(row,link):
	if row.get('origin_airport')and row['origin_airport']not in NYC_AIRPORTS:return False
	B=re.search('[?&]t=([^&]+)',link);A=re.findall('\\d{20}([A-Z]{6,})',B.group(1).split('_')[0])if B else[]
	if not A:return True
	return A[0][:3]in NYC_AIRPORTS and(len(A)<2 or A[-1][-3:]in NYC_AIRPORTS)
def link_matches(link,dep,ret,price):
	B=re.search('[?&]t=([^&]+)',link);E=re.findall('(1[789]\\d{8})1[789]\\d{8}\\d{6}[A-Z]{6,}',B.group(1).split('_')[0])if B else[];A=[time.strftime('%Y-%m-%d',time.gmtime(int(A)))for A in E]
	def C(a,b):return abs(time.mktime(time.strptime(a,'%Y-%m-%d'))-time.mktime(time.strptime(b,'%Y-%m-%d')))<=1296e2
	if len(A)>=2 and not(C(A[0],dep)and C(A[-1],ret)):return False
	D=re.search('[?&]expected_price=(\\d+(?:\\.\\d+)?)',link);return not D or abs(float(D.group(1))-float(price))<=1
def stops_match(link,stops,stops_back):
	B=re.search('[?&]t=([^&]+)',link);A=re.findall('\\d{20}((?:[A-Z]{3})+)',B.group(1).split('_')[0])if B else[]
	if len(A)!=2:return True
	return len(A[0])//3-2==(stops or 0)and len(A[1])//3-2==(stops_back or 0)
def trip(row):
	A=row;C,D=(A.get('departure_at')or'')[:10],(A.get('return_at')or'')[:10]
	if not C or not D or D<=C or A.get('price')is None:return
	B=A.get('link')or''
	if not from_nyc(A,B):return
	if B and not link_matches(B,C,D,A['price']):return
	if not stops_match(B,A.get('transfers',0),A.get('return_transfers',A.get('transfers',0))):return
	E='https://www.aviasales.com'+B+('&'if'?'in B else'?')+'marker='+MARKER if B else None;return{'depart':C,'return':D,'price':round(float(A['price'])),'airline':A.get('airline',''),'stops':A.get('transfers',0),'stops_back':A.get('return_transfers',A.get('transfers',0)),'url':E}
def best_trips(origin,dest,months,n=6,nonstop_too=False):
	I=nonstop_too;H=months;G=origin;C=[]
	for D in H:
		B=ask(G,dest,D)
		if B is None:return
		C+=[A for A in(trip(A)for A in B)if A]
	if I:
		for D in H[:2]:
			B=ask(G,dest,D,direct=True)
			if B is None:break
			C+=[dict(A,stops=0,stops_back=0)for A in(trip(A)for A in B)if A]
	L=time.strftime('%Y-%m-%d');J,E,K=set(),[],[]
	for A in sorted(C,key=lambda t:t['price']):
		F=A['depart'],A['return'],A.get('stops',0)==0 and A.get('stops_back',0)==0
		if A['depart']<=L or F in J:continue
		J.add(F)
		if F[2]and I:K.append(A)
		elif len(E)<n:E.append(A)
	return E+K[:n]
MON={B:A+1 for(A,B)in enumerate(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'])}
def months_for(d):
	C=time.gmtime();G=f"{d.get("window")or""} {d.get("title","")}";E=[]
	for F in re.finditer('(?i)\\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\\.?(?:\\s+\\d{1,2}(?:st|nd|rd|th)?)?,?\\s*(20\\d\\d)?',G):A=MON[F.group(1)[:3].lower()];B=int(F.group(2))if F.group(2)else C.tm_year if A>=C.tm_mon else C.tm_year+1;E.append((B,A))
	if E:
		H,I=min(E),max(E);D,(B,A)=[],H
		while(B,A)<=I and len(D)<4:
			if(B,A)>=(C.tm_year,C.tm_mon):D.append(f"{B:04d}-{A:02d}")
			B,A=(B+1,1)if A==12 else(B,A+1)
		if D:return D
	D,(B,A)=[],(C.tm_year,C.tm_mon)
	for J in range(3):D.append(f"{B:04d}-{A:02d}");B,A=(B+1,1)if A==12 else(B,A+1)
	return D
PLACES='https://autocomplete.travelpayouts.com/places2'
_place_cache={}
def lookup(name):
	A=name;A=re.sub('\\s+',' ',A).strip(' ,.-');D=flights.code_for(A)
	if D:return D
	B=A.lower()
	if B not in _place_cache:
		_place_cache[B]=None
		try:
			E=urllib.parse.urlencode({'term':A.split(',')[0],'locale':'en','types[]':'city'})
			with urllib.request.urlopen(PLACES+'?'+E,timeout=15)as F:C=json.loads(F.read().decode('utf-8','ignore'))
			if C and re.fullmatch('[A-Z]{3}',C[0].get('code','')):_place_cache[B]=C[0]['code']
		except Exception:0
	return _place_cache[B]
def city_code(name):
	A=name
	if not A or len(A)<3 or re.search('\\d',A):return
	D=flights.code_for(A)
	if D:return D
	try:
		E=urllib.parse.urlencode({'term':A,'locale':'en','types[]':'city'})
		with urllib.request.urlopen(PLACES+'?'+E,timeout=15)as F:G=json.loads(F.read().decode('utf-8','ignore'))
	except Exception:return
	B=lambda x:re.sub('[^a-z]','',(x or'').lower().replace('á','a').replace('é','e').replace('ú','u'))
	for C in G[:3]:
		if B(C.get('name'))==B(A)or B(C.get('country_name'))==B(A)and C.get('code'):return C.get('code')
HOME=re.compile('(?i)^(new york( city)?|nyc|newark|new jersey|jfk|laguardia|lga|ewr)\\b')
def route(d):
	A=re.sub('\\b(St|Ste|Mt|Ft|Pt)\\.','\\1',d.get('title',''));A=re.sub('(?i)^[^:]{2,40}:\\s*|^(?:NEW YEAR|SALE|DEAL)[^:]*:\\s*|^round[- ]?trip\\s+','',A).strip();B=re.search('^(?:non-?stop\\s+)?(?:from\\s+)?(.+?)\\s+(?:[\\u2013\\u2014-]|to)\\s+(.+?)(?=\\s+(?:or|and|\\(|for|\\$|on|nonstop|non-stop|airfares?|round)\\b|[.,($]|$)',A,re.I)
	if not B:return
	D,E=B.group(1).strip(),B.group(2).strip();G=bool(re.search('(?i)vice versa',A))
	if HOME.search(D):F=E
	elif HOME.search(E)and G:F=D
	else:return
	C=lookup(F);return('NYC',C)if C and C not in('NYC','JFK','LGA','EWR')else None
def stale(stamp):A=stamp;return not A or A<time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-REFRESH_HOURS*3600))
def main():
	if not TOKEN:print('tp: no TRAVELPAYOUTS_TOKEN secret yet, skipping');return
	I={}
	for F in FILES:
		try:I[F]=json.load(open(F,encoding='utf-8'))
		except(FileNotFoundError,json.JSONDecodeError):I[F]=[]
	G=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime());T,N=False,0;U=[A for B in I.values()for A in B if A.get('category')=='flights'and stale((A.get('tp')or{}).get('checked'))];U.sort(key=lambda d:d.get('found_at',''),reverse=True)
	for O in U:
		J=route(O)
		if not J:continue
		A=best_trips(J[0],J[1],months_for(O),nonstop_too=True)
		if A is None:break
		O['tp']={'checked':G,'route':list(J),'trips':A};T,N=True,N+1
	if T:
		for(F,X)in I.items():json.dump(X,open(F,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
	try:C=json.load(open(OUT,encoding='utf-8'))
	except(FileNotFoundError,json.JSONDecodeError):C={}
	V=time.gmtime();P=[];K,L=V.tm_year,V.tm_mon
	for a in range(3):P.append(f"{K:04d}-{L:02d}");K,L=(K+1,1)if L==12 else(K,L+1)
	for(D,Y)in DESTS.items():
		if not stale((C.get(D)or{}).get('checked')):continue
		A=[]
		for B in Y:
			H=best_trips('NYC',B,P,n=10,nonstop_too=True)
			if H is None:A=None;break
			A+=[dict(A,to=B)for A in H]
		if A is None:break
		A.sort(key=lambda t:t['price']);C[D]={'checked':G,'trips':A[:20]};json.dump(C,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
	for(D,E)in HOLIDAYS.items():
		if time.strftime('%Y-%m-%d')>E['day']or not stale((C.get(D)or{}).get('checked')):continue
		A=[]
		for B in E['codes']:
			H=best_trips('NYC',B,E['months'],n=60)
			if H is None:A=None;break
			A+=[dict(A,to=B)for A in H if E['arrive_from']<=A['depart']<E['day']and A['return']>E['day']]
		if A is None:break
		A.sort(key=lambda t:t['price']);C[D]={'checked':G,'trips':A[:10]};json.dump(C,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
	try:W=json.load(open(os.path.join(ROOT,'watches.json'),encoding='utf-8')).get('searches',[])
	except(FileNotFoundError,json.JSONDecodeError,AttributeError):W=[]
	Q=C.setdefault('search',{});Z=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-604800))
	for R in sorted(W,key=lambda s:s.get('last')or s.get('at')or'',reverse=True)[:30]:
		S=(R.get('q')or'').strip();D=S.lower()
		if not S or(R.get('last')or R.get('at')or'')<Z or not stale((Q.get(D)or{}).get('checked')):continue
		M=re.sub('(?i)\\b(cheap|cheapest|flights?|tickets?|airfare|fares?|from (nyc|new york)|to|trip|round ?trip)\\b',' ',S);M=re.sub('\\s+',' ',M).strip(' ,.-');B=city_code(M)
		if not B:Q[D]={'checked':G,'place':None};continue
		A=best_trips('NYC',B,P,n=8)
		if A is None:break
		Q[D]={'checked':G,'place':M,'code':B,'trips':[dict(A,to=B)for A in A]}
	json.dump(C,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print(f"tp: priced {N} flight deals, {calls} lookups")
if __name__=='__main__':main()