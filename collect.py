import json,re,requests,fitz,concurrent.futures
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlparse
out=Path('reader')
out.mkdir(exist_ok=True)
docs=json.loads(re.search(r'const docs=(.*?), groups=',Path('index.html').read_text()).group(1))
def get(i):
    title,_,_,url=docs[i]
    url={9:'https://xxgk.mot.gov.cn/jigou/fgs/202006/t20200623_3308239.html',12:'https://www.mem.gov.cn/gk/gwgg/agwzlfl/zjl_01/201505/t20150527_233724.shtml'}.get(i,url)
    path=out/f'{i}.json'
    if path.exists():return
    try:
        r=requests.get(url,timeout=35,headers={'User-Agent':'Mozilla/5.0 (compatible; PolicyReader/1.0)'})
        r.raise_for_status()
        assert urlparse(r.url).hostname.endswith('.gov.cn')
        if r.content.startswith(b'%PDF'):
            pdf=fitz.open(stream=r.content,filetype='pdf')
            assert len(pdf)>1
            target=out/str(i)
            target.mkdir(exist_ok=True)
            for p in pdf:
                p.get_pixmap(matrix=fitz.Matrix(2,2)).save(str(target/f'{p.number}.jpg'),jpg_quality=84)
            obj={'pages':len(pdf)}
        else:
            raw=r.content
            try:html=raw.decode('utf8')
            except UnicodeDecodeError:html=raw.decode('gb18030',errors='replace')
            soup=BeautifulSoup(html,'html.parser')
            for t in soup.select('script,style,noscript,nav,footer'):t.decompose()
            for t in soup.find_all('br'):t.replace_with('\n')
            for t in soup.select('p,div,h1,h2,h3,h4,li,tr'):t.insert_after('\n')
            lines=[re.sub(r'\s+',' ',l).strip() for l in soup.get_text().splitlines() if l.strip()]
            start=next(j for j,l in enumerate(lines) if re.search('各金融监管局' if i==2 else '第\\s*一\\s*条',l))
            begin=next((j for j in range(start-1,max(-1,start-16),-1) if title in lines[j] and len(lines[j])<80),start)
            if begin==start and start>0 and '章' in lines[start-1]:begin-=1
            end=max(j for j,l in enumerate(lines) if re.search('施行|实施|废止|执行|金融监管总局|2024年7月|有效期|生效|施行之日',l) or re.match(r'第[一二三四五六七八九十百 ]+条',l))
            lines=lines[begin:end+1]
            limit={12:'第四十条',9:'第七十九条'}.get(i)
            if limit:lines=lines[:next(j for j,l in enumerate(lines) if l.startswith(limit))+1]
            txt=''.join(lines)
            assert len(txt)>900 and (i==2 or '第十条' in txt.replace(' ',' ' ).replace(' ','')),len(txt)
            obj={'lines':lines}
            print(i,len(txt),lines[-1][-40:])
        path.write_text(json.dumps(obj,ensure_ascii=False))
        print('OK',i)
    except Exception as e:print('ERROR',i,str(e)[:160])
p=out/'15.json'
if p.exists():
    z=json.loads(p.read_text())
    if '分享：' in z['lines']:
        z['lines']=z['lines'][:z['lines'].index('分享：')]
        p.write_text(json.dumps(z,ensure_ascii=False))
with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(get,range(len(docs))))

