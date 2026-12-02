"""Turn data/lots.json (Christie's sold-lot search results) into data/summary.json.
Currency-free metrics: price realised vs the pre-sale estimate (same currency), so no exchange rates are needed."""
import json, re, statistics as st
rows = json.load(open('data/lots.json'))
num = lambda s: float(re.sub(r'[^\d.]', '', s)) if s and re.search(r'\d', s) else None
for r in rows:
    r['cur'] = (r['price_text'] or r['est'] or ' ').split()[0]
    r['price'] = num(r['price_text'])
    m = re.search(r'REF\.?\s*([\w./-]+)', (r['title'] or '') + ' ' + (r['maker'] or ''), re.I); r['ref'] = m.group(1).rstrip(',') if m else ''
    m = re.search(r'CIRCA\s+(\d{4})', (r['title'] or '') + ' ' + (r['maker'] or ''), re.I); r['year'] = int(m.group(1)) if m else None
    r['sold'] = r['price'] is not None
    if not (r['lo'] and r['hi']) and r['est']:
        n = [float(x.replace(',', '')) for x in re.findall(r'[\d,]+(?:\.\d+)?', r['est']) if re.search(r'\d', x)]
        if len(n) >= 2: r['lo'], r['hi'] = n[0], n[1]
    r['ratio'] = r['price'] / ((r['lo'] + r['hi']) / 2) if r['sold'] and r['lo'] and r['hi'] else None
    r['band'] = None if r['ratio'] is None else ('above' if r['price'] > r['hi'] else 'below' if r['price'] < r['lo'] else 'within')
out = {}
for m in sorted({r['model'] for r in rows}):
    g = [r for r in rows if r['model'] == m]; s = [r for r in g if r['sold']]; rs = [r['ratio'] for r in s if r['ratio']]
    out[m] = dict(lots=len(g), sold=len(s), sell_through=round(len(s) / len(g) * 100),
                  above=sum(r['band'] == 'above' for r in s), within=sum(r['band'] == 'within' for r in s), below=sum(r['band'] == 'below' for r in s),
                  median_vs_mid=round((st.median(rs) - 1) * 100) if rs else None,
                  dates=[min(r['date'] for r in g), max(r['date'] for r in g)],
                  top=sorted(s, key=lambda r: -r['ratio'] if r['ratio'] else 0)[:3])
allr = [r['ratio'] for r in rows if r['ratio']]
out['_all'] = dict(lots=len(rows), sold=sum(r['sold'] for r in rows), median_vs_mid=round((st.median(allr) - 1) * 100),
                   above=sum(r['band'] == 'above' for r in rows), within=sum(r['band'] == 'within' for r in rows), below=sum(r['band'] == 'below' for r in rows))
json.dump(dict(summary=out, lots=rows), open('data/summary.json', 'w'), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, {a: b for a, b in v.items() if a != 'top'})
for k, v in out.items():
    for t in v.get('top', []): print('  ', k, '|', t['ref'], t['year'], '|', t['price_text'], '| est', t['est'], '|', round(t['ratio'], 2), t['date'], t['loc'])
