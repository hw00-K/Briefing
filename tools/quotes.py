"""Daily close lookup for the briefing.
usage: python3 quotes.py YYYY-MM-DD TICKER...   (US: NVDA, ^GSPC, KRW=X / KR: 005930.KS, 196170.KQ)
Uses Yahoo chart closes; fills a missing last close from meta.regularMarketPrice.
Korean rows are cross-checked against Naver basic (price - compareToPreviousClosePrice)."""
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
def day(t,date):
    rows=closes(t); idx=[i for i,r in enumerate(rows) if r[0]==date]
    if not idx: return dict(t=t,date=date,price=None,chg=None,note='no row')
    i=idx[0]; p=rows[i][1]; prev=rows[i-1][1] if i else None
    out=dict(t=t,date=date,price=round(p,2),chg=round((p/prev-1)*100,2) if prev else None)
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
