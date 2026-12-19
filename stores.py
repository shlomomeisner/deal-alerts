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
DEFAULT_READERS=[{'name':'Alo Yoga','kind':'shopify','domain':'www.aloyoga.com','category':'fashion'},{'name':'Touch of Modern','kind':'shopify','domain':'touchofmodern.com','min_pct':25,'sellers':True,'collections':['designer-sunglasses','bvlgari-tag-heuer-omega-more-pre-owned-luxury-watches','breitling-pre-owned-luxury-swiss-watches','bottega-veneta-prada-fendi-more-pre-owned-designer-bags','cartier-chopard-bvlgari-more-pre-owned-designer-jewelry','designer-scents-in-smaller-sizes','apparel-tomo']},{'name':'Ksubi','kind':'shopify','domain':'ksubi.com','category':'fashion'},{'name':'Represent','kind':'shopify','domain':'representclo.com','category':'fashion'},{'name':'Taylor Stitch','kind':'shopify','domain':'www.taylorstitch.com','category':'fashion'},{'name':'Outerknown','kind':'shopify','domain':'www.outerknown.com','category':'fashion'},{'name':'Frame','kind':'shopify','domain':'frame-store.com','category':'fashion'},{'name':'Noah','kind':'shopify','domain':'noahny.com','category':'fashion'},{'name':'John Elliott','kind':'shopify','domain':'www.johnelliott.com','category':'fashion'},{'name':'Quay','kind':'shopify','domain':'www.quay.com','category':'fashion'},{'name':'MVMT','kind':'shopify','domain':'www.mvmt.com','category':'watches'},{'name':'Marine Layer','kind':'shopify','domain':'www.marinelayer.com','category':'fashion'},{'name':'Psycho Bunny','kind':'shopify','domain':'www.psychobunny.com','category':'fashion'},{'name':'Faherty','kind':'shopify','domain':'fahertybrand.com','category':'fashion'},{'name':'Allbirds','kind':'shopify','domain':'www.allbirds.com','category':'fashion'},{'name':'Kith','kind':'shopify','domain':'kith.com','category':'fashion'},{'name':'Fear of God','kind':'shopify','domain':'fearofgod.com','category':'fashion'},{'name':'Aimé Leon Dore','kind':'shopify','domain':'www.aimeleondore.com','category':'fashion'},{'name':'Amiri','kind':'shopify','domain':'www.amiri.com','category':'fashion'},{'name':'Stüssy','kind':'shopify','domain':'www.stussy.com','category':'fashion'},{'name':'Nike','kind':'nike','url':'https://www.nike.com/w/sale-3yaep','category':'fashion','min_pct':25},{'name':'Shopbop','kind':'shopbop','url':'https://www.shopbop.com/sale/br/v=1/13594.htm','category':'fashion','min_pct':25},{'name':'Ulta','kind':'ulta','url':'https://www.ulta.com/promotion/sale','category':'fragrance','min_pct':25},{'name':'Nordstrom Rack','kind':'rack','url':'https://www.nordstromrack.com/clearance','min_pct':50},{'name':"Nordstrom Rack: Tod's",'kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=tods','brand':"Tod's",'min_pct':25},{'name':'Nordstrom Rack: Stefano Ricci','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=stefano-ricci','brand':'Stefano Ricci','min_pct':25},{'name':'Nordstrom Rack: UGG','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=ugg','brand':'UGG','min_pct':25},{'name':'Nordstrom Rack: Cole Haan','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=cole-haan','brand':'Cole Haan','min_pct':25},{'name':'Nordstrom Rack: MacKenzie-Childs','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=mackenzie-childs','brand':'MacKenzie-Childs','min_pct':25},{'name':'Nordstrom Rack: Gucci','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=gucci','brand':'Gucci','min_pct':25},{'name':'Nordstrom Rack: Ferragamo','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=ferragamo','brand':'Ferragamo','min_pct':25},{'name':'Nordstrom Rack: Ray-Ban','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=ray-ban','brand':'Ray-Ban','min_pct':25},{'name':'Nordstrom Rack: Burberry','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=burberry','brand':'Burberry','min_pct':25},{'name':'Nordstrom Rack: Saint Laurent','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=saint-laurent','brand':'Saint Laurent','min_pct':25},{'name':'Nordstrom Rack: Tom Ford','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=tom-ford','brand':'Tom Ford','min_pct':25},{'name':'Nordstrom Rack: Versace','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=versace','brand':'Versace','min_pct':25},{'name':'Nordstrom Rack: Valentino','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=valentino','brand':'Valentino','min_pct':25},{'name':'Nordstrom Rack: Alexander McQueen','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=alexander-mcqueen','brand':'Alexander McQueen','min_pct':25},{'name':'Nordstrom Rack: Givenchy','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=givenchy','brand':'Givenchy','min_pct':25},{'name':'Nordstrom Rack: Balenciaga','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=balenciaga','brand':'Balenciaga','min_pct':25},{'name':'Mackage','kind':'shopify','domain':'www.mackage.com','category':'fashion','min_pct':25,'name_items':True},{'name':'Rudsak','kind':'shopify','domain':'www.rudsak.com','category':'fashion','min_pct':25,'name_items':True},{'name':'Aviator Nation','kind':'shopify','domain':'www.aviatornation.com','category':'fashion','min_pct':20,'name_items':True},{'name':'Moose Knuckles','kind':'shopify','domain':'www.mooseknucklescanada.com','category':'fashion','min_pct':25,'name_items':True,'collections':['sale']},{'name':'KOIO','kind':'shopify','domain':'www.koio.co','category':'fashion','min_pct':25,'sellers':True},{'name':'Velasca','kind':'shopify','domain':'www.velasca.com','category':'fashion','min_pct':25},{'name':'Cole Haan','kind':'shopify','domain':'www.colehaan.com','category':'fashion','min_pct':40},{'name':"Rothy's",'kind':'shopify','domain':'www.rothys.com','category':'fashion','min_pct':25},{'name':'Steve Madden','kind':'shopify','domain':'www.stevemadden.com','category':'fashion','min_pct':40},{'name':'Naadam','kind':'shopify','domain':'www.naadam.co','category':'fashion','min_pct':30},{'name':'Sunspel','kind':'shopify','domain':'www.sunspel.com','category':'fashion','min_pct':30},{'name':'UNTUCKit','kind':'shopify','domain':'www.untuckit.com','category':'fashion','min_pct':30},{'name':'Glossier','kind':'shopify','domain':'www.glossier.com','category':'fragrance','min_pct':25},{'name':'Birdies','kind':'shopify','domain':'www.birdies.com','category':'fashion','min_pct':30,'gender':'women'},{'name':'Sarah Flint','kind':'shopify','domain':'www.sarahflint.com','category':'fashion','min_pct':40,'gender':'women'},{'name':'Wolf & Shepherd','kind':'shopify','domain':'www.wolfandshepherd.com','category':'fashion','min_pct':30},{'name':'Taft','kind':'shopify','domain':'taftclothing.com','category':'fashion','min_pct':30},{'name':'Frank And Oak','kind':'shopify','domain':'www.frankandoak.com','category':'fashion','min_pct':30,'sellers':True},{'name':'HexClad','kind':'shopify','domain':'hexclad.com','category':'home','min_pct':30},{'name':'Our Place','kind':'shopify','domain':'fromourplace.com','category':'home','min_pct':30},{'name':'Levoit','kind':'shopify','domain':'levoit.com','category':'home','min_pct':30},{'name':'Brooklinen','kind':'shopify','domain':'www.brooklinen.com','category':'home','min_pct':30},{'name':'Ember','kind':'shopify','domain':'ember.com','category':'home','min_pct':30},{'name':'Boy Smells','kind':'shopify','domain':'www.boysmells.com','min_pct':30},{'name':'Larroudé','kind':'shopify','domain':'www.larroude.com','category':'fashion','min_pct':40,'gender':'women'},{'name':'Loeffler Randall','kind':'shopify','domain':'www.loefflerrandall.com','category':'fashion','min_pct':30,'gender':'women'},{'name':'Mansur Gavriel','kind':'shopify','domain':'www.mansurgavriel.com','category':'fashion','min_pct':30,'gender':'women'},{'name':'Dolce Vita','kind':'shopify','domain':'www.dolcevita.com','category':'fashion','min_pct':40,'gender':'women','name_items':True},{'name':'Ulla Johnson','kind':'shopify','domain':'www.ullajohnson.com','category':'fashion','min_pct':40,'gender':'women'},{'name':'Veronica Beard','kind':'shopify','domain':'www.veronicabeard.com','category':'fashion','min_pct':40,'gender':'women'},{'name':'Nisolo','kind':'shopify','domain':'www.nisolo.com','category':'fashion','min_pct':30},{'name':'Parachute Home','kind':'shopify','domain':'www.parachutehome.com','category':'home','min_pct':30},{'name':'Khaite','kind':'shopify','domain':'khaite.com','category':'fashion','min_pct':40,'gender':'women'},{'name':'A.P.C.','kind':'shopify','domain':'apc-us.com','category':'fashion','min_pct':40},{'name':'Vince Camuto','kind':'shopify','domain':'vincecamuto.com','category':'fashion','min_pct':40,'gender':'women'},{'name':'Marc Fisher LTD','kind':'shopify','domain':'marcfisherfootwear.com','category':'fashion','min_pct':40,'gender':'women'},{'name':'Mother','kind':'shopify','domain':'motherdenim.com','category':'fashion','min_pct':40},{'name':'Hudson Jeans','kind':'shopify','domain':'hudsonjeans.com','category':'fashion','min_pct':40},{'name':'Rowing Blazers','kind':'shopify','domain':'rowingblazers.com','category':'fashion','min_pct':40},{'name':'Schutz','kind':'shopify','domain':'schutz-shoes.com','category':'fashion','min_pct':40,'gender':'women','sellers':True,'name_items':True},{'name':'Bruno Magli','kind':'shopify','domain':'brunomagli.com','category':'fashion','min_pct':40,'sellers':True,'name_items':True},{'name':'A.L.C.','kind':'shopify','domain':'alcltd.com','category':'fashion','min_pct':40,'gender':'women','sellers':True,'name_items':True},{'name':'Everlane','kind':'shopify','domain':'www.everlane.com','category':'fashion','min_pct':50},{'name':'Cotopaxi','kind':'shopify','domain':'www.cotopaxi.com','category':'fashion','min_pct':40},{'name':'CALPAK','kind':'shopify','domain':'www.calpaktravel.com','category':'fashion','min_pct':40,'sellers':True,'name_items':True},{'name':'Skullcandy','kind':'shopify','domain':'www.skullcandy.com','category':'tech','min_pct':30,'sellers':True,'name_items':True},{'name':'STAUD','kind':'shopify','domain':'www.staud.clothing','category':'fashion','min_pct':40,'gender':'women','sellers':True,'name_items':True},{'name':'Jenni Kayne','kind':'shopify','domain':'www.jennikayne.com','category':'fashion','min_pct':40,'gender':'women'},{'name':'Alexandre Birman','kind':'shopify','domain':'www.alexandrebirman.com','category':'fashion','min_pct':40,'gender':'women','sellers':True,'name_items':True},{'name':'Paul Evans','kind':'shopify','domain':'www.paulevansny.com','category':'fashion','min_pct':40,'gender':'men','sellers':True,'name_items':True},{'name':'Roborock','kind':'shopify','domain':'us.roborock.com','category':'home','min_pct':40,'sellers':True,'must':'^(?!.*(?i:refurb|renewed|open[- ]box|90% new|brush|cloth|filter|dust ?bag|pads?\\b|replacement|\\bfor\\b))(?=.*(?i:vacuum))'},{'name':'Nili Lotan','kind':'shopify','domain':'www.nililotan.com','category':'fashion','min_pct':50,'gender':'women','sellers':True},{'name':"L'AGENCE",'kind':'shopify','domain':'www.lagence.com','category':'fashion','min_pct':50,'gender':'women','sellers':True,'name_items':True},{'name':'Mack Weldon','kind':'shopify','domain':'www.mackweldon.com','category':'fashion','min_pct':50,'gender':'men'},{'name':'Coyuchi','kind':'shopify','domain':'coyuchi.com','category':'home','min_pct':40,'skip_kind':'(?i)renewed|\\btrove\\b|recurate|second|pre-?owned|\\bused\\b|gift card'},{'name':'Altuzarra','kind':'shopify','domain':'altuzarra.com','category':'fashion','min_pct':50,'gender':'women'},{'name':'TIBI','kind':'shopify','domain':'tibi.com','category':'fashion','min_pct':60,'gender':'women'},{'name':'Freda Salvador','kind':'shopify','domain':'www.fredasalvador.com','category':'fashion','min_pct':50,'gender':'women','sellers':True,'name_items':True},{'name':'Malone Souliers','kind':'shopify','domain':'www.malonesouliers.com','category':'fashion','min_pct':50,'gender':'women'},{'name':'Johanna Ortiz','kind':'shopify','domain':'www.johannaortiz.com','category':'fashion','min_pct':50,'gender':'women','sellers':True,'name_items':True},{'name':'Nordstrom Rack: Tissot','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=tissot','brand':'Tissot','min_pct':25},{'name':'Nordstrom Rack: Michael Kors','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=michael-kors','brand':'Michael Kors','min_pct':40},{'name':'Nordstrom Rack: Coach','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=coach','brand':'Coach','min_pct':25},{'name':'Nordstrom Rack: Vince','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=vince','brand':'Vince','min_pct':50},{'name':'Nordstrom Rack: Sam Edelman','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=sam-edelman','brand':'Sam Edelman','category':'fashion','min_pct':50},{'name':'Rebecca Minkoff','kind':'off','off_reason':"product pages block automated checks (403), so links can't be verified"},{'name':'Tecovas','kind':'off','off_reason':"custom storefront: product links can't be verified the Shopify way"},{'name':'Nordstrom Rack: Stuart Weitzman','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=stuart-weitzman','brand':'Stuart Weitzman','category':'fashion','min_pct':25},{'name':'Nordstrom Rack: Longchamp','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=longchamp','brand':'Longchamp','category':'fashion','min_pct':25},{'name':'Nordstrom Rack: Marc Jacobs','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=marc-jacobs','brand':'Marc Jacobs','category':'fashion','min_pct':25},{'name':'Nordstrom Rack: Tumi','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=tumi','brand':'Tumi','min_pct':25},{'name':'Nordstrom Rack: Kate Spade','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=kate-spade-new-york','brand':'Kate Spade','min_pct':25},{'name':'Nordstrom Rack: Emporio Armani','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=emporio-armani','brand':'Emporio Armani','min_pct':25},{'name':'Nordstrom Rack: Balmain','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=balmain','brand':'Balmain','category':'fashion','min_pct':25},{'name':'Nordstrom Rack: Theory','kind':'rack','url':'https://www.nordstromrack.com/clearance?filterByBrand=theory','brand':'Theory','min_pct':25},{'name':'Touch of Modern: designer ties','kind':'shopify_search','domain':'touchofmodern.com','category':'fashion','min_pct':20,'sellers':True,'queries':['Ferragamo tie','Gucci tie','Hermes tie','Tom Ford tie','Brioni tie','Zegna tie','Thom Browne tie','Versace tie','Burberry tie','Stefano Ricci tie','Kiton tie','Canali tie','Armani tie','Ralph Lauren tie'],'must':"(?i)^(?!.*\\b(?:tie[- ]?(?:neck|front|waist|back|detail|strap|up|dye|sleeve)|blouse|dress|top|shirt|skirt|cardigan|jacket|sweater)\\b)\\b(?:Ferragamo|Gucci|Herm[eè]s|Tom Ford|Brioni|Zegna|Thom Browne|Versace|Burberry|Stefano Ricci|Kiton|Canali|Armani|Dolce|Prada|Valentino|Saint Laurent|Balenciaga|Givenchy|Moschino|Ralph Lauren|Hugo Boss|BOSS|Charvet|Isaia|Drake'?s|Turnbull|Eton|Brunello|Cucinelli|Paul Smith|Lanvin|Dior|Fendi|Etro|Missoni|Marinella)\\b.*\\b(?:neck)?ties?\\b|\\b(?:neck)?ties?\\b.*\\b(?:Ferragamo|Gucci|Herm[eè]s|Tom Ford|Brioni|Zegna|Thom Browne|Versace|Burberry|Stefano Ricci|Kiton|Canali|Armani|Dolce|Prada|Valentino|Saint Laurent|Balenciaga|Givenchy|Moschino|Ralph Lauren|Hugo Boss|BOSS|Charvet|Isaia|Drake'?s|Turnbull|Eton|Brunello|Cucinelli|Paul Smith|Lanvin|Dior|Fendi|Etro|Missoni|Marinella)\\b"},{'name':'Touch of Modern: your brands','kind':'shopify_search','domain':'touchofmodern.com','min_pct':25,'sellers':True,'queries':['Prada','Moncler','Mackage','Gucci','Ferragamo','Ray-Ban','Christian Louboutin','Valentino','Hermes','Alexander McQueen','Canada Goose','Saint Laurent','Burberry','Tom Ford','Lululemon','Stefano Ricci','Louis Vuitton','UGG','Cole Haan','MacKenzie-Childs','Aviator Nation']},{'name':'Woot','kind':'woot','url':'https://sellout.woot.com/','min_pct':40},{'name':'Jomashop','kind':'off','off_reason':'blocks automated reads (bot protection on its product API)'},{'name':'Mr Porter','kind':'off','off_reason':"blocks GitHub's servers (Access Denied on every page)"}]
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
	K,M,R=r['domain'],[],set();V=[f"/collections/{A}/products.json"for A in r.get('collections',[])]or['/products.json'];N=False
	for S in V:
		for W in(1,2):
			if time.time()>DEADLINE:break
			Z,a,X=get(f"https://{K}{S}?limit=250&page={W}")
			try:T=json.loads(X)['products']
			except(ValueError,KeyError,TypeError):break
			N=True
			for A in T:
				F=None
				for G in A.get('variants',[]):
					H,I=money(G.get('price')),money(G.get('compare_at_price'))
					if H and I and I>H and G.get('available',True):
						if not F or 1-H/I>1-F[1]/F[2]:F=G,H,I
				if not F or A['handle']in R:continue
				if r.get('skip_kind')and re.search(r['skip_kind'],f"{A.get("vendor")or""} | {A.get("product_type")or""} | {A.get("title")or""}"):continue
				R.add(A['handle']);G,H,I=F;E=(A.get('vendor')or'').strip();B=A.get('title','').strip()
				if'pre-owned'in S and not re.search('(?i)pre-?owned|used|vintage',B):B=f"Pre-owned {B}"
				if re.fullmatch('[a-z0-9]+(-[a-z0-9]+)+',E)or E.lower().replace(' ','')in K.replace('-',''):E=''
				if E and not r.get('sellers')and E.lower()not in B.lower()and E.lower().replace('-',' ')not in(r['name'].lower(),K)and not re.search('\\.(com|net)$',E,re.I):B=f"{E} {B}"
				if r.get('name_items'):
					O=(A.get('product_type')or'').strip();C=B.title()if B.isupper()else B
					if r['name'].lower()not in C.lower():C=f"{r["name"]} {C}"
					C=re.sub('\\s*-\\s*[A-Z]{0,2}\\d{5,}\\b','',C)
					if len(B.split())>=3:
						if not re.search('\\s[-\\u2013]\\s',C):C=re.sub('(?<=[a-z])-(?=[A-Z])',' – ',C,count=1)
					elif O and O.lower()not in C.lower():C=f"{C} {O}"
					B=C
				Y=(A.get('images')or[{}])[0].get('src');L=' '.join([A.get('handle',''),A.get('product_type')or'',' '.join(A.get('tags',[]))if isinstance(A.get('tags'),list)else str(A.get('tags')or'')]).lower();J='kids'if re.search('\\b(kids?|baby(?![ -]?(?:blue|pink))|babies|toddlers?|infants?|youth|juniors?|children|childrens)\\b',L)else'women'if re.search("\\b(wom[ae]n'?s?|ladies|female|girls?)\\b",L)else'men'if re.search("\\b(m[ae]n'?s?|male|boys?|unisex)\\b",L)else None
				if J=='women'and re.search("\\b(m[ae]n'?s?|male|unisex)\\b",L):U=(A.get('title','')+' '+A.get('handle','').replace('-',' ')).lower();J='women'if re.search("\\b(wom[ae]n'?s?|ladies|girls?)\\b",U)else'men'if re.search("\\b(m[ae]n'?s?|male)\\b",U)else None
				if r.get('gender')and J in(None,'kids'):P=re.sub('[-_]',' ',(A.get('handle','')+' '+(A.get('product_type')or'')).lower());J='kids'if re.search('\\b(kids?|baby(?! ?(?:blue|pink))|toddlers?|youth|girls?|boys?)\\b',P)else'women'if re.search("\\bwom[ae]n'?s?\\b",P)else'men'if re.search("\\bm[ae]n'?s?\\b",P)else r['gender']
				M.append({'key':A['handle'],'title':B,'price':H,'was':I,'gender':J or r.get('gender'),'url':f"https://{K}/products/{A["handle"]}?variant={G["id"]}",'image':Y,'tags':' '.join(A.get('tags',[]))if isinstance(A.get('tags'),list)else'','kind_text':A.get('product_type','')})
			if len(T)<250:break
	if N and r.get('currency')and r['currency']!='USD':
		Q=usd_rate(r['currency'])
		for D in M:
			if Q:D['orig']={'price':D['price'],'was':D['was'],'cur':r['currency']};D['price'],D['was']=round(D['price']*Q),round(D['was']*Q);D['cur']='USD≈'
			else:D['cur']=r['currency']
	return M if N else None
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
	N,W,E=get(r['url'],timeout=40,limit=8000000)
	if N!=200 or'"products":['not in E:return
	O,G,H=json.JSONDecoder(),[],set()
	for P in re.finditer(re.escape('"products":['),E):
		try:Q=O.raw_decode(E,P.end()-1)[0]
		except ValueError:continue
		for R in Q:
			A=(R or{}).get('product')or{};I,J=A.get('lowPrice')or{},A.get('retailPrice')or{};K=A.get('highPrice')or I;C=A.get('productSin')
			if not C or C in H or not I.get('onSale')or not K.get('onSale')or A.get('inStock')is False:continue
			H.add(C);S,T=money(K.get('price')),money(J.get('usdPrice')or J.get('price'));F,D=(A.get('designerName')or'').strip(),(A.get('shortDescription')or'').strip();U=re.sub('[^a-z0-9]+','-',f"{D} {F}".lower()).strip('-')or'item';B=None
			for L in A.get('colors')or[]:
				for M in(L.get('images')or L.get('imagesWithMetadata')or[])[:1]:B=M.get('src')or M.get('url')
				if B:break
			V=str(A.get('gender')or'').lower();G.append({'key':str(C),'gender':'men'if V.startswith('m')else'women','title':f"{F} {D}".strip()if F.lower()not in D.lower()else D,'price':S,'was':T,'url':f"https://www.shopbop.com/{U}/vp/v=1/{C}.htm",'image':'https:'+B if B and B.startswith('//')else'https://m.media-amazon.com/images/G/01/Shopbop/p'+B if B and B.startswith('/')else B,'tags':'','kind_text':''})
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
	N,P,O=get(r['url'],timeout=30,limit=8000000);G=re.findall('<article\\b.*?</article>',O,re.S)
	if N!=200 or not G:return
	H=[]
	for A in G:
		B=re.search('href="(/s/[^"?]+/\\d+)([^"]*)"',A);I=re.search('[?&](?:amp;)?color=([A-Za-z0-9]+)',B.group(2))if B else None;J=re.search('<h3[^>]*>.*?<a[^>]*>(.*?)</a>',A,re.S);K=re.search('</div><div class="[^"]*">([^<]{2,60})</div><h3',A);D=re.search('Current Price \\$([\\d,.]+)(?: to \\$([\\d,.]+))?',A);L=re.search('Comparable value \\$([\\d,.]+)',A);M=re.search('<img src="([^"]+)"',A)
		if not(B and J and D and L):continue
		E=html.unescape(re.sub('<[^>]+>','',J.group(1))).strip();F=html.unescape(K.group(1)).strip()if K else'';C=re.search('-(women|men|girls|boys|kids|baby|toddler)/\\d+$',B.group(1));C=C and('women'if C.group(1)=='women'else'men'if C.group(1)=='men'else'kids');H.append({'key':B.group(1).rsplit('/',1)[1],'title':f"{F} {E}".strip()if F and F.lower()not in E.lower()else E,**({'gender':C}if C else{}),'price':money(D.group(2)or D.group(1)),'was':money(L.group(1)),'url':'https://www.nordstromrack.com'+B.group(1)+(f"?color={I.group(1)}"if I else''),'image':html.unescape(M.group(1))if M else None})
	return H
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
	L=load(CONFIG,{});sys.path.insert(0,ROOT);from watcher import guess_category as o,evaluate as p,notify as q,trim_deals as r;V=L.get('store_readers')or DEFAULT_READERS;Q=load(STATUS,{});F=Q.setdefault('readers',{});E=load(DEALS,[]);M={A['id']:A for A in E};g=time.time();W,h,X=0,[],0;i=set();R=set();Y=[]
	for C in V:
		D=F.setdefault(C['name'],{'on':C['kind']!='off','fails':0,'checks':[]})
		if C['kind']=='off':D.update(on=False,off_reason=C.get('off_reason','off'));continue
		if not D.get('on')and g-D.get('off_at',0)<RETRY_AFTER:continue
		Y.append(C)
	Y.sort(key=lambda r:F[r['name']].get('read_at',''));Z=Y[:READERS_PER_SCAN];s=[A.lower()for A in L.get('junk_words',[])]
	for C in Z:
		if time.time()>DEADLINE:break
		D=F[C['name']];t={B:A for(B,A)in M.items()if A.get('store_reader')==C['name']}
		try:H=read_woot(C,t)if C['kind']=='woot'else{'shopify':read_shopify,'rack':read_rack,'shopify_search':read_shopify_search,'shopbop':read_shopbop,'ulta':read_ulta,'nike':read_nike}[C['kind']](C)
		except Exception as a:print('WARN store',C['name'],a);H=None
		D['read_at']=now_iso()
		if H is None:
			D['fails']=D.get('fails',0)+1
			if D['fails']>=FAILS_TO_OFF and D.get('on'):D.update(on=False,off_at=time.time(),off_reason=f"stopped answering ({D["fails"]} reads in a row)");print(f"store {C["name"]}: switched OFF — {D["off_reason"]}")
			elif not D.get('on'):D['off_at']=time.time()
			continue
		if not D.get('on'):print(f"store {C["name"]}: back ON")
		D.update(on=True,fails=0,last_ok=now_iso(),items=len(H));D.pop('off_reason',None);u=C['kind']=='rack'and C.get('brand')or C['kind']=='shopbop'or C['kind']=='shopify'and len(H)<480
		if u and H:
			v={did(C['name'],A['key'])for A in H}
			for A in E:
				if A.get('store_reader')!=C['name']:continue
				if A['id']in v:A.pop('missing',None)
				else:
					A['missing']=A.get('missing',0)+1
					if A['missing']>=2:R.add(A['id'])
		w=C.get('min_pct',30);N=[]
		for B in H:
			if not(B.get('price')and B.get('was')and B['was']>B['price']):continue
			G=round((1-B['price']/B['was'])*100);I=B['title'].lower()
			if re.search('\\b(test(ing)?|sample|gift ?card|e-?gift|donation|shipping protection|route)\\b',I)or B['price']<5:continue
			x=' '.join(str(B.get(A)or'')for A in('vendor','kind_text','tags','url')).lower()
			if DECANT.search(I)or DECANT.search(x)or FRAGRANCE.search(I)and SMALL.search(I)and G>=50:
				if did(C['name'],B['key'])in M:R.add(did(C['name'],B['key']))
				continue
			if G<w or G>95 or any(re.search('(?<![a-z0-9])'+re.escape(A)+'(?![a-z0-9])',I)for A in s):continue
			if C.get('brand')and not re.search('(?<![a-z])'+re.escape(C['brand'].lower()).replace('\\-','-?')+'(?![a-z])',I):continue
			if C.get('must')and not re.search(C['must'],B['title']):continue
			if C['kind']=='shopify_search'and not any(A.lower().replace('-','').split()[-1]in I.replace('-','')for A in C.get('queries',[])):continue
			if C['kind']=='rack'and not C.get('brand')and G<70 and not any(A.lower()in I for A in L.get('luxury_brands',[])+L.get('fashion_brands',[])):continue
			N.append((G,B))
		N.sort(key=lambda x:-x[0]);y={did(C['name'],A['key'])for(B,A)in N}
		for B in H:
			J=did(C['name'],B['key'])
			if J in M and J not in y:R.add(J)
		j=0;D['sale_items']=len(N)
		for(G,B)in N[:MAX_PER_STORE]:
			J=did(C['name'],B['key']);A=M.get(J)
			if A:
				A.update(price=B['price'],was=B['was'],pct=G,seen_at=now_iso(),url=B['url'],title=B['title'])
				if B.get('gender'):A['gender']=B['gender']
				if B.get('image')and not str(A.get('image')or'').startswith('http'):A['image']=B['image']
				if kind_of(B):A['kind']=kind_of(B)
				for S in('cur','orig'):
					if B.get(S):A[S]=B[S]
					else:A.pop(S,None)
				continue
			z=f"{B["title"]} {B.get("kind_text","")} {B.get("tags","")[:200]}";b=o(z,{'category':C.get('category','everything')},L)
			if b in('tech','everything')and C.get('category')=='fashion':b='fashion'
			A={'id':J,'title':B['title'],'url':B['url'],'exact':True,'similar':search_link(C,B['title']),'why':f"{G}% off at {C["name"]}",'category':b,'source':f"{C["name"]} sale",'store':C['name'],'store_reader':C['name'],'urgent':False,'hot':True,'pct':G,'price':B['price'],'was':B['was'],'found_at':now_iso(),'seen_at':now_iso(),'checked_at':now_iso(),**({'image':B['image']}if B.get('image')else{}),**({'cur':B['cur']}if B.get('cur')else{}),**({'orig':B['orig']}if B.get('orig')else{}),**({'gender':B['gender']}if B.get('gender')else{}),**({'kind':kind_of(B)}if kind_of(B)else{})};E.append(A);M[J]=A;W+=1;A0,c,O=p({'title':f"{B["title"]} {G}% off",'text':''},{'filter':'everything'},L);A['urgent']=bool(O)
			if A0 and D.get('seeded'):h.append((O,A,c))
			if j<2 and C['kind']in('shopify','woot')and time.time()<DEADLINE:
				j+=1;K=check_link(A,C)
				if K!='UNKNOWN':D['checks']=(D.get('checks',[])+[1 if K=='DEAD'else 0])[-12:]
				if K=='DEAD':i.add(J)
		D['seeded']=True
	T={A['name']:A for A in V};U=set(i)|R;A1=sorted((A for A in E if A.get('store_reader')in T and T[A['store_reader']]['kind']in('shopify','woot')),key=lambda d:d.get('checked_at',''))
	for A in A1[:CHECKS_PER_SCAN]:
		if time.time()>DEADLINE:break
		K=check_link(A,T[A['store_reader']]);D=F[A['store_reader']]
		if K=='UNKNOWN':continue
		A['checked_at']=now_iso();D['checks']=(D.get('checks',[])+[1 if K=='DEAD'else 0])[-12:]
		if K=='DEAD':U.add(A['id'])
	for(A2,D)in F.items():
		P=D.get('checks',[])
		if D.get('on')and len(P)>=6 and sum(P)/len(P)>=DEAD_RATIO_OFF:D.update(on=False,off_at=time.time(),off_reason=f"{sum(P)} of its last {len(P)} links were dead",checks=[]);print(f"store {A2}: switched OFF — {D["off_reason"]}")
	A3=now_iso(g-STALE_AFTER)
	for A in E:
		C=T.get(A.get('store_reader'))
		if C and C['kind']in('rack','woot','nike','shopbop','ulta')and A.get('seen_at',A.get('found_at',''))<A3:U.add(A['id'])
	A4={A for(A,B)in F.items()if not B.get('on')}
	for A in E:
		A['store_off']=A.get('store_reader')in A4 or None
		if not A['store_off']:A.pop('store_off')
	if U:A5=len(E);E=[A for A in E if A['id']not in U];X=A5-len(E)
	k=os.environ.get('NTFY_TOPIC','').strip();A6=os.environ.get('NTFY_SERVER','https://ntfy.sh').strip()or'https://ntfy.sh'
	try:import taste as l;d=l.load_model()
	except Exception:d=None
	e=0
	for(O,A,c)in sorted(h,key=lambda a:-a[1]['pct']):
		if e>=5:break
		if d and l.score(d,A)[1]:continue
		m=('🚨 'if O else'🔥 ')+(c or f"{A["pct"]}% off");A7=f"{A["title"]} — ${A["price"]:g} (was ${A["was"]:g})\n{A["store"]}"
		if k:
			try:q(k,A6,m,A7,A['url'],O,['shopping_bags','fire']);e+=1;time.sleep(1)
			except Exception as a:print('WARN notify',a)
		else:print('[dry-run]',m,'|',A['title'],'|',A['url'])
	Q['updated']=now_iso();Q['readers']={A['name']:F[A['name']]for A in V if A['name']in F}
	with open(STATUS,'w',encoding='utf-8')as f:json.dump(Q,f,indent=1,ensure_ascii=False)
	if W or X or Z:
		E.sort(key=lambda d:d.get('found_at',''))
		with open(DEALS,'w',encoding='utf-8')as f:json.dump(r(E),f,indent=1,ensure_ascii=False)
	n=[A for(A,B)in F.items()if B.get('on')];print(f"stores: read {", ".join(A["name"]for A in Z)or"none"}; added {W}, removed {X}, alerts {e}; on {len(n)}, off {len(F)-len(n)}")
if __name__=='__main__':main()