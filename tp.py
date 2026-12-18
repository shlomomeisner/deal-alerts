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
DESTS={'miami':['MIA'],'cancun':['CUN'],'panama':['PTY'],'costarica':['SJO','LIR'],'israel':['TLV'],'bahamas':['NAS']}
calls=0
def ask(origin,dest,month):
	B=month;A=origin;global calls
	if calls>=MAX_CALLS or time.time()>DEADLINE:return
	calls+=1;C={'origin':A,'destination':dest,'departure_at':B,'one_way':'false','unique':'false','sorting':'price','direct':'false','currency':'usd','limit':30,'page':1,'market':'us'};D=urllib.request.Request(API+'?'+urllib.parse.urlencode(C),headers={'X-Access-Token':TOKEN,'Accept-Encoding':'identity'})
	try:
		with urllib.request.urlopen(D,timeout=20)as E:F=json.loads(E.read().decode('utf-8','ignore'))
	except Exception as G:print('tp: ask failed',A,dest,B,str(G)[:80]);return
	return F.get('data')or[]
def trip(row):
	A=row;C,D=(A.get('departure_at')or'')[:10],(A.get('return_at')or'')[:10]
	if not C or not D or A.get('price')is None:return
	B=A.get('link')or'';E='https://www.aviasales.com'+B+('&'if'?'in B else'?')+'marker='+MARKER if B else None;return{'depart':C,'return':D,'price':round(float(A['price'])),'airline':A.get('airline',''),'stops':A.get('transfers',0),'url':E}
def best_trips(origin,dest,months,n=6):
	C=[]
	for F in months:
		D=ask(origin,dest,F)
		if D is None:return
		C+=[A for A in(trip(A)for A in D)if A]
	G=time.strftime('%Y-%m-%d');E,B=set(),[]
	for A in sorted(C,key=lambda t:t['price']):
		if A['depart']<=G or(A['depart'],A['return'])in E:continue
		E.add((A['depart'],A['return']));B.append(A)
		if len(B)>=n:break
	return B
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
	F={}
	for E in FILES:
		try:F[E]=json.load(open(E,encoding='utf-8'))
		except(FileNotFoundError,json.JSONDecodeError):F[E]=[]
	G=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime());R,L=False,0;S=[A for B in F.values()for A in B if A.get('category')=='flights'and stale((A.get('tp')or{}).get('checked'))];S.sort(key=lambda d:d.get('found_at',''),reverse=True)
	for M in S:
		H=route(M)
		if not H:continue
		A=best_trips(H[0],H[1],months_for(M))
		if A is None:break
		M['tp']={'checked':G,'route':list(H),'trips':A};R,L=True,L+1
	if R:
		for(E,W)in F.items():json.dump(W,open(E,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
	try:C=json.load(open(OUT,encoding='utf-8'))
	except(FileNotFoundError,json.JSONDecodeError):C={}
	T=time.gmtime();N=[];I,J=T.tm_year,T.tm_mon
	for Z in range(3):N.append(f"{I:04d}-{J:02d}");I,J=(I+1,1)if J==12 else(I,J+1)
	for(D,X)in DESTS.items():
		if not stale((C.get(D)or{}).get('checked')):continue
		A=[]
		for B in X:
			U=best_trips('NYC',B,N,n=10)
			if U is None:A=None;break
			A+=[dict(A,to=B)for A in U]
		if A is None:break
		A.sort(key=lambda t:t['price']);C[D]={'checked':G,'trips':A[:10]};json.dump(C,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
	try:V=json.load(open(os.path.join(ROOT,'watches.json'),encoding='utf-8')).get('searches',[])
	except(FileNotFoundError,json.JSONDecodeError,AttributeError):V=[]
	O=C.setdefault('search',{});Y=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-604800))
	for P in sorted(V,key=lambda s:s.get('last')or s.get('at')or'',reverse=True)[:30]:
		Q=(P.get('q')or'').strip();D=Q.lower()
		if not Q or(P.get('last')or P.get('at')or'')<Y or not stale((O.get(D)or{}).get('checked')):continue
		K=re.sub('(?i)\\b(cheap|cheapest|flights?|tickets?|airfare|fares?|from (nyc|new york)|to|trip|round ?trip)\\b',' ',Q);K=re.sub('\\s+',' ',K).strip(' ,.-');B=city_code(K)
		if not B:O[D]={'checked':G,'place':None};continue
		A=best_trips('NYC',B,N,n=8)
		if A is None:break
		O[D]={'checked':G,'place':K,'code':B,'trips':[dict(A,to=B)for A in A]}
	json.dump(C,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print(f"tp: priced {L} flight deals, {calls} lookups")
if __name__=='__main__':main()