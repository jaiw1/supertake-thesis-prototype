"""Snapshot public market data for the universe: Yahoo Finance chart endpoint (price history) + SEC XBRL (shares outstanding)."""
import json, subprocess, time, math, datetime as dt, sys
U = json.load(open('universe.json'))
UA = 'ProofResearch admin@example.com'
def get(url, ua='Mozilla/5.0'):
    return subprocess.run(['curl', '-s', '--compressed', '--max-time', '30', '-A', ua, url], capture_output=True, text=True).stdout
tick = json.loads(get('https://www.sec.gov/files/company_tickers.json', UA))
CIK = {v['ticker']: v['cik_str'] for v in tick.values()}
out = {}
for t in U:
    rec = {}
    try:
        ch = json.loads(get(f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?range=1y&interval=1wk'))['chart']['result'][0]
        closes = [c for c in ch['indicators']['quote'][0]['close'] if c]
        rec['price'] = ch['meta']['regularMarketPrice']; rec['asof'] = dt.datetime.fromtimestamp(ch["meta"]["regularMarketTime"], dt.timezone.utc).strftime('%Y-%m-%d')
        rec['ret_1y'] = closes[-1] / closes[0] - 1
        r = [math.log(closes[i] / closes[i - 1]) for i in range(1, len(closes))]
        m = sum(r) / len(r); rec['vol'] = math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1)) * math.sqrt(52)
    except Exception as e:
        rec['err_price'] = str(e)[:80]
    cik = CIK.get(t)
    if cik:
        try:
            d = json.loads(get(f'https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/dei/EntityCommonStockSharesOutstanding.json', UA))
            units = d['units']['shares']; last = max(units, key=lambda u: u['end'])
            # sum share classes reported on the same latest date (e.g. GOOGL A/B/C)
            same = [u['val'] for u in units if u['end'] == last['end'] and u.get('accn') == last.get('accn')]
            rec['shares'] = sum(same); rec['shares_date'] = last['end']
        except Exception as e:
            rec['err_shares'] = str(e)[:80]
        time.sleep(0.15)
    if 'price' in rec and 'shares' in rec: rec['mcap'] = rec['price'] * rec['shares']
    out[t] = rec
    print(t, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in rec.items() if k in ('price', 'mcap', 'ret_1y', 'vol', 'shares_date', 'err_price', 'err_shares')}, flush=True)
json.dump(out, open('market.json', 'w'), indent=0)
