import json, urllib.request, re, html, os, time
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
os.makedirs('out', exist_ok=True); out = {'js': {}, 'rack': {}, 'rackerr': {}, 'cand': {}, 'brow': {}}
def get(u, t=30):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA, 'Accept': 'text/html,application/json,*/*', 'Accept-Language': 'en-US,en;q=0.9'}), timeout=t).read().decode('utf-8', 'ignore')
inp = json.load(open('inp.json'))
for i, dom, h, var, price, was, title, img in inp['shop']:
    try:
        p = json.loads(get(f'https://{dom}/products/{h}.js'))
        v = [x for x in p['variants'] if str(x['id']) == str(var)] if var else p['variants'][:1]
        v = v[0] if v else None
        out['js'][i] = {'title': p['title'], 'type': p.get('type'), 'tags': p.get('tags', [])[:40], 'vendor': p.get('vendor'),
                        'v': v and [v['id'], v['title'], v['price'] / 100, (v.get('compare_at_price') or 0) / 100, v['available']],
                        'img': (p.get('featured_image') or '')[-60:], 'nvar': len(p['variants'])}
    except Exception as e: out['js'][i] = 'ERR ' + str(e)[:80]
for u in open('rack_urls.txt').read().split():
    for pg in (1, 2, 3):
        try:
            body = get(u + ('&' if '?' in u else '?') + f'page={pg}')
            for a in re.findall(r'<article\b.*?</article>', body, re.S):
                href = re.search(r'href="(/s/[^"?]+/(\d+))', a); now = re.search(r'Current Price \$([\d,.]+)(?: to \$([\d,.]+))?', a)
                was = re.search(r'Comparable value \$([\d,.]+)', a)
                if href and now: out['rack'][href.group(2)] = [now.group(1), now.group(2), was and was.group(1), href.group(1)]
        except Exception as e: out['rackerr'][u + str(pg)] = str(e)[:60]
        time.sleep(1)
for dom in open('cands.txt').read().split():
    r = {}
    try:
        ps = []
        for pg in (1, 2, 3, 4):
            j = json.loads(get(f'https://{dom}/products.json?limit=250&page={pg}'))['products']
            ps += j
            if len(j) < 250: break
        r['n'] = len(ps); deals = []
        for p in ps:
            for v in p['variants']:
                pr = float(v['price']); ca = float(v.get('compare_at_price') or 0)
                if ca > pr > 0 and v.get('available', True):
                    deals.append((round(100 - pr / ca * 100), pr, ca, p['title'][:60], p.get('product_type'), p.get('vendor'), p['handle'], v['id'])); break
        deals.sort(reverse=True)
        r['n30'] = sum(1 for x in deals if x[0] >= 30); r['n50'] = sum(1 for x in deals if x[0] >= 50); r['n70'] = sum(1 for x in deals if x[0] >= 70)
        r['top'] = deals[:12]; r['mid'] = [x for x in deals if 40 <= x[0] < 70][:8]
    except Exception as e: r['err'] = str(e)[:80]
    out['cand'][dom] = r
from playwright.sync_api import sync_playwright
br = json.load(open('br.json'))
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--disable-blink-features=AutomationControlled'])
    ctx = b.new_context(user_agent=UA, locale='en-US', viewport={'width': 1280, 'height': 1600})
    for k, u in br.items():
        pg = ctx.new_page(); r = {}
        try:
            pg.goto(u, timeout=45000, wait_until='domcontentloaded'); pg.wait_for_timeout(7000)
            r['url'] = pg.url; r['title'] = pg.title()
            r['body'] = pg.evaluate("() => (document.querySelector('article')||document.querySelector('main')||document.body).innerText.slice(0,5000)")
        except Exception as e: r['err'] = str(e)[:150]
        out['brow'][k] = r
    b.close()
json.dump(out, open('out/out20.json', 'w'))
