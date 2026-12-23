"""Daily close lookup for the briefing.
usage: python3 quotes.py YYYY-MM-DD TICKER...   (US: NVDA, ^GSPC, KRW=X / KR: 005930.KS, 196170.KQ)
Uses Yahoo chart closes; fills a missing last close from meta.regularMarketPrice.
Korean indices (^KS11, ^KQ11) come from the Naver index API (Yahoo sometimes drops a day).
naver_last for KR stocks can include Nextrade after-hours trades, so it may differ from the KRX close."""
import json,urllib.request,datetime,sys
def get(u):
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
    return json.load(urllib.request.urlopen(r,timeout=15))
def closes(t):
    d=get(f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?range=10d&interval=1d')['chart']['result'][0]
    m=d['meta']; tz=datetime.timezone(datetime.timedelta(seconds=m.get('gmtoffset',0)))
    rows=[[datetime.datetime.fromtimestamp(a,tz).strftime('%Y-%m-%d'),c] for a,c in zip(d['timestamp'],d['indicators']['quote'][0]['close'])]
    rmd=datetime.datetime.fromtimestamp(m['regularMarketTime'],tz).strftime('%Y-%m-%d')
    for r in rows:
        if r[1] is None and r[0]==rmd: r[1]=m['regularMarketPrice']
    return [r for r in rows if r[1] is not None]
NAVER_IDX={'^KS11':'KOSPI','^KQ11':'KOSDAQ'}
def naver_index(t,date):
    rows=get(f'https://m.stock.naver.com/api/index/{NAVER_IDX[t]}/price?pageSize=5&page=1')
    r=[x for x in rows if x['localTradedAt']==date]
    if not r: return dict(t=t,date=date,price=None,chg=None,note='no row')
    return dict(t=t,date=date,price=float(r[0]['closePrice'].replace(',','')),chg=float(r[0]['fluctuationsRatio']),src='naver')
def gap_warn(d0,d1):
    a=datetime.date.fromisoformat(d0); b=datetime.date.fromisoformat(d1); n=0
    while a<b:
        a+=datetime.timedelta(days=1)
        if a.weekday()<5: n+=1
    return n>1
def day(t,date):
    if t in NAVER_IDX: return naver_index(t,date)
    rows=closes(t); idx=[i for i,r in enumerate(rows) if r[0]==date]
    if not idx: return dict(t=t,date=date,price=None,chg=None,note='no row')
    i=idx[0]; p=rows[i][1]; prev=rows[i-1][1] if i else None
    # Yahoo often leaves the day before the latest as null; for the latest day use range=1d chartPreviousClose
    m1=get(f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?range=1d&interval=1d')['chart']['result'][0]['meta']
    tz=datetime.timezone(datetime.timedelta(seconds=m1.get('gmtoffset',0)))
    if datetime.datetime.fromtimestamp(m1['regularMarketTime'],tz).strftime('%Y-%m-%d')==date and m1.get('chartPreviousClose'):
        prev=m1['chartPreviousClose']; i=0
    out=dict(t=t,date=date,price=round(p,2),chg=round((p/prev-1)*100,2) if prev else None)
    if i and gap_warn(rows[i-1][0],date): out['warn']='prev row '+rows[i-1][0]+': a trading day may be missing, cross-check chg'
    if t.endswith(('.KS','.KQ')):
        try:
            b=get(f'https://m.stock.naver.com/api/stock/{t[:6]}/basic')
            out['naver_name']=b.get('stockName')
            out['naver_last']=b['closePrice']; out['naver_at']=b['localTradedAt']
        except Exception as e: out['naver']='ERR'
    return out
if __name__=='__main__':
    date=sys.argv[1]
    for t in sys.argv[2:]:
        try: print(day(t,date))
        except Exception as e: print(t,'ERR',str(e)[:100])
