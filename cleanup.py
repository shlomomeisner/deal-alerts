#!/usr/bin/env python3
import json,os,re,time,urllib.error,urllib.parse,urllib.request,flights
ROOT=os.path.dirname(os.path.abspath(__file__))
FILES=[os.path.join(ROOT,'deals.json'),os.path.join(ROOT,'hunted.json')]
CONFIG=os.path.join(ROOT,'config.json')
BROWSER='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
LINK_FIXES_PER_SCAN=150
SD_THREADS_PER_DAY=6900
MAX_SD_AGE_DAYS=14
MAX_FLIGHT_AGE_DAYS=10
AMAZON_MAX_HOURS=24
def flight_is_stale(d):
	A=time.strftime('%Y-%m-%d');C=f"{d.get("title","")} {d.get("window")or""}";D=[int(A)for A in re.findall('\\b(20\\d\\d)\\b',C)]
	if D and max(D)<int(A[:4]):return True
	if d.get('return')and d['return']<A and not d.get('picked'):return True
	if d.get('cheap_dates')and max(d['cheap_dates'])<A:return True
	if d.get('buy_by')and d['buy_by']<A:return True
	B=[]
	for E in re.finditer('(?i)\\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\\.?(?:\\s+\\d{1,2}(?:st|nd|rd|th)?)?,?\\s+(20\\d\\d)\\b',C):B.append((int(E.group(2)),MONTHS[E.group(1)[:3].lower()]))
	if B:
		H,F=max(B);I=time.strftime('%Y-%m-%d',time.gmtime(time.mktime((H+(F==12),F%12+1,1,0,0,0,0,0,0))-86400))
		if I<A:return True
	G=d.get('posted_at')or d.get('found_at')or'';return bool(G)and G<time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-MAX_FLIGHT_AGE_DAYS*86400))
TFD_TITLE=re.compile('(?i)roundtrip, including all taxes|the flight deal')
def tfd_post(title):
	B=re.sub('(?i)\\s*[-\\u2013\\u2014|]\\s*the flight deal.*$','',title).strip();A=re.sub('[^A-Za-z ]+',' ',B.split('$')[0]);A=re.sub('\\s+',' ',A).strip()
	if not A:return
	C,F=get('https://www.theflightdeal.com/wp-json/wp/v2/posts?per_page=10&_fields=link,title,date&search='+urllib.parse.quote_plus(A))
	if C in(403,429,503,0):BLOCKED.add('www.theflightdeal.com');return False
	try:G=json.loads(F)if C==200 else[]
	except ValueError:return
	from html import unescape as H;D=lambda x:re.sub('[^a-z0-9$]+',' ',H(x).lower()).strip();I=D(B)
	for E in sorted(G,key=lambda p:p.get('date',''),reverse=True):
		if D(E.get('title',{}).get('rendered',''))==I:return E.get('link')
def tidy_window(w):w=re.sub('\\).*$','',w);w=re.sub('\\s*[-\\u2013]\\s*20\\d\\d-\\d\\d-\\d\\d.*$','',w);w=re.sub('(?i)\\s+(at|on|via)\\s+[A-Z][\\w.]*.*$','',w);return w.strip(' ,;:-(')
NOT_A_FARE=re.compile('(?i)\\b(review|schedule|flyteam|warn(s|ing)?|advisory|guide|podcast|tips|credit card|points|miles|lounge|what to know|things to do|longest|ranked|best time)\\b')
FARE_WORDS=re.compile('(?i)\\b(round[- ]?trip|one[- ]way|airfares?|fares?|non-?stop|vice versa|economy|business class|first class|flights? (to|from)|r/?t)\\b')
GADGET=re.compile('(?i)\\b(camera|lens|drone|sensor|4k|combo|replacement|refurb|headphones?|charger|case|deck m)\\b')
def not_a_flight_deal(d):A=d.get('title','');return bool(NOT_A_FARE.search(A)or GADGET.search(A)or not re.search('\\$\\s?\\d',A)or not FARE_WORDS.search(A))
UNCHECKABLE=re.compile('(^|\\.)(mrporter|net-a-porter|jomashop)\\.com$')
MAX_UNCHECKABLE_AGE_DAYS=3
MAX_UNVERIFIED_AGE_DAYS=14
def unverified_too_old(d):
	if d.get('store_reader'):return False
	A=d.get('posted_at')or d.get('found_at')or'';B=lambda days:time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-days*86400));C=re.sub('^www\\.','',urllib.parse.urlparse(d.get('url')or'').netloc.lower())
	if UNCHECKABLE.search(C):return bool(A)and A<B(MAX_UNCHECKABLE_AGE_DAYS)
	if(d.get('checked_at')or'')>=B(2):return False
	return bool(A)and A<B(MAX_UNVERIFIED_AGE_DAYS)
def product_key(d):
	B=d.get('url')or''
	if d.get('category')=='flights':A=re.sub('(?i)\\s*[-\\u2013\\u2014|]\\s*(the flight deal|secret flying|thrifty traveler|fly4free|going)\\b.*$','',d.get('title',''));return'flight:'+re.sub('[^a-z0-9$]+',' ',A.lower()).strip()[:80]
	if not d.get('exact'):A=re.sub('[^a-z0-9$]+',' ',(d.get('title')or'').lower()).strip();return'post:'+A[:120]if len(A)>15 else None
	C=re.search('amazon\\.com/(?:[^/?#]*/)?(?:dp|gp/product)/([A-Z0-9]{10})',B)
	if C:return'amazon:'+C.group(1)
	return re.sub('[?#].*$','',B.lower()).rstrip('/')or None
RECHECKS_PER_SCAN=15
DEADLINE=time.time()+200
POST_HOSTS='spaceexplored.com','electrek.co','dronedj.com','appleinsider.com','9to5google.com','engadget.com','theverge.com','tomsguide.com','bgr.com','thepointsguy.com','onemileatatime.com','viewfromthewing.com','traveloffpath.com','slickdeals.net','dealnews.com','9to5toys.com','9to5mac.com','macrumors.com','dealsplus.com','bradsdeals.com','techbargains.com','reddit.com','news.google.com','fly4free.com','theflightdeal.com','secretflying.com','camelcamelcamel.com','bensbargains.com'
REDIRECT_HOSTS=POST_HOSTS+('go.redirectingat.com','redirect.viglink.com','click.linksynergy.com','linksynergy.walmart.com','goto.walmart.com','bestbuy.7tiv.net','howl.me','shop-links.co','sjv.io','pxf.io','anrdoezrs.net','dpbolvw.net','jdoqocy.com','kqzyfj.com','tkqlhce.com','awin1.com','prf.hn','avantlink.com','shareasale.com','rstyle.me','narrativ.com','bit.ly','amzn.to','skimresources.com','go.skimresources.com')
TRACKING=re.compile('^(utm_|tag$|ref$|ref_$|linkCode$|linkId$|ascsubtag$|camp$|creative|irgwc$|clickid$|irclickid$|afsrc$|sharedid$|subid|sid$|u1$|cjevent$|ranMID$|ranEAID$|ranSiteID$|mcid$|epik$|th$|psc$|smid$|sdtid$|aff|affiliate|wmlspartner$|veh$)',re.I)
SMARTWATCH='galaxy watch','apple watch','pixel watch','garmin','fitbit','amazfit','smartwatch','smart watch','whoop','oura'
GONE_POST=re.compile('(this deal (has )?expired|meta-expired\\W{0,12}yes|\\"expired\\"\\s*:\\s*true|class=\\"[^\\"]*\\bexpired\\b[^\\"]*\\"[^>]*>\\s*expired)',re.I)
GONE_STORE=re.compile('(schema\\.org/(OutOfStock|SoldOut|Discontinued)|currently unavailable\\.|this item is no longer available|product (is )?no longer available)',re.I)
GAME=re.compile('\\((?:[^)]*\\b)?(ps5|ps4|playstation [45]|switch 2|nintendo switch|xbox series x\\|?s?|xbox one|pc|steam)\\b[^)]*\\)|\\bdigital (code|download)\\b|\\bvideo game\\b',re.I)
HARDWARE=re.compile('\\b(console|controller|dualsense|headset|bundle|portal|pro|slim|system|joy-?con|digital edition|disc edition|oled|vr2?)\\b',re.I)
PLATFORM=re.compile('\\b(nintendo switch|switch 2|ps5|ps4|playstation [45]|xbox( series [xs]| one)?)\\b|\\[digital\\]|pre-purchase',re.I)
CHEAP_JEWELRY=re.compile('\\b(gold|silver|rhodium)[- ]plated\\b|\\bcate (&|and) chloe\\b|\\bsimulated\\b|\\bfashion jewelry\\b',re.I)
ACCESSORY=re.compile('\\b(charger|charging|cable|adapter|power bank|dock|mount|stand)\\b',re.I)
REAL_PRODUCT=re.compile('\\b(oled|qled|tv|headphones?|earbuds|airpods|speaker|soundbar|camera|console|playstation|ps5|xbox|switch 2|iphone 1\\d (pro|max|plus)|macbook|ipad (pro|air|mini)\\b(?! (case|keyboard)))',re.I)
IN_STOCK=re.compile('schema\\.org/(InStock|LimitedAvailability|OnlineOnly)',re.I)
def now_iso():return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def host(url):return urllib.parse.urlparse(url or'').netloc.lower().removeprefix('www.')
def is_post(url):A=host(url);return any(A==B or A.endswith('.'+B)for B in POST_HOSTS)
class NoRedirect(urllib.request.HTTPRedirectHandler):
	def redirect_request(A,*B,**C):0
OPENER=urllib.request.build_opener(NoRedirect)
def get(url,timeout=8):
	C=urllib.request.Request(url,headers={'User-Agent':BROWSER,'Accept':'text/html,*/*','Accept-Language':'en-US,en;q=0.9'})
	try:
		with OPENER.open(C,timeout=timeout)as B:return B.status,B.read(1500000).decode('utf-8','ignore')
	except urllib.error.HTTPError as A:
		if A.code in(301,302,303,307,308):return A.code,urllib.parse.urljoin(url,A.headers.get('Location',''))
		return A.code,''
	except Exception:return 0,''
def clean(url):
	A=urllib.parse.urlparse(url);D=[(A,B)for(A,B)in urllib.parse.parse_qsl(A.query,keep_blank_values=True)if not TRACKING.match(A)];B=A.path
	if'amazon.'in A.netloc:
		C=re.search('/(?:dp|gp/product)/([A-Z0-9]{10})',B)
		if C:return f"https://www.amazon.com/dp/{C.group(1)}"
	return urllib.parse.urlunparse((A.scheme,A.netloc,B,'',urllib.parse.urlencode(D),''))
def embedded_target(url):
	for(B,A)in urllib.parse.parse_qsl(urllib.parse.urlparse(url).query):
		if B.lower()in('u','url','murl','u2','dest','destination','redirect','r','lp','dl')and A.startswith('http'):return A
def follow(url,hops=8):
	A=url
	for G in range(hops):
		if not A:return
		C=host(A)
		if not any(C==A or C.endswith('.'+A)for A in REDIRECT_HOSTS):return clean(A)
		D=embedded_target(A)
		if D:A=D;continue
		F,B=get(A)
		if F in(301,302,303,307,308)and B:A=B;continue
		E=re.search('(?:http-equiv=["\']refresh["\'][^>]*url=|location(?:\\.href)?\\s*=\\s*|window\\.location\\.replace\\()\\s*["\']?(https?://[^"\'\\s>)]+)',B or'',re.I)
		if E:A=E.group(1);continue
		return
SEARCHY=re.compile('(/search|/s\\?|/s/|/sr\\?|[?&](q|k|st|keyword|searchTerm|_nkw|term|Ntt|query|d)=|/featured/|CatalogSearch|/browse|/category/|/c/|/collections/[^/]+/?$|/shop/?$|/sale/?$|/deals?/?$|tbm=shop)',re.I)
PRODUCT=re.compile('(/dp/[A-Z0-9]{10}|/gp/product/|/ip/|/itm/|/products?/[^/?#]{3,}|/p/[^?#]{3,}|\\.p\\?|skuId=|/s/[^/]+/\\d{5,}|/offers/[a-z0-9-]{4,}|/shop/product/|/c/product/|/site/[^?]+/\\d{6,}|/[A-Za-z0-9-]{12,}\\.html|/[^/?#]*\\d{6,}[^/?#]*/?(\\?|$)|/A-\\d{6,}|/item/|/buy/|/product\\.)',re.I)
def is_product(url):
	B=url
	if not B or not B.startswith('http'):return False
	C=host(B)
	if is_post(B)or BAD_HOST.search(C)or'google.'in C or DOUBT.search(B):return False
	A=urllib.parse.urlparse(B)
	if A.path in('','/'):return False
	if re.search('/products?/',A.path)or re.search('/(dp|ip|itm)/',A.path)or re.fullmatch('/s/[^/]+/\\d{5,}/?',A.path)or re.search('\\.product\\.\\d+\\.html$',A.path):return True
	return not SEARCHY.search(A.path+('?'+A.query if A.query else''))and bool(PRODUCT.search(A.path+('?'+A.query if A.query else'')))
def similar_for(d):
	if d.get('category')=='flights':return d.get('similar')or None
	A,B=store_search(d,d.get('store')or'');return A or shopping(d)
LAST_HINT={'store':''}
DOUBT=re.compile('(woot\\.com/search|jomashop\\.com/search|ulta\\.com/search|staples\\.com/|fragrancenet\\.com/search|saksfifthavenue\\.com/search|typekit|fonts\\.|videoplayer|\\.(css|js|png|jpe?g|gif|webp)(\\?|$))',re.I)
BAD_HOST=re.compile('(^|\\.)(twitter|x|facebook|youtube|instagram|google|apple\\.news|wp|wordpress|gravatar|videoplayerhub|jwplayer|vimeo|tiktok|pinterest|reddit|threads|bsky|disqus|feedburner|gstatic|cloudfront|doubleclick|typekit|fonts|linkedin|podcasts\\.apple|apps\\.apple|music\\.apple|bing|9to5mac|9to5google|9to5toys|electrek|dronedj|spaceexplored|space\\.com|digitalkeysbox)(\\.|$)|videoplayer|cdn\\.|static\\.|img\\.|\\.(jpg|png|gif|webp)$',re.I)
def og_image(html):B=re.search('<meta[^>]+property=["\\\']og:image["\\\'][^>]+content=["\\\']([^"\\\']+)',html or'')or re.search('<meta[^>]+content=["\\\']([^"\\\']+)["\\\'][^>]+property=["\\\']og:image',html or'');A=unescape_amp(B.group(1))if B else None;return A if A and A.startswith('http')and not re.search('(?i)logo|default|placeholder|share-image',A)else None
def store_link_from_post(post_url):
	D=post_url;LAST_HINT['store']='';LAST_HINT['image']=None;I,A=get(D)
	if I!=200 or not A:return
	LAST_HINT['image']=og_image(A);G=re.search('Get(?:%20|\\s|\\+)Deal(?:%20|\\s|\\+)at(?:%20|\\s|\\+)([A-Za-z0-9&\'.%+ -]{2,40}?)(?:&|\\"|<)',A)
	if G:LAST_HINT['store']=urllib.parse.unquote_plus(G.group(1))
	C=re.findall('href=["\']([^"\']+)["\']',A);C=[urllib.parse.urljoin(D,unescape_amp(A))for A in C];B=host(D);E=[]
	if'slickdeals.net'in B:
		H=re.search('data-aps-asin="([A-Z0-9]{10})"',A)
		if H and(not LAST_HINT['store']or'amazon'in LAST_HINT['store'].lower()or'data-store-slug="amazon"'in A):return'https://www.amazon.com/dp/'+H.group(1)
		return
	elif'dealnews.com'in B:E=[A for A in C if'/lw/click'in A or'/lw/'in A and'click'in A]
	elif'9to5toys.com'in B or'9to5mac.com'in B or'macrumors.com'in B:E=[A for A in C if not is_post(A)and host(A)and not BAD_HOST.search(host(A))]
	for J in E[:4]:
		if time.time()>DEADLINE:return
		F=follow(J)
		if F and not is_post(F):return F
COSTCO_INDEX=os.path.join(ROOT,'costco_index.json')
_costco=None
STOP=set('the a an and or for with of in on to by set pack count ct oz lb in. inch - & x'.split())
def costco_products():
	global _costco
	if _costco is not None:return _costco
	try:
		A=json.load(open(COSTCO_INDEX,encoding='utf-8'))
		if A.get('at','')>time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-86400)):_costco=A['items'];return _costco
	except(FileNotFoundError,json.JSONDecodeError,KeyError):A=None
	B={}
	for E in range(1,6):
		F,C=get(f"https://www.costco.com/sitemap_lw_i_{E:03d}.xml",timeout=30)
		if F!=200 or'<loc>'not in C:break
		for D in re.findall('<loc>(https://www\\.costco\\.com/[^<]+?\\.product\\.\\d+\\.html)</loc>',C):B[D]=re.sub('[^a-z0-9]+',' ',D.rsplit('/',1)[1].split('.product.')[0].lower()).strip()
	if B:_costco=B;json.dump({'at':now_iso(),'items':B},open(COSTCO_INDEX,'w',encoding='utf-8'))
	else:_costco=(A or{}).get('items',{})
	return _costco
def costco_match(title):
	B=re.sub('\\$[\\d,.]+.*$','',title.lower());B=re.sub('(?i)\\b(costco( members?)?|members?|ymmv|in[- ]?club|online|deal|sale|free shipping)\\b',' ',B);B=B.replace('&apos;',"'").replace("'",'');A={A for A in re.sub('[^a-z0-9]+',' ',B).split()if A not in STOP and len(A)>1};C=costco_products()
	if len(A)<2 or not C:return
	global _df
	if not _df:
		for F in C.values():
			for G in set(F.split()):_df[G]=_df.get(G,0)+1
	D={A for A in A if not A.isdigit()and _df.get(A,0)<=max(25,len(C)//300)};H=A&{'toilette','parfum','cologne','elixir','extrait','intense','absolu','supersonic','airwrap'};D|=H
	if len(D)<2:return
	I,J=None,.0
	for(L,F)in C.items():
		E=set(F.replace('apos','').split());M=len(D-E)
		if M>(1 if len(D)>=4 else 0)or not H<=E:continue
		K=len(A&E)/len(A)-.05*len(E-A)
		if K>J:I,J=L,K
	return I
_df={}
def unescape_amp(s):return s.replace('&amp;','&')
STORES={'amazon':'https://www.amazon.com/s?k={q}','woot':'https://www.google.com/search?q=site%3Awoot.com+{q}','best buy':'https://www.bestbuy.com/site/searchpage.jsp?st={q}','bestbuy':'https://www.bestbuy.com/site/searchpage.jsp?st={q}','walmart':'https://www.walmart.com/search?q={q}','target':'https://www.target.com/s?searchTerm={q}','costco':'https://www.costco.com/CatalogSearch?keyword={q}','samsung':'https://www.samsung.com/us/search/searchMain/?searchTerm={q}','apple':'https://www.apple.com/us/search/{q}','b&h':'https://www.bhphotovideo.com/c/search?q={q}','bhphotovideo':'https://www.bhphotovideo.com/c/search?q={q}','newegg':'https://www.newegg.com/p/pl?d={q}','ebay':'https://www.ebay.com/sch/i.html?_nkw={q}',"macy's":'https://www.macys.com/shop/featured/{q}','macys':'https://www.macys.com/shop/featured/{q}','nordstrom rack':'https://www.nordstromrack.com/sr?keyword={q}','nordstrom':'https://www.nordstrom.com/sr?keyword={q}',"kohl's":'https://www.kohls.com/search.jsp?search={q}','kohls':'https://www.kohls.com/search.jsp?search={q}','gamestop':'https://www.gamestop.com/search/?q={q}','sephora':'https://www.sephora.com/search?keyword={q}','ulta':'https://www.google.com/search?q=site%3Aulta.com+{q}','dell':'https://www.google.com/search?q=site%3Adell.com+{q}','lenovo':'https://www.google.com/search?q=site%3Alenovo.com+{q}','home depot':'https://www.homedepot.com/s/{q}',"lowe's":'https://www.lowes.com/search?searchTerm={q}','rei':'https://www.rei.com/search?q={q}','zappos':'https://www.zappos.com/search?term={q}','saks':'https://www.google.com/search?q=site%3Asaksfifthavenue.com+{q}',"bloomingdale's":'https://www.bloomingdales.com/shop/search?keyword={q}','jomashop':'https://www.google.com/search?q=site%3Ajomashop.com+{q}','fragrancenet':'https://www.google.com/search?q=site%3Afragrancenet.com+{q}','lululemon':'https://shop.lululemon.com/search?Ntt={q}','nike':'https://www.nike.com/w?q={q}','adidas':'https://www.adidas.com/us/search?q={q}','microsoft':'https://www.google.com/search?q=site%3Amicrosoft.com+{q}','playstation':'https://www.google.com/search?q=site%3Adirect.playstation.com+{q}','verizon':'https://www.google.com/search?q=site%3Averizon.com+{q}',"sam's club":'https://www.samsclub.com/s/{q}','bjs':'https://www.google.com/search?q=site%3Abjs.com+{q}','p.c. richard':'https://www.google.com/search?q=site%3Apcrichard.com+{q}','staples':'https://www.google.com/search?q=site%3Astaples.com+{q}'}
def store_search(d,store_hint=''):
	D=store_hint;E=d.get('title','');H=(D+' '+E).lower();G=re.search("(?:\\bat|@|from|via)\\s+([a-z0-9&'. ]{2,25}?)(?:\\s*[-–(,!]|\\s+for\\b|\\s+\\$|$)",E.lower());F=sorted(STORES,key=len,reverse=True);B=next((A for A in F if D and A in D.lower()),None)or next((A for A in F if G and A in G.group(1)),None)or next((A for A in F if re.search('(?<![a-z])'+re.escape(A)+'(?![a-z])',H)),None)
	if not B:B=None
	A=re.sub('\\$\\s?[\\d,.]+.*$','',E)
	if B:A=re.sub('(?i)\\b(at|@|from|via)\\s+'+re.escape(B)+'.*$','',A)
	A=re.sub('\\([^)]*\\)|\\[[^]]*\\]',' ',A);A=re.sub('(?i)\\b(ymmv|targeted|in[- ]store|online|free shipping|w/|deal|sale|new|price drop|all[- ]time low)\\b',' ',A);A=re.sub("[^A-Za-z0-9&'.+ -]",' ',A);A=re.sub('\\s+',' ',A).strip()[:80]
	if len(A)<3:return None,None
	if not B:return'https://www.google.com/search?tbm=shop&q='+urllib.parse.quote_plus(A),None
	C=STORES[B];return C.format(q=urllib.parse.quote(A)if'{q}/'in C or C.endswith('{q}')and'/s?'not in C and'?'not in C else urllib.parse.quote_plus(A)),B
ROUTE=re.compile("(?:from\\s+)?(new york(?: city)?|nyc|jfk|ewr|lga|newark)(?:\\s*\\([A-Z]{3}\\))?\\s*(?:to|-|\\u2013|\\u2014|\\u2192|\\u2194|>)\\s*([A-Za-z\\u00c0-\\u017f .,'&()/-]{2,60}?)(?=\\s+(?:for|from|in|on|only|starting|\\$)|\\s*[.$:|!]|\\s+[\\u2013-]\\s|$)",re.I)
MONTHS={B:A+1 for(A,B)in enumerate(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'])}
MON='(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)'
SAMPLE=re.compile(MON+'\\.?\\s+(\\d{1,2})(?:st|nd|rd|th)?\\s*(?:[-\\u2013\\u2014]|to|through)\\s*(?:'+MON+'\\.?\\s+)?(\\d{1,2})(?:st|nd|rd|th)?,?\\s*(20\\d\\d)?',re.I)
def page_text(html):A=html;A=re.sub('(?is)<(script|style|noscript)[^>]*>.*?</\\1>',' ',A);A=re.sub('(?i)<br\\s*/?>|</(p|li|div|h\\d)>','\n',A);from html import unescape as B;return B(re.sub('<[^>]+>',' ',A))
BLOCKED=set()
def polite_host(url):
	A=host(url)
	if A in BLOCKED:return False
	if'theflightdeal.com'in A and int(time.time()//300)%12!=0:return False
	return True
def flight_dates(post_url):
	I=post_url;L,M=get(I)
	if L in(403,429,503,0):BLOCKED.add(host(I));return
	if L!=200 or not M:return{}
	A=re.sub('[ \\t\\xa0]+',' ',page_text(M));B={};N=re.search('(?i)(valid for travel|travel (?:dates?|period|window)|dates?|travel)\\s*(?:is|are|:)?\\s*((?:in|from|between|during)?[^\\n.]{0,10}'+MON+'[^\\n.]{0,90})',A)
	if N:B['window']=re.sub('\\s+',' ',N.group(2)).strip(' :-')[:110]
	O=re.search('(?i)sample (?:travel )?dates?|example dates?|dates? (?:found|available|seen)|e\\.g\\.',A);G=SAMPLE.search(A,O.end())if O else None
	if not G and'slickdeals.net'in I:U=A[A.find('Deal Details'):]if'Deal Details'in A else A;G=SAMPLE.search(U[:6000])
	if G:
		V,W,P,X,D=G.groups();E=MONTHS[V[:3].lower()];J=MONTHS[P[:3].lower()]if P else E;C=time.gmtime();K=int(D)if D else C.tm_year if E>=C.tm_mon else C.tm_year+1;Q=K+(1 if J<E else 0)
		if D and J<E:K-=1;Q=int(D)
		R=f"{K:04d}-{E:02d}-{int(W):02d}"
		if R>=time.strftime('%Y-%m-%d',time.gmtime()):B['depart']=R;B['return']=f"{Q:04d}-{J:02d}-{int(X):02d}"
	S=re.search('(?i)valid for travel\\s+((?:from|in|between|during)?[^\\n]{5,200}?)(?:\\.|\\n|$)',A)
	if S:B['window']=re.sub('\\s+',' ',S.group(1)).strip(' :-')[:140]
	F=re.search('(?i)must (?:be )?purchase[d]?[^.\\n]{0,80}?\\bby\\s+'+MON+'\\.?\\s+(\\d{1,2})(?:st|nd|rd|th)?(?:,?\\s*(20\\d\\d))?',A)
	if F:C=time.gmtime();T=MONTHS[F.group(1)[:3].lower()];D=int(F.group(3))if F.group(3)else C.tm_year if T>=C.tm_mon-1 else C.tm_year+1;B['buy_by']=f"{D:04d}-{T:02d}-{int(F.group(2)):02d}"
	H=cheap_dates(A)
	if H:
		B['cheap_dates']=H
		if'depart'not in B:B['depart'],B['return']=H[0],H[0]
	return B
DATE1=re.compile('(?i)\\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\\.?\\s+(\\d{1,2})(?:st|nd|rd|th)?,?\\s+(20\\d\\d)\\b')
def cheap_dates(text):
	E=time.strftime('%Y-%m-%d',time.gmtime());A=[]
	for D in re.finditer('(?i)(?:sample (?:travel )?dates?|departure dates?|travel dates?|\\bdates?)\\s*:',text):
		F=text[D.end():D.end()+600]
		for B in DATE1.finditer(F):
			C=f"{int(B.group(3)):04d}-{MONTHS[B.group(1)[:3].lower()]:02d}-{int(B.group(2)):02d}"
			if C>=E and C not in A:A.append(C)
		if A:break
	return sorted(A)[:10]
def shopping(d):A=re.sub('\\$\\s?[\\d,.]+.*$','',d.get('title',''));A=re.sub('\\([^)]*\\)|\\[[^]]*\\]',' ',A);A=re.sub('\\s+',' ',A).strip()[:80];return'https://www.google.com/search?tbm=shop&q='+urllib.parse.quote_plus(A)
def verified(url,d):
	A=url
	if'google.com/'in A:return A
	B,C=get(A);return None if B in(404,410)else A
def flight_parts(d):
	F=re.sub('\\b(St|Ste|Mt|Ft|Pt)\\.','\\1',d.get('title',''));D=ROUTE.search(F)
	if not D:return
	G=flights.HOME.get(D.group(1).lower(),'NYC');C=re.sub('\\s+(round[- ]?trip|r/?t|nonstop|non-stop|airfares?|fares?|flights?|on|with|w/|in|for|from|starting|only|deal|sale|basic|economy|business|first|premium|\\d.*)\\b.*$','',D.group(2),flags=re.I);C=C.strip(' ,.-/');E=flights.code_for(D.group(2))or flights.code_for(C);A,B=d.get('depart'),d.get('return')
	if A and A<time.strftime('%Y-%m-%d',time.gmtime(time.time()+86400)):A=B=None
	if not A:
		A,B=flights.window_dates(f"{d.get("window","")} {d.get("title","")}")
		if A:d['picked']=True
	if not A:A,B=flights.window_dates(time.strftime('%b',time.gmtime(time.time()+3024000)));d['picked']=True
	A,B=flights.fix_trip(E or C,A,B);d['depart'],d['return']=A,B;return G,E or C,A,B
def flight_link(d):
	C=flight_parts(d)
	if not C:d['exact']=False;d['similar']=_flight_link_plain(d);return d['similar']
	B,A,D,E=C;d['fcode']=[B,A]if re.fullmatch('[A-Z]{3}',A or'')else[B,None];d['exact']=True;d['similar']=flights.google_flights(B,A)
	if re.fullmatch('[A-Z]{3}',A or''):return flights.google_flights(B,A,D,E)
	return flights.google_flights(B,A,D,E)
def _flight_link_plain(d):A=re.sub('\\$\\s?[\\d,]+.*$','',d.get('title','')).strip(' -–—:|');A=re.sub('(?i)\\b(round[- ]?trip|nonstop|r/?t|from only|for only|only)\\b','',A);return'https://www.google.com/travel/flights?q='+urllib.parse.quote('Flights '+A.strip())
def recheck(d):
	C=d.get('source_url')if is_post(d.get('source_url',''))else d['url']if is_post(d.get('url',''))else None
	if C and'slickdeals.net'in host(C)or C and'dealnews.com'in host(C):
		B,D=get(C)
		if B in(404,410):return'GONE'
		if B==200:
			E=D[:200000]
			if GONE_POST.search(E):return'GONE'
			return'LIVE'
	A=d.get('url','')
	if A and'google.com/'not in A and re.search('search|/s\\?|/sr\\?|[?&](q|k|keyword|st|term|query|_nkw)=|/featured/',A,re.I):
		B,F=get(A)
		if B in(404,410):return'DEADLINK'
	if A and not is_post(A)and d.get('category')!='flights'and not re.search('search|/s\\?|/sr\\?|[?&](q|k|keyword|st|term|query|_nkw)=|/featured/',A,re.I):
		B,D=get(A)
		if B in(404,410):return'GONE'if d.get('store_reader')else'DEADPRODUCT'
		if B==200 and D:
			if GONE_STORE.search(D)and not IN_STOCK.search(D):return'GONE'
			return'LIVE'
	return'UNKNOWN'
def main():
	M=json.load(open(CONFIG,encoding='utf-8'));v=[A.lower()for A in M.get('junk_words',[])];B=False;D={}
	for E in FILES:
		try:D[E]=json.load(open(E,encoding='utf-8'))
		except(FileNotFoundError,json.JSONDecodeError):D[E]=[]
	F=V=d=0;from watcher import first_price as w,was_price as x,is_roundup as y,has_any as P,ITEM_WORDS as e,SCENT_WORDS as f,is_watch as z,guess_category as A0,is_home;g=[int(B.group(1))for C in D.values()for A in C for D in(A.get('url')or'',A.get('source_url')or'')for B in[re.search('slickdeals\\.net/[fe]/(\\d{6,})',D)]if B];h=max(g)if g else 0
	def i(d):A=re.search('slickdeals\\.net/[fe]/(\\d{6,})',(d.get('url')or'')+' '+(d.get('source_url')or''));return int(A.group(1))if A else 10**9
	Q={}
	for I in D.values():
		for A in I:
			L=product_key(A)
			if L and(L not in Q or(i(A),A.get('found_at',''))>(i(Q[L]),Q[L].get('found_at',''))):Q[L]=A
	for(E,I)in D.items():
		R=[]
		for A in I:
			G=A.get('title')or'';S=re.search('slickdeals\\.net/[fe]/(\\d{6,})',(A.get('url')or'')+' '+(A.get('source_url')or''))
			if S and h:
				j=(h-int(S.group(1)))/SD_THREADS_PER_DAY
				if j>MAX_SD_AGE_DAYS:F+=1;B=True;continue
				k=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-j*86400))
				if not A.get('posted_at')or A['posted_at']>k:A['posted_at']=k;B=True
			if M.get('accessory_re')and A.get('category')!='flights'and re.search(M['accessory_re'],G[:200],re.I)and not P(G,M.get('luxury_words',[])):F+=1;B=True;continue
			if not A.get('store_reader')and re.search('amazon\\.com/(?:[^/?#]+/)?(?:dp|gp/product)/\\d{9}[\\dX](?![A-Z0-9])',A.get('url',''),re.I):F+=1;B=True;continue
			if not A.get('exact')and re.search('(^|\\.)(bing\\.com|googlesyndication\\.com|doubleclick\\.net)$',host(A.get('url',''))):F+=1;B=True;continue
			if'amazon.com'in host(A.get('url',''))and not A.get('store_reader')and re.search('[?&]smid=(?!ATVPDKIKX0DER\\b)[A-Z0-9]{8,}',A.get('url','')):F+=1;B=True;continue
			if A.get('category')!='flights'and unverified_too_old(A):F+=1;B=True;continue
			if A.get('category')=='flights'and GADGET.search(G)and re.search('\\$\\s?\\d',G):
				A['category'],B='tech',True
				for L in('depart','return','window','picked','cheap_dates','date_links','fcode'):A.pop(L,None)
				if A.get('source_url')and'google.com/travel'in A.get('url',''):A['url']=A['source_url']
				A.pop('link_tried3',None);A.pop('link_tried4',None)
			elif A.get('category')=='flights'and not_a_flight_deal(A):F+=1;B=True;continue
			if'amazon.com'in host(A.get('url',''))and not A.get('store_reader')and(A.get('posted_at')or A.get('found_at')or'9')<time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-AMAZON_MAX_HOURS*3600)):F+=1;B=True;continue
			if A.get('category')=='flights'and flight_is_stale(A):F+=1;B=True;continue
			l=product_key(A)
			if l and Q.get(l)is not A:F+=1;B=True;continue
			if'$'in G:
				O,N=w(G),x(G)
				if O is not None and O!=A.get('price'):A['price']=O;B=True
				if N and O and N>O and not A.get('was'):A['was']=N;A['pct']=A.get('pct')or round((1-O/N)*100);B=True
			if A.get('category')=='watches'and not A.get('store_reader')and not z(G,M):A['category']=A0(G,{'category':'everything'},M);B=True
			if A.get('category')in('everything','amazon','tech')and is_home(G):A['category']='home';B=True
			m=y(G,M)
			if bool(A.get('roundup'))!=m:A['roundup']=m;B=True
			if A.get('category')=='fragrance'and P(G,e)and not P(G,f):A['category']='fashion';B=True
			elif A.get('category')=='fashion'and P(G,f)and not P(G,e):A['category']='fragrance';B=True
			C=(A.get('title')or'').lower()
			if any(re.search('(?<![a-z0-9])'+re.escape(A)+'(?![a-z0-9])',C)for A in v)or ACCESSORY.search(C)and not REAL_PRODUCT.search(C)or(GAME.search(C)or PLATFORM.search(C))and not HARDWARE.search(C)or CHEAP_JEWELRY.search(C):F+=1;B=True;continue
			if A.get('category')=='flights'and re.search('\\b(hotel|resort|/double|/night|hostel)\\b',C):F+=1;B=True;continue
			if A.get('category')=='watches'and any(A in C for A in SMARTWATCH):A['category']='tech';B=True
			R.append(A)
		D[E]=R
	n=lambda d:((d.get('category')=='flights')==bool(TFD_TITLE.search(d.get('title',''))or d.get('tp')),bool(d.get('exact')),d.get('checked_at')or'',d.get('found_at')or'');T={}
	for I in D.values():
		for A in I:
			if A.get('id')and(A['id']not in T or n(A)>n(T[A['id']])):T[A['id']]=A
	for(E,I)in D.items():
		R,o=[],set()
		for A in I:
			if A.get('id')and(T.get(A['id'])is not A or A['id']in o):F+=1;B=True;continue
			o.add(A.get('id'));R.append(A)
		D[E]=R
	for I in D.values():
		for A in I:
			C=A.get('title','')
			if A.get('category')!='flights'and re.search('\\$\\s?\\d',C)and FARE_WORDS.search(C)and re.search('(?i)\\b(new york|nyc|jfk|ewr|lga|newark)\\b',C)and not GADGET.search(C)and re.search('(?i)roundtrip, including all taxes|airfares?|\\bfares?\\b|non-?stop|vice versa',C):A['category'],A['route_fixed2'],B='flights',False,True
	K=[B for A in D.values()for B in A]
	for A in K:
		S=re.search('camelcamelcamel\\.com/(?:[^/]+/)?product/([A-Z0-9]{10})',A.get('url',''),re.I)
		if S:A['source_url'],A['url'],B=A['url'],'https://www.amazon.com/dp/'+S.group(1).upper(),True
	for A in K:
		if A.get('source_url')and(BAD_HOST.search(host(A.get('url','')))or DOUBT.search(A.get('url',''))):A['url'],B=A['source_url'],True;A.pop('link_tried2',None);A.pop('link_tried3',None)
	for A in K:
		if A.get('category')=='flights'and not A.get('dates_tried6')and time.time()<DEADLINE:
			J=A.get('source_url')or(A['url']if is_post(A.get('url',''))else None)
			if(not J or'news.google.com'in J)and TFD_TITLE.search(A.get('title','')):
				if not polite_host('https://www.theflightdeal.com/'):continue
				J=tfd_post(A['title'])
				if J is False:continue
				if J:A['source_url']=J
			if J and'news.google.com'not in J:
				if not polite_host(J):continue
				W=flight_dates(J)
				if W is None and A.get('dates_fail',0)<24:A['dates_fail']=A.get('dates_fail',0)+1;B=True;continue
				if W:
					for L in('depart','return','window','picked','cheap_dates','date_links','buy_by'):A.pop(L,None)
					A.update(W);A['route_fixed2']=False
			A['dates_tried3']=A['dates_tried4']=A['dates_tried5']=A['dates_tried6']=True;B=True
	for A in K:
		if A.get('category')=='flights'and A.get('window'):
			N=tidy_window(A['window'])
			if N!=A['window']:A['window'],B=N,True
	p=lambda d:re.sub('[^a-z0-9$]+',' ',re.sub('(?i)\\s*[-\\u2013\\u2014]\\s*the flight deal.*$','',d.get('title','')).lower()).strip()[:90];A1={p(A):A for A in K if A.get('category')=='flights'and A.get('depart')and not A.get('picked')}
	for A in K:
		C=A1.get(p(A))
		if A.get('category')=='flights'and C is not None and C is not A and(not A.get('depart')or A.get('picked')):A.update(depart=C['depart'],**{'return':C.get('return'),'window':C.get('window')});A.pop('picked',None);A['route_fixed2'],B=False,True
	for A in K:
		if A.get('category')=='flights'and(not A.get('route_fixed2')or is_post(A.get('url',''))):
			if is_post(A.get('url',''))and not A.get('source_url'):A['source_url']=A['url']
			A['url'],A['route_fixed2'],B=flight_link(A),True,True;X=[]
			for Y in A.get('cheap_dates')or[]:A2=dict(A,depart=Y,**{'return':Y});X.append({'day':Y,'url':flight_link(A2)})
			if X:A['date_links']=X
	for A in K:
		if'costco.com/'in A.get('url','')and not A.get('costco_tried2')and time.time()<DEADLINE and('CatalogSearch'in A['url']or'.product.'in A['url']):
			A['costco_tried']=A['costco_tried2']=B=True;q=costco_match(A.get('title',''));r=A['url']if'CatalogSearch'in A['url']else A.get('similar')if'CatalogSearch'in(A.get('similar')or'')else'https://www.costco.com/CatalogSearch?keyword='+urllib.parse.quote_plus(re.sub('\\$.*$','',A.get('title',''))[:80])
			if q:A['similar'],A['url'],A['exact']=r,q,True
			elif'CatalogSearch'not in A['url']:A['url'],A['exact']=r,False
	Z=0
	for A in sorted(K,key=lambda d:d.get('found_at',''),reverse=True):
		if Z>=40 or time.time()>DEADLINE:break
		J=A.get('source_url')if is_post(A.get('source_url',''))else None
		if A.get('image')or A.get('pic_tried')or not J or A.get('category')=='flights':continue
		A['pic_tried'],B,Z=True,True,Z+1;A3,A4=get(J)
		if A3==200:
			s=og_image(A4)
			if s:A['image']=s
	t=[A for A in K if is_post(A.get('url',''))and not A.get('link_tried3')or not A.get('link_tried4')and'slickdeals.net/f/'in(A.get('source_url')or'')and A.get('category')!='flights'and not is_product(A.get('url',''))];t.sort(key=lambda d:d.get('found_at',''),reverse=True)
	for A in t[:LINK_FIXES_PER_SCAN]:
		if time.time()>DEADLINE:break
		A['link_tried3']=A['link_tried4']=True;B=True
		if not is_post(A.get('url','')):A['url']=A['source_url']
		if A.get('category')=='flights':A['source_url'],A['route_fixed2']=A['url'],True;A['url']=flight_link(A);V+=1;continue
		H=None
		if A.get('store_url'):H=follow(A['store_url'])or(A['store_url']if not is_post(A['store_url'])else None)
		H=H or store_link_from_post(A['url'])
		if not H and('costco'in(LAST_HINT.get('store')or'').lower()or re.search('(?i)\\bcostco\\b',A.get('title',''))):H=costco_match(A.get('title',''))
		if LAST_HINT.get('image')and not A.get('image'):A['image']=LAST_HINT['image']
		if not H:H,_=store_search(A,LAST_HINT['store'])
		if H and is_product(H):H=verified(H,A)
		if H:
			A['source_url'],A['url']=A['url'],H;V+=1
			if not A.get('store'):A['store']=host(H).split('.')[-2].title()if'.'in host(H)else None
	for A in K:
		if A.get('category')=='flights'or A.get('store_reader'):continue
		a=is_product(A.get('url',''))
		if not a and not is_post(A.get('url',''))and A.get('url')and not A.get('similar'):A['similar']=A['url']
		u=A.get('similar')or similar_for(A)
		if A.get('exact')!=a or A.get('similar')!=u:A['exact'],A['similar'],B=a,u,True
	b=set();A5=sorted(K,key=lambda d:max(d.get('checked_at')or'',d.get('tried_at')or''))
	for A in A5[:RECHECKS_PER_SCAN]:
		if time.time()>DEADLINE:break
		U=recheck(A)
		if U=='DEADLINK':A['similar']=shopping(A);A['checked_at']=now_iso();B=True;continue
		if U=='DEADPRODUCT':
			A['similar']=A.get('similar')or similar_for(A)
			if A.get('source_url'):A['url']=A['source_url']
			A['exact'],A['checked_at'],B=False,now_iso(),True;continue
		if U=='GONE':b.add(A['id'])
		elif U=='LIVE':A['checked_at']=now_iso();d+=1
		else:A['tried_at']=now_iso()
		B=True
	if b:
		for E in D:A6=len(D[E]);D[E]=[A for A in D[E]if A['id']not in b];F+=A6-len(D[E])
	if B:
		for(E,I)in D.items():
			if not I and not os.path.exists(E):continue
			I.sort(key=lambda d:d.get('found_at',''))
			if E.endswith('hunted.json'):I.reverse()
			with open(E,'w',encoding='utf-8')as c:json.dump(I,c,indent=1,ensure_ascii=False)
		with open(os.path.join(ROOT,'status.json'),'w')as c:json.dump({'last_run':now_iso()},c)
	print(f"cleanup: store links fixed {V}, re-checked live {d}, removed {F}")
if __name__=='__main__':main()