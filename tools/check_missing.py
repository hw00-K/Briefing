"""누락 검토: 브리핑 페이지·위젯 데이터에서 빈 값과 임시 수치를 찾아 목록으로 출력한다.
usage: python3 check_missing.py index.html [widget.json]
종료 코드 1 = 남은 항목 있음 (발행 전 보강하거나, 끝내 못 찾은 이유를 보고에 적는다)."""
import re,sys,json
PAT=re.compile(r"미확인|미표기|확인 중|집계 전|null|장중|장 초반|장 후반|마감 직전|≈|'—'|'\?'")
OK=re.compile(r"NASA','—','—'|비상장','—'|if\(v===null\)|v===null|\$\{|=>")
def scan_html(p):
    s=open(p).read(); sc=s[s.rindex('<script>'):]
    hits=[]
    for name in ['kpi','bars','heat','fl','cal','nw','cos','bk','pp']:
        m=re.search(r"(?:const %s=|\$\('%s'\)\.innerHTML=)\[(.*?)\]\s*(?:;|\.map)"%(name,name),sc,re.S)
        if not m: hits.append((name,'배열을 찾지 못함')); continue
        body=m.group(1)
        for row in re.findall(r"\[[^\[\]]*\]",body):
            if PAT.search(row) and not OK.search(row): hits.append((name,row[:140]))
            elif name=='bk' and re.search(r",0,0,'(?![^']*평점 없음)",row): hits.append((name+' 평점 없음',row[:80]))
    for m in re.finditer(r'<p class="(?:hd|src)">(.*?)</p>|<div class="lg">(.*?)</div>',s,re.S):
        t=re.sub('<[^>]+>','',m.group(0))
        if re.search(r"미확인|장중|장 초반|마감 직전",t): hits.append(('문구',t[:140]))
    return hits
def scan_widget(p):
    w=json.load(open(p)); hits=[]
    for i in w.get('indices',[]):
        if re.search(r"미확인|≈|—",i['value']+i['change']): hits.append(('widget.indices',str(i)))
    for i in w.get('watch',[]):
        if not re.search(r"\d",i['value']): hits.append(('widget.watch',str(i)))
    if len(w.get('news',[]))<8: hits.append(('widget.news','8개 미만'))
    return hits
if __name__=='__main__':
    h=scan_html(sys.argv[1])+(scan_widget(sys.argv[2]) if len(sys.argv)>2 else [])
    for a,b in h: print(f'[{a}] {b}')
    print(f'남은 항목 {len(h)}개'); sys.exit(1 if h else 0)
