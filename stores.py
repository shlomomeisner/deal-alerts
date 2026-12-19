#!/usr/bin/env python3
import hashlib,html,json,os,re,sys,time,urllib.error,urllib.parse,urllib.request
ROOT=os.path.dirname(os.path.abspath(__file__))
CONFIG=os.path.join(ROOT,'config.json')
DEALS=os.path.join(ROOT,'deals.json')
STATUS=os.path.join(ROOT,'stores.json')
BROWSER='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
DEADLINE=time.time()+210
READERS_PER_SCAN=10
CHECKS_PER_SCAN=12
MAX_PER_STORE=40
FAILS_TO_OFF=6
DEAD_RATIO_OFF=.3
RETRY_AFTER=86400
STALE_AFTER=259200
DEFAULT_READERS=[{'name':'Alo Yoga','kind':'shopify','domain':'www.aloyoga.com','category':'fashion'},{'name':'Touch of Modern','kind':'shopify','domain':'touchofmodern.com','min_pct':25,'sellers':True,'collections':['designer-sunglasses','bvlgari-tag-heuer-omega-more-pre-owned-luxury-watches','breitling-pre-owned-luxury-swiss-watches','bottega-veneta-prada-fendi-more-pre-owned-designer-bags','cartier-chopard-bvlgari-more-pre-owned-designer-jewelry','designer-scents-in-smaller-sizes','apparel-tomo']},{'name':'Ksubi','kind':'shopify','domain':'ksubi.com','category':'fashion'},{'name':'Represent','kind':'shopify','domain':'representclo.com','category':'fashion'},{'name':'Taylor Stitch','kind':'shopify','domain':'www.taylorstitch.com','category':'fashion'},{'name':'Outerknown','kind':'shopify','domain':'www.outerknown.com','category':'fashion'},{'name':'Frame','kind':'shopify','domain':'frame-store.com','category':'fashion'},{'name':'Noah','kind':'shopify','domain':'noahny.com','category':'fashion'},{'name':'John Elliott','kind':'shopify','domain':'www.johnelliott.com','category':'fashion'},{'name':'Quay','kind':'shopify','domain':'www.quay.com','category':'fashion'},{'name':'MVMT','kind':'shopify','domain':'www.mvmt.com','category':'watches'},{'name':'Marine Layer','kind':'shopify','domain':'www.marinelayer.com','category':'fashion'},{'name':'Psycho Bunny','kind':'shopify','domain':'www.psychobunny.com','category':'fashion'},{'name':'Faherty','kind':'shopify','domain':'fahertybrand.com','category':'fashion'},{'name':'Allbirds','kind':'shopify','domain':'www.allbirds.com','category':'fashion'},{'name':'Kith','kind':'shopify','domain':'kith.com','category':'fashion'},{'name':'Fear of God','kind':'shopify','domain':'fearofgod.com','category':'fashion'},{'name':'Aimé Leon Dore','kind':'shopify','domain':'www.aimeleondore.com','category':'fashion'},{'name':'Amiri','kind':'shopify','domain':'www.amiri.com','category':'fashion'},{'name':'Stüssy','kind':'shopify','domain':'www.stussy.com','category':'fashion'},{'name':'Nike','kind':'nike','url':'https://www.nike.com/w/sale-3yaep','category':'fashion','min_pct':25},{'name':'Shopbop','kind':'shopbop','url':'https://www.shopbop.com/sale/br/v=1/13594.htm','category':'fashion','min_pct':25},{'name':'Ulta','kind':'ulta','url':'https://www.ulta.com/promotion/sale','category':'fragrance','min_pct':25},{'name':'Nordstrom Rack','kind':'rack','url':'https://www.nordstromrack.com/clearance','min_pct':50},{'name':"Nordstrom Rack: Tod's",'kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=tods','brand':"Tod's",'min_pct':25},{'name':'Nordstrom Rack: Stefano Ricci','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=stefano-ricci','brand':'Stefano Ricci','min_pct':25},{'name':'Nordstrom Rack: UGG','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=ugg','brand':'UGG','min_pct':25},{'name':'Nordstrom Rack: Cole Haan','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=cole-haan','brand':'Cole Haan','min_pct':25},{'name':'Nordstrom Rack: MacKenzie-Childs','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=mackenzie-childs','brand':'MacKenzie-Childs','min_pct':25},{'name':'Nordstrom Rack: Gucci','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=gucci','brand':'Gucci','min_pct':25},{'name':'Nordstrom Rack: Ferragamo','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=ferragamo','brand':'Ferragamo','min_pct':25},{'name':'Nordstrom Rack: Ray-Ban','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=ray-ban','brand':'Ray-Ban','min_pct':25},{'name':'Nordstrom Rack: Burberry','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=burberry','brand':'Burberry','min_pct':25},{'name':'Nordstrom Rack: Saint Laurent','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=saint-laurent','brand':'Saint Laurent','min_pct':25},{'name':'Nordstrom Rack: Tom Ford','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=tom-ford','brand':'Tom Ford','min_pct':25},{'name':'Nordstrom Rack: Versace','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=versace','brand':'Versace','min_pct':25},{'name':'Nordstrom Rack: Valentino','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=valentino','brand':'Valentino','min_pct':25},{'name':'Nordstrom Rack: Alexander McQueen','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=alexander-mcqueen','brand':'Alexander McQueen','min_pct':25},{'name':'Nordstrom Rack: Givenchy','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=givenchy','brand':'Givenchy','min_pct':25},{'name':'Nordstrom Rack: Balenciaga','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=balenciaga','brand':'Balenciaga','min_pct':25},{'name':'Mackage','kind':'shopify','domain':'www.mackage.com','category':'fashion','min_pct':25,'name_items':True},{'name':'Rudsak','kind':'shopify','domain':'www.rudsak.com','category':'fashion','min_pct':25,'name_items':True},{'name':'Aviator Nation','kind':'shopify','domain':'www.aviatornation.com','category':'fashion','min_pct':20,'name_items':True},{'name':'Moose Knuckles','kind':'shopify','domain':'www.mooseknucklescanada.com','category':'fashion','min_pct':25,'name_items':True,'collections':['sale']},{'name':'KOIO','kind':'shopify','domain':'www.koio.co','category':'fashion','min_pct':25,'sellers':True},{'name':'Velasca','kind':'shopify','domain':'www.velasca.com','category':'fashion','min_pct':25},{'name':'Cole Haan','kind':'shopify','domain':'www.colehaan.com','category':'fashion','min_pct':40},{'name':"Rothy's",'kind':'shopify','domain':'www.rothys.com','category':'fashion','min_pct':25},{'name':'Steve Madden','kind':'shopify','domain':'www.stevemadden.com','category':'fashion','min_pct':40},{'name':'Naadam','kind':'shopify','domain':'www.naadam.co','category':'fashion','min_pct':30},{'name':'Sunspel','kind':'shopify','domain':'www.sunspel.com','category':'fashion','min_pct':30},{'name':'UNTUCKit','kind':'shopify','domain':'www.untuckit.com','category':'fashion','min_pct':30},{'name':'Glossier','kind':'shopify','domain':'www.glossier.com','category':'fragrance','min_pct':25},{'name':'Birdies','kind':'shopify','domain':'www.birdies.com','category':'fashion','min_pct':30,'gender':'women'},{'name':'Sarah Flint','kind':'shopify','domain':'www.sarahflint.com','category':'fashion','min_pct':40,'gender':'women'},{'name':'Wolf & Shepherd','kind':'shopify','domain':'www.wolfandshepherd.com','category':'fashion','min_pct':30},{'name':'Taft','kind':'shopify','domain':'taftclothing.com','category':'fashion','min_pct':30},{'name':'Frank And Oak','kind':'shopify','domain':'www.frankandoak.com','category':'fashion','min_pct':30,'sellers':True},{'name':'HexClad','kind':'shopify','domain':'hexclad.com','category':'home','min_pct':30},{'name':'Our Place','kind':'shopify','domain':'fromourplace.com','category':'home','min_pct':30},{'name':'Levoit','kind':'shopify','domain':'levoit.com','category':'home','min_pct':30},{'name':'Brooklinen','kind':'shopify','domain':'www.brooklinen.com','category':'home','min_pct':30},{'name':'Ember','kind':'shopify','domain':'ember.com','category':'home','min_pct':30},{'name':'Boy Smells','kind':'shopify','domain':'www.boysmells.com','min_pct':30},{'name':'Nordstrom Rack: Stuart Weitzman','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=stuart-weitzman','brand':'Stuart Weitzman','min_pct':25},{'name':'Nordstrom Rack: Longchamp','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=longchamp','brand':'Longchamp','min_pct':25},{'name':'Nordstrom Rack: Marc Jacobs','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=marc-jacobs','brand':'Marc Jacobs','min_pct':25},{'name':'Nordstrom Rack: Tumi','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=tumi','brand':'Tumi','min_pct':25},{'name':'Nordstrom Rack: Kate Spade','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=kate-spade-new-york','brand':'Kate Spade','min_pct':25},{'name':'Nordstrom Rack: Emporio Armani','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=emporio-armani','brand':'Emporio Armani','min_pct':25},{'name':'Nordstrom Rack: Balmain','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=balmain','brand':'Balmain','min_pct':25},{'name':'Nordstrom Rack: Theory','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=theory','brand':'Theory','min_pct':25},{'name':'Touch of Modern: designer ties','kind':'shopify_search','domain':'touchofmodern.com','category':'fashion','min_pct':20,'sellers':True,'queries':['Ferragamo tie','Gucci tie','Hermes tie','Tom Ford tie','Brioni tie','Zegna tie','Thom Browne tie','Versace tie','Burberry tie','Stefano Ricci tie','Kiton tie','Canali tie','Armani tie','Ralph Lauren tie'],'must':"(?i)^(?!.*\\b(?:tie[- ]?(?:neck|front|waist|back|detail|strap|up|dye|sleeve)|blouse|dress|top|shirt|skirt|cardigan|jacket|sweater)\\b)\\b(?:Ferragamo|Gucci|Herm[eè]s|Tom Ford|Brioni|Zegna|Thom Browne|Versace|Burberry|Stefano Ricci|Kiton|Canali|Armani|Dolce|Prada|Valentino|Saint Laurent|Balenciaga|Givenchy|Moschino|Ralph Lauren|Hugo Boss|BOSS|Charvet|Isaia|Drake'?s|Turnbull|Eton|Brunello|Cucinelli|Paul Smith|Lanvin|Dior|Fendi|Etro|Missoni|Marinella)\\b.*\\b(?:neck)?ties?\\b|\\b(?:neck)?ties?\\b.*\\b(?:Ferragamo|Gucci|Herm[eè]s|Tom Ford|Brioni|Zegna|Thom Browne|Versace|Burberry|Stefano Ricci|Kiton|Canali|Armani|Dolce|Prada|Valentino|Saint Laurent|Balenciaga|Givenchy|Moschino|Ralph Lauren|Hugo Boss|BOSS|Charvet|Isaia|Drake'?s|Turnbull|Eton|Brunello|Cucinelli|Paul Smith|Lanvin|Dior|Fendi|Etro|Missoni|Marinella)\\b"},{'name':'Touch of Modern: your brands','kind':'shopify_search','domain':'touchofmodern.com','min_pct':25,'sellers':True,'queries':['Prada','Moncler','Mackage','Gucci','Ferragamo','Ray-Ban','Christian Louboutin','Valentino','Hermes','Alexander McQueen','Canada Goose','Saint Laurent','Burberry','Tom Ford','Lululemon','Stefano Ricci','Louis Vuitton','UGG','Cole Haan','MacKenzie-Childs','Aviator Nation']},{'name':'Woot','kind':'woot','url':'https://sellout.woot.com/','min_pct':40},{'name':'Jomashop','kind':'off','off_reason':'blocks automated reads (bot protection on its product API)'},{'name':'Mr Porter','kind':'off','off_reason':"blocks GitHub's servers (Access Denied on every page)"}]
def now_iso(t=None):return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t or time.time()))
def load(path,default):
	try:
		with open(path,encoding='utf-8')as A:return json.load(A)
	except(FileNotFoundError,json.JSONDecodeError):return default
def get(url,timeout=20,limit=6000000):
	A=url;C=urllib.request.Request(A,headers={'User-Agent':BROWSER,'Accept':'text/html,application/json,*/*','Accept-Language':'en-US,en;q=0.9'})
	try:
		with urllib.request.urlopen(C,timeout=timeout)as B:return B.status,B.geturl(),B.read(limit).decode('utf-8','ignore')
	except urllib.error.HTTPError as D:return D.code,A,''
	except Exception:return 0,A,''
def money(x):
	try:return round(float(str(x).replace(',','').replace('$','')),2)
	except(TypeError,ValueError):return
def did(store,key):return hashlib.sha1(f"store|{store}|{key}".encode()).hexdigest()[:16]
def search_link(reader,title):
	A=reader;B=re.sub('\\s+',' ',re.sub("[^\\w&'. -]",' ',title)).strip()[:70]
	if A['kind']=='shopify':return f"https://{A["domain"]}/search?q="+urllib.parse.quote_plus(B)
	return'https://www.google.com/search?tbm=shop&q='+urllib.parse.quote_plus(B)
def read_shopify(r):
	J,K,P=r['domain'],[],set();S=[f"/collections/{A}/products.json"for A in r.get('collections',[])]or['/products.json'];L=False
	for Q in S:
		for T in(1,2):
			if time.time()>DEADLINE:break
			X,Y,U=get(f"https://{J}{Q}?limit=250&page={T}")
			try:R=json.loads(U)['products']
			except(ValueError,KeyError,TypeError):break
			L=True
			for A in R:
				F=None
				for G in A.get('variants',[]):
					H,I=money(G.get('price')),money(G.get('compare_at_price'))
					if H and I and I>H and G.get('available',True):
						if not F or 1-H/I>1-F[1]/F[2]:F=G,H,I
				if not F or A['handle']in P:continue
				P.add(A['handle']);G,H,I=F;E=(A.get('vendor')or'').strip();B=A.get('title','').strip()
				if'pre-owned'in Q and not re.search('(?i)pre-?owned|used|vintage',B):B=f"Pre-owned {B}"
				if re.fullmatch('[a-z0-9]+(-[a-z0-9]+)+',E)or E.lower().replace(' ','')in J.replace('-',''):E=''
				if E and not r.get('sellers')and E.lower()not in B.lower()and E.lower()not in(r['name'].lower(),J)and not re.search('\\.(com|net)$',E,re.I):B=f"{E} {B}"
				if r.get('name_items'):
					M=(A.get('product_type')or'').strip();C=B.title()if B.isupper()else B
					if r['name'].lower()not in C.lower():C=f"{r["name"]} {C}"
					C=re.sub('\\s*-\\s*[A-Z]{0,2}\\d{5,}\\b','',C)
					if len(B.split())>=3:C=re.sub('(?<=[a-z])-(?=[A-Z])',' – ',C,count=1)
					elif M and M.lower()not in C.lower():C=f"{C} {M}"
					B=C
				V=(A.get('images')or[{}])[0].get('src');N=' '.join([A.get('handle',''),A.get('product_type')or'',' '.join(A.get('tags',[]))if isinstance(A.get('tags'),list)else str(A.get('tags')or'')]).lower();W='kids'if re.search('\\b(kids?|baby|babies|toddlers?|infants?|youth|juniors?|children|childrens)\\b',N)else'women'if re.search("\\b(wom[ae]n'?s?|ladies|female|girls?)\\b",N)else'men'if re.search("\\b(m[ae]n'?s?|male|boys?|unisex)\\b",N)else None;K.append({'key':A['handle'],'title':B,'price':H,'was':I,'gender':W or r.get('gender'),'url':f"https://{J}/products/{A["handle"]}?variant={G["id"]}",'image':V,'tags':' '.join(A.get('tags',[]))if isinstance(A.get('tags'),list)else'','kind_text':A.get('product_type','')})
			if len(R)<250:break
	if L and r.get('currency')and r['currency']!='USD':
		O=usd_rate(r['currency'])
		for D in K:
			if O:D['orig']={'price':D['price'],'was':D['was'],'cur':r['currency']};D['price'],D['was']=round(D['price']*O),round(D['was']*O);D['cur']='USD≈'
			else:D['cur']=r['currency']
	return K if L else None
_RATES={}
def usd_rate(cur):
	A=cur
	if A not in _RATES:
		_RATES[A]=None
		for C in(f"https://api.frankfurter.app/latest?from={A}&to=USD",f"https://open.er-api.com/v6/latest/{A}"):
			try:
				F,G,D=get(C);E=json.loads(D);B=(E.get('rates')or{}).get('USD')
				if B and .1<float(B)<10:_RATES[A]=float(B);break
			except Exception:continue
	return _RATES[A]
def kind_of(it):return' · '.join(A for A in(str(it.get('kind_text')or'').strip(),str(it.get('tags')or'').strip()[:240])if A)[:300]
DECANT=re.compile('(?i)\\b(decants?|samples?|sampler|vials?|atomi[sz]er|perfumes? ?mafia|split)\\b')
SMALL=re.compile('(?i)\\b(?:[1-9]|1[0-5])(?:\\.\\d+)?\\s?ml\\b')
FRAGRANCE=re.compile('(?i)\\b(edp|edt|eau de (?:parfum|toilette|cologne)|parfum|cologne|fragrance|perfume|extrait)\\b')
def read_shopbop(r):
	L,V,E=get(r['url'],timeout=40,limit=8000000)
	if L!=200 or'"products":['not in E:return
	M,G,H=json.JSONDecoder(),[],set()
	for N in re.finditer(re.escape('"products":['),E):
		try:O=M.raw_decode(E,N.end()-1)[0]
		except ValueError:continue
		for P in O:
			A=(P or{}).get('product')or{};I,J=A.get('lowPrice')or{},A.get('retailPrice')or{};C=A.get('productSin')
			if not C or C in H or not I.get('onSale')or A.get('inStock')is False:continue
			H.add(C);Q,R=money(I.get('price')),money(J.get('usdPrice')or J.get('price'));F,D=(A.get('designerName')or'').strip(),(A.get('shortDescription')or'').strip();S=re.sub('[^a-z0-9]+','-',f"{D} {F}".lower()).strip('-')or'item';B=None
			for T in A.get('colors')or[]:
				for K in(T.get('images')or[])[:1]:B=K.get('src')or K.get('url')
				if B:break
			U=str(A.get('gender')or'').lower();G.append({'key':str(C),'gender':'men'if U.startswith('m')else'women','title':f"{F} {D}".strip()if F.lower()not in D.lower()else D,'price':Q,'was':R,'url':f"https://www.shopbop.com/{S}/vp/v=1/{C}.htm",'image':'https:'+B if B and B.startswith('//')else B,'tags':'','kind_text':''})
	return G
ULTA_ITEM=re.compile('"url":"(https:\\\\u002F\\\\u002Fwww\\.ulta\\.com\\\\u002Fp\\\\u002F[^"]+)".{0,4000}?"imageUrl":"([^"]*)".{0,1500}?"brandName":"([^"]*)","productName":"([^"]*)".{0,300}?"listPrice":"\\$([\\d,.]+)","salePrice":"\\$([\\d,.]+)"',re.S)
def read_ulta(r):
	G,N,C=get(r['url'],timeout=40,limit=8000000)
	if G!=200 or'"salePrice"'not in C:return
	D,E=[],set();F=lambda x:x.replace('\\u002F','/').replace('\\u0026','&')
	for H in ULTA_ITEM.finditer(C):
		A,I,J,K,L,M=H.groups();A=F(A);B=(re.search('pimprod\\d+',A)or re.search('[^/?]+(?=\\?|$)',A)).group(0)
		if B in E:continue
		E.add(B);D.append({'key':B,'title':f"{J} {K}".strip(),'price':money(M),'was':money(L),'url':A,'image':F(I)or None,'tags':'','kind_text':''})
	return D
def read_nike(r):
	H,I,J=[r['url']],[],set();G,M,B=get(r['url'],timeout=40,limit=8000000)
	if G!=200 or'"productGroupings"'not in B:return
	for N in re.findall('"displayText":"(?:Men|Women|Kids)"[^{}]{0,400}?"pageUrl":"(https://www\\.nike\\.com/w/[^"]+)"',B)[:3]:H.append(N)
	O=json.JSONDecoder()
	for(P,D)in enumerate(H):
		if P:
			if time.time()>DEADLINE:break
			G,M,B=get(D,timeout=40,limit=8000000)
			if G!=200:continue
		for Q in re.finditer(re.escape('"productGroupings":['),B):
			try:R=O.raw_decode(B,Q.end()-1)[0]
			except ValueError:continue
			for S in R:
				for C in(S or{}).get('products')or[]:
					E,K=C.get('prices')or{},C.get('copy')or{};D=(C.get('pdpUrl')or{}).get('url');F=C.get('productCode')
					if not D or not F or F in J or not E.get('currentPrice')or not E.get('initialPrice'):continue
					J.add(F);A=K.get('subTitle')or'';T='kids'if re.search('(?i)kid|baby|toddler|infant|little|big kids',A)else'women'if re.search('(?i)women',A)else'men'if re.search('(?i)\\bmen',A)else None;L=K.get('title')or'';I.append({'key':F,'title':f"{L} ({A})"if A else L,'price':float(E['currentPrice']),'was':float(E['initialPrice']),'url':D,'gender':T,'image':(C.get('colorwayImages')or{}).get('squarishURL'),'tags':'','kind_text':A})
	return I
def read_rack(r):
	N,P,O=get(r['url'],timeout=30,limit=8000000);F=re.findall('<article\\b.*?</article>',O,re.S)
	if N!=200 or not F:return
	G=[]
	for A in F:
		B=re.search('href="(/s/[^"?]+/\\d+)([^"]*)"',A);H=re.search('[?&](?:amp;)?color=([A-Za-z0-9]+)',B.group(2))if B else None;I=re.search('<h3[^>]*>.*?<a[^>]*>(.*?)</a>',A,re.S);J=re.search('</div><div class="[^"]*">([^<]{2,60})</div><h3',A);K=re.search('Current Price \\$([\\d,.]+)',A);L=re.search('Comparable value \\$([\\d,.]+)',A);M=re.search('<img src="([^"]+)"',A)
		if not(B and I and K and L):continue
		D=html.unescape(re.sub('<[^>]+>','',I.group(1))).strip();E=html.unescape(J.group(1)).strip()if J else'';C=re.search('-(women|men|girls|boys|kids|baby|toddler)/\\d+$',B.group(1));C=C and('women'if C.group(1)=='women'else'men'if C.group(1)=='men'else'kids');G.append({'key':B.group(1).rsplit('/',1)[1],'title':f"{E} {D}".strip()if E and E.lower()not in D.lower()else D,**({'gender':C}if C else{}),'price':money(K.group(1)),'was':money(L.group(1)),'url':'https://www.nordstromrack.com'+B.group(1)+(f"?color={H.group(1)}"if H else''),'image':html.unescape(M.group(1))if M else None})
	return G
def read_shopify_search(r):
	G,M=[],set()
	for P in r.get('queries',[]):
		if time.time()>DEADLINE:break
		E=f"https://{r["domain"]}/search/suggest.json?q={urllib.parse.quote(P)}&resources[type]=product&resources[limit]=10&resources[options][unavailable_products]=hide";Q,R,S=get(E)
		if Q!=200:continue
		try:T=json.loads(S)['resources']['results'].get('products',[])
		except(ValueError,KeyError,TypeError):continue
		for A in T:
			C=A.get('handle')
			if not C or C in M or A.get('available')is False:continue
			M.add(C);H=A.get('image')or(A.get('featured_image')or{}).get('url');I=(A.get('title')or'').strip();E=f"https://{r["domain"]}/products/{C}";N,O=money(A.get('price_min')or A.get('price')),money(A.get('compare_at_price_min'))
			if A.get('price_min')!=A.get('price_max')or A.get('compare_at_price_min')!=A.get('compare_at_price_max'):
				if time.time()>DEADLINE:continue
				U,R,V=get(f"https://{r["domain"]}/products/{C}.js")
				try:J=json.loads(V)['variants']if U==200 else[]
				except(ValueError,KeyError,TypeError):J=[]
				D=None
				for B in J:
					F,K=(B.get('price')or 0)/100,(B.get('compare_at_price')or 0)/100
					if B.get('available')and F and K>F and(not D or 1-F/K>1-D[1]/D[2]):D=B,F,K
				if not D:continue
				B,N,O=D;L=str(B.get('title')or'')
				if L and L.lower()!='default title'and len(J)>1:I=f"{I} – {L}"
				E+=f"?variant={B.get("id")}";H=(B.get('featured_image')or{}).get('src')or H
			G.append({'key':C,'title':I,'price':N,'was':O,'vendor':A.get('vendor',''),'url':E,'image':H,'kind_text':A.get('type',''),'tags':' '.join(A.get('tags',[])or[])})
	return G if G or not r.get('queries')else None
def read_woot(r,have):
	N,O,D=get(r['url']);P=re.findall('<a[^>]+href="(https://[a-z]+\\.woot\\.com/offers/[a-z0-9-]+)[^"]*"[^>]*class="discover-link".*?</a>',D,re.S)
	if N!=200 or not P:return
	E,F=[],0
	for Q in re.finditer('<a[^>]+href="(https://[a-z]+\\.woot\\.com/offers/([a-z0-9-]+))[^"]*"[^>]*class="discover-link"(.*?)</a>',D,re.S):
		G,H,I=Q.groups();J=re.search('discover-link-title">\\s*(.*?)\\s*</div>',I,re.S);K=re.search('<img class="discover-img" src="([^"]+)"',I)
		if not J:continue
		A={'key':H,'title':html.unescape(J.group(1)).strip(),'url':G,'image':K.group(1)if K else None};B=have.get(did(r['name'],H))
		if B:A.update(price=B.get('price'),was=B.get('was'))
		elif F<10 and time.time()<DEADLINE:
			F+=1;R,O,C=get(G);L=re.search('"ListPrice"\\s*:\\s*"?\\$?([\\d.]+)',C);M=re.search('"SalePrice"\\s*:\\s*"?\\$?([\\d.]+)',C)
			if not(L and M)or re.search('"IsSoldOut"\\s*:\\s*true',C):continue
			A.update(price=money(M.group(1)),was=money(L.group(1)))
		else:continue
		E.append(A)
	return E
def check_link(d,reader):
	B=reader;C=d.get('url','')
	if B['kind']=='shopify':
		E=re.search('/products/([^/?#]+)',C)
		if not E:return'UNKNOWN'
		A,F,D=get(f"https://{B["domain"]}/products/{E.group(1)}.js")
		if A in(404,410):return'DEAD'
		if A!=200:return'UNKNOWN'
		try:G=json.loads(D)
		except ValueError:return'UNKNOWN'
		H=any((A.get('compare_at_price')or 0)>(A.get('price')or 0)and A.get('available')for A in G.get('variants',[]))
		if not H:return'DEAD'
		A,I,F=get(C)
		if A in(404,410)or A==200 and'/products/'not in I:return'DEAD'
		return'LIVE'if A==200 else'UNKNOWN'
	if B['kind']=='woot':
		A,F,D=get(C)
		if A in(404,410)or re.search('"IsSoldOut"\\s*:\\s*true',D):return'DEAD'
		return'LIVE'if A==200 else'UNKNOWN'
	return'UNKNOWN'
def main():
	K=load(CONFIG,{});sys.path.insert(0,ROOT);from watcher import guess_category as n,evaluate as o,notify as p;U=K.get('store_readers')or DEFAULT_READERS;N=load(STATUS,{});F=N.setdefault('readers',{});E=load(DEALS,[]);O={A['id']:A for A in E};f=time.time();V,g,W=0,[],0;h=set();X=set();Y=[]
	for B in U:
		D=F.setdefault(B['name'],{'on':B['kind']!='off','fails':0,'checks':[]})
		if B['kind']=='off':D.update(on=False,off_reason=B.get('off_reason','off'));continue
		if not D.get('on')and f-D.get('off_at',0)<RETRY_AFTER:continue
		Y.append(B)
	Y.sort(key=lambda r:F[r['name']].get('read_at',''));Z=Y[:READERS_PER_SCAN];q=[A.lower()for A in K.get('junk_words',[])]
	for B in Z:
		if time.time()>DEADLINE:break
		D=F[B['name']];r={C:A for(C,A)in O.items()if A.get('store_reader')==B['name']}
		try:I=read_woot(B,r)if B['kind']=='woot'else{'shopify':read_shopify,'rack':read_rack,'shopify_search':read_shopify_search,'shopbop':read_shopbop,'ulta':read_ulta,'nike':read_nike}[B['kind']](B)
		except Exception as a:print('WARN store',B['name'],a);I=None
		D['read_at']=now_iso()
		if I is None:
			D['fails']=D.get('fails',0)+1
			if D['fails']>=FAILS_TO_OFF and D.get('on'):D.update(on=False,off_at=time.time(),off_reason=f"stopped answering ({D["fails"]} reads in a row)");print(f"store {B["name"]}: switched OFF — {D["off_reason"]}")
			elif not D.get('on'):D['off_at']=time.time()
			continue
		if not D.get('on'):print(f"store {B["name"]}: back ON")
		D.update(on=True,fails=0,last_ok=now_iso(),items=len(I));D.pop('off_reason',None);s=B['kind']=='rack'and B.get('brand')or B['kind']=='shopbop'or B['kind']=='shopify'and len(I)<480
		if s and I:
			t={did(B['name'],A['key'])for A in I}
			for A in E:
				if A.get('store_reader')!=B['name']:continue
				if A['id']in t:A.pop('missing',None)
				else:
					A['missing']=A.get('missing',0)+1
					if A['missing']>=2:X.add(A['id'])
		u=B.get('min_pct',30);P=[]
		for C in I:
			if not(C.get('price')and C.get('was')and C['was']>C['price']):continue
			G=round((1-C['price']/C['was'])*100);H=C['title'].lower()
			if re.search('\\b(test(ing)?|sample|gift ?card|e-?gift|donation|shipping protection|route)\\b',H)or C['price']<5:continue
			v=' '.join(str(C.get(A)or'')for A in('vendor','kind_text','tags','url')).lower()
			if DECANT.search(H)or DECANT.search(v)or FRAGRANCE.search(H)and SMALL.search(H)and G>=50:
				if did(B['name'],C['key'])in O:X.add(did(B['name'],C['key']))
				continue
			if G<u or G>95 or any(re.search('(?<![a-z0-9])'+re.escape(A)+'(?![a-z0-9])',H)for A in q):continue
			if B.get('brand')and not re.search('(?<![a-z])'+re.escape(B['brand'].lower()).replace('\\-','-?')+'(?![a-z])',H):continue
			if B.get('must')and not re.search(B['must'],C['title']):continue
			if B['kind']=='shopify_search'and not any(A.lower().replace('-','').split()[-1]in H.replace('-','')for A in B.get('queries',[])):continue
			if B['kind']=='rack'and not B.get('brand')and G<70 and not any(A.lower()in H for A in K.get('luxury_brands',[])+K.get('fashion_brands',[])):continue
			P.append((G,C))
		P.sort(key=lambda x:-x[0]);i=0;D['sale_items']=len(P)
		for(G,C)in P[:MAX_PER_STORE]:
			Q=did(B['name'],C['key']);A=O.get(Q)
			if A:
				A.update(price=C['price'],was=C['was'],pct=G,seen_at=now_iso(),url=C['url'],title=C['title'])
				if C.get('gender'):A['gender']=C['gender']
				if kind_of(C):A['kind']=kind_of(C)
				for R in('cur','orig'):
					if C.get(R):A[R]=C[R]
					else:A.pop(R,None)
				continue
			w=f"{C["title"]} {C.get("kind_text","")} {C.get("tags","")[:200]}";x=n(w,{'category':B.get('category','everything')},K);A={'id':Q,'title':C['title'],'url':C['url'],'exact':True,'similar':search_link(B,C['title']),'why':f"{G}% off at {B["name"]}",'category':x,'source':f"{B["name"]} sale",'store':B['name'],'store_reader':B['name'],'urgent':False,'hot':True,'pct':G,'price':C['price'],'was':C['was'],'found_at':now_iso(),'seen_at':now_iso(),'checked_at':now_iso(),**({'image':C['image']}if C.get('image')else{}),**({'cur':C['cur']}if C.get('cur')else{}),**({'orig':C['orig']}if C.get('orig')else{}),**({'gender':C['gender']}if C.get('gender')else{}),**({'kind':kind_of(C)}if kind_of(C)else{})};E.append(A);O[Q]=A;V+=1;y,b,L=o({'title':f"{C["title"]} {G}% off",'text':''},{'filter':'everything'},K);A['urgent']=bool(L)
			if y and D.get('seeded'):g.append((L,A,b))
			if i<2 and B['kind']in('shopify','woot')and time.time()<DEADLINE:
				i+=1;J=check_link(A,B)
				if J!='UNKNOWN':D['checks']=(D.get('checks',[])+[1 if J=='DEAD'else 0])[-12:]
				if J=='DEAD':h.add(Q)
		D['seeded']=True
	S={A['name']:A for A in U};T=set(h)|X;z=sorted((A for A in E if A.get('store_reader')in S and S[A['store_reader']]['kind']in('shopify','woot')),key=lambda d:d.get('checked_at',''))
	for A in z[:CHECKS_PER_SCAN]:
		if time.time()>DEADLINE:break
		J=check_link(A,S[A['store_reader']]);D=F[A['store_reader']]
		if J=='UNKNOWN':continue
		A['checked_at']=now_iso();D['checks']=(D.get('checks',[])+[1 if J=='DEAD'else 0])[-12:]
		if J=='DEAD':T.add(A['id'])
	for(A0,D)in F.items():
		M=D.get('checks',[])
		if D.get('on')and len(M)>=6 and sum(M)/len(M)>=DEAD_RATIO_OFF:D.update(on=False,off_at=time.time(),off_reason=f"{sum(M)} of its last {len(M)} links were dead",checks=[]);print(f"store {A0}: switched OFF — {D["off_reason"]}")
	A1=now_iso(f-STALE_AFTER)
	for A in E:
		B=S.get(A.get('store_reader'))
		if B and B['kind']in('rack','woot','nike','shopbop','ulta')and A.get('seen_at',A.get('found_at',''))<A1:T.add(A['id'])
	A2={A for(A,B)in F.items()if not B.get('on')}
	for A in E:
		A['store_off']=A.get('store_reader')in A2 or None
		if not A['store_off']:A.pop('store_off')
	if T:A3=len(E);E=[A for A in E if A['id']not in T];W=A3-len(E)
	j=os.environ.get('NTFY_TOPIC','').strip();A4=os.environ.get('NTFY_SERVER','https://ntfy.sh').strip()or'https://ntfy.sh'
	try:import taste as k;c=k.load_model()
	except Exception:c=None
	d=0
	for(L,A,b)in sorted(g,key=lambda a:-a[1]['pct']):
		if d>=5:break
		if c and k.score(c,A)[1]:continue
		l=('🚨 'if L else'🔥 ')+(b or f"{A["pct"]}% off");A5=f"{A["title"]} — ${A["price"]:g} (was ${A["was"]:g})\n{A["store"]}"
		if j:
			try:p(j,A4,l,A5,A['url'],L,['shopping_bags','fire']);d+=1;time.sleep(1)
			except Exception as a:print('WARN notify',a)
		else:print('[dry-run]',l,'|',A['title'],'|',A['url'])
	N['updated']=now_iso();N['readers']={A['name']:F[A['name']]for A in U if A['name']in F}
	with open(STATUS,'w',encoding='utf-8')as e:json.dump(N,e,indent=1,ensure_ascii=False)
	if V or W or Z:
		E.sort(key=lambda d:d.get('found_at',''))
		with open(DEALS,'w',encoding='utf-8')as e:json.dump(E[-2000:],e,indent=1,ensure_ascii=False)
	m=[A for(A,B)in F.items()if B.get('on')];print(f"stores: read {", ".join(A["name"]for A in Z)or"none"}; added {V}, removed {W}, alerts {d}; on {len(m)}, off {len(F)-len(m)}")
if __name__=='__main__':main()