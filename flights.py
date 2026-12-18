#!/usr/bin/env python3
import base64,re,time,urllib.parse
AIRPORTS={'new york':'NYC','new york city':'NYC','nyc':'NYC','jfk':'JFK','newark':'EWR','ewr':'EWR','lga':'LGA','laguardia':'LGA','st maarten':'SXM','st. maarten':'SXM','sint maarten':'SXM','st martin':'SXM','st. martin':'SXM','saint martin':'SXM','turks and caicos':'PLS','turks & caicos':'PLS','providenciales':'PLS','aruba':'AUA','curacao':'CUR','curaçao':'CUR','bonaire':'BON','barbados':'BGI','montego bay':'MBJ','jamaica':'MBJ','kingston':'KIN','nassau':'NAS','bahamas':'NAS','exuma':'GGT','punta cana':'PUJ','santo domingo':'SDQ','santiago dominican republic':'STI','puerto plata':'POP','dominican republic':'PUJ','san juan':'SJU','puerto rico':'SJU','aguadilla':'BQN','st thomas':'STT','st. thomas':'STT','st croix':'STX','st. croix':'STX','antigua':'ANU','st lucia':'UVF','st. lucia':'UVF','saint lucia':'UVF','grenada':'GND','trinidad':'POS','tobago':'TAB','grand cayman':'GCM','cayman':'GCM','cayman islands':'GCM','anguilla':'AXA','st kitts':'SKB','st. kitts':'SKB','nevis':'NEV','st barts':'SBH','st. barts':'SBH','martinique':'FDF','guadeloupe':'PTP','dominica':'DOM','bermuda':'BDA','cancun':'CUN','cancún':'CUN','tulum':'TQO','cozumel':'CZM','cabo':'SJD','los cabos':'SJD','cabo san lucas':'SJD','puerto vallarta':'PVR','mexico city':'MEX','costa rica':'SJO','san jose costa rica':'SJO','san josé':'SJO','liberia':'LIR','belize':'BZE','belize city':'BZE','roatan':'RTB','panama':'PTY','panama city':'PTY','cartagena':'CTG','bogota':'BOG','medellin':'MDE','medellín':'MDE','honolulu':'HNL','hawaii':'HNL','oahu':'HNL','maui':'OGG','kahului':'OGG','kona':'KOA','kauai':'LIH','lihue':'LIH','hilo':'ITO','key west':'EYW','miami':'MIA','fort lauderdale':'FLL','ft lauderdale':'FLL','west palm beach':'PBI','orlando':'MCO','tampa':'TPA','bali':'DPS','denpasar':'DPS','phuket':'HKT','maldives':'MLE','male':'MLE','guatemala city':'GUA','san salvador':'SAL','lima':'LIM','rio de janeiro':'GIG','rio':'GIG','sao paulo':'GRU','são paulo':'GRU','buenos aires':'EZE','santiago':'SCL','quito':'UIO','havana':'HAV','london':'LON','paris':'PAR','rome':'ROM','milan':'MIL','venice':'VCE','florence':'FLR','naples':'NAP','barcelona':'BCN','madrid':'MAD','lisbon':'LIS','porto':'OPO','dublin':'DUB','shannon':'SNN','edinburgh':'EDI','glasgow':'GLA','manchester':'MAN','amsterdam':'AMS','brussels':'BRU','frankfurt':'FRA','munich':'MUC','berlin':'BER','zurich':'ZRH','geneva':'GVA','vienna':'VIE','prague':'PRG','budapest':'BUD','warsaw':'WAW','krakow':'KRK','copenhagen':'CPH','stockholm':'STO','oslo':'OSL','helsinki':'HEL','reykjavik':'REK','iceland':'KEF','athens':'ATH','santorini':'JTR','mykonos':'JMK','istanbul':'IST','nice':'NCE','malaga':'AGP','seville':'SVQ','palma':'PMI','mallorca':'PMI','ibiza':'IBZ','tel aviv':'TLV','dubai':'DXB','doha':'DOH','abu dhabi':'AUH','cairo':'CAI','marrakech':'RAK','casablanca':'CMN','nairobi':'NBO','johannesburg':'JNB','cape town':'CPT','accra':'ACC','lagos':'LOS','tokyo':'TYO','osaka':'OSA','seoul':'SEL','beijing':'BJS','shanghai':'SHA','hong kong':'HKG','taipei':'TPE','singapore':'SIN','bangkok':'BKK','manila':'MNL','ho chi minh city':'SGN','hanoi':'HAN','delhi':'DEL','new delhi':'DEL','mumbai':'BOM','sydney':'SYD','melbourne':'MEL','auckland':'AKL','tahiti':'PPT','papeete':'PPT','fiji':'NAN','los angeles':'LAX','san francisco':'SFO','san diego':'SAN','seattle':'SEA','portland':'PDX','las vegas':'LAS','phoenix':'PHX','denver':'DEN','salt lake city':'SLC','chicago':'CHI','boston':'BOS','washington':'WAS','washington dc':'WAS','atlanta':'ATL','nashville':'BNA','new orleans':'MSY','austin':'AUS','dallas':'DFW','houston':'HOU','charleston':'CHS','savannah':'SAV','anchorage':'ANC','toronto':'YTO','montreal':'YMQ','vancouver':'YVR'}
METRO={'LON':'LHR','PAR':'CDG','ROM':'FCO','MIL':'MXP','STO':'ARN','REK':'KEF','BJS':'PEK','SHA':'PVG','SEL':'ICN','OSA':'KIX','CHI':'ORD','WAS':'IAD','HOU':'IAH','YTO':'YYZ','YMQ':'YUL'}
AIRPORTS.update({'kigali':'KGL','rwanda':'KGL','addis ababa':'ADD','dakar':'DSS','zanzibar':'ZNZ','kilimanjaro':'JRO','seychelles':'SEZ','mauritius':'MRU','kenya':'NBO','morocco':'RAK'})
HOME={'new york':'NYC','new york city':'NYC','nyc':'NYC','jfk':'JFK','ewr':'EWR','newark':'EWR','lga':'LGA','laguardia':'LGA'}
LONG_HAUL=re.compile('hawaii|honolulu|maui|kona|kauai|tokyo|osaka|japan|seoul|asia|bali|thailand|bangkok|phuket|singapore|hong kong|taipei|manila|europe|london|paris|rome|milan|italy|spain|greece|lisbon|portugal|australia|sydney|new zealand|tahiti|maldives|dubai|africa|israel|tel aviv',re.I)
AIRPORT_NAMES={}
for(_k,_v)in AIRPORTS.items():AIRPORT_NAMES.setdefault(_v,_k)
FAR={'TYO','OSA','SEL','BJS','SHA','HKG','TPE','SIN','BKK','MNL','SGN','HAN','DEL','BOM','SYD','MEL','AKL','PPT','NAN','DPS','HKT','MLE','DXB','DOH','AUH','JNB','CPT','NBO','TLV','HNL','OGG','KOA','LIH','ITO','GRU','GIG','EZE','SCL'}
def _varint(n):
	A=bytearray()
	while True:
		B=n&127;n>>=7;A.append(B|(128 if n else 0))
		if not n:return bytes(A)
def _field(num,wire,payload):
	A=payload;B=_varint(num<<3|wire)
	if wire==0:return B+_varint(A)
	return B+_varint(len(A))+A
def _leg(date,frm,to):A=lambda x:x.encode();return _field(2,2,A(date))+_field(13,2,_field(2,2,A(frm)))+_field(14,2,_field(2,2,A(to)))
def tfs(frm,to,depart,ret=None):
	A=ret;B=_field(3,2,_leg(depart,frm,to))
	if A:B+=_field(3,2,_leg(A,to,frm))
	B+=_field(8,0,1)+_field(9,0,1)+_field(19,0,1 if A else 2);return base64.urlsafe_b64encode(B).decode().rstrip('=')
def google_flights(frm,to,depart=None,ret=None):
	D=frm;C=ret;B=depart;A=to;A=METRO.get(A,A);B,C=fix_trip(A,B,C)
	if D and A and B and re.fullmatch('[A-Z]{3}',D)and re.fullmatch('[A-Z]{3}',A):return'https://www.google.com/travel/flights/search?tfs='+tfs(D,A,B,C)+'&hl=en&gl=us&curr=USD'
	E=f"Flights from {D or"NYC"} to {A}"
	if B:E+=f" on {B}"+(f" through {C}"if C else'')
	return'https://www.google.com/travel/flights?q='+urllib.parse.quote(E)+'&hl=en&gl=us&curr=USD'
def fix_trip(to,depart,ret):
	B=depart;A=ret
	if not(B and A):return B,A
	C=time.mktime(time.strptime(B,'%Y-%m-%d'));D=(time.mktime(time.strptime(A,'%Y-%m-%d'))-C)/86400;E=bool(LONG_HAUL.search(f"{to} {AIRPORT_NAMES.get(to,"")}"))or to in FAR
	if D<(4 if E else 2)or D>30:A=time.strftime('%Y-%m-%d',time.localtime(C+(9 if E else 5)*86400+7200))
	return B,A
def code_for(place):
	C=place
	if not C:return
	E=re.search('\\(([A-Z]{3})\\)',C)or re.fullmatch('\\s*([A-Z]{3})\\s*',C)
	if E:return METRO.get(E.group(1),E.group(1))
	A=re.sub('\\([^)]*\\)','',C).lower().replace('st.','st').strip(' ,.-');A=re.sub('\\s+',' ',A)
	for B in(A,A.split(',')[0].strip(),A.split('/')[0].strip(),A.split(' or ')[0].strip()):
		if B in AIRPORTS:return METRO.get(AIRPORTS[B],AIRPORTS[B])
		if B.replace('st ','st. ')in AIRPORTS:return METRO.get(AIRPORTS[B.replace('st ','st. ')],AIRPORTS[B.replace('st ','st. ')])
	for D in sorted(AIRPORTS,key=len,reverse=True):
		if len(D)>3 and re.search('(?<![a-z])'+re.escape(D)+'(?![a-z])',A):return METRO.get(AIRPORTS[D],AIRPORTS[D])
MONTHS=['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec']
def window_dates(text,now=None):
	A=now;A=A or time.time();H=A+1209600;B=time.gmtime(A)
	for C in re.finditer('\\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\\.?(?:\\s+(20[2-3]\\d))?\\b',text or'',re.I):
		E=MONTHS.index(C.group(1).lower())+1;I=int(C.group(2))if C.group(2)else B.tm_year if E>=B.tm_mon else B.tm_year+1
		for F in range(1,29):
			D=time.mktime((I,E,F,12,0,0,0,0,0))-time.timezone;G=time.gmtime(D)
			if G.tm_wday==1 and F>=8 and D>=H:J=9 if LONG_HAUL.search(text or'')else 5;return time.strftime('%Y-%m-%d',G),time.strftime('%Y-%m-%d',time.gmtime(D+J*86400))
	return None,None