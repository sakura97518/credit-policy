import json,re,requests,fitz,concurrent.futures
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlparse
out=Path('reader')
out.mkdir(exist_ok=True)
docs=json.loads(re.search(r'const docs=(.*?), groups=',Path('index.html').read_text()).group(1))
queue=[[0,"融资担保公司监督管理条例","https://xzfg.moj.gov.cn/law/download?LawID=427&t=1786047765810&type=pdf#page=1","第四十九条","金融业务"],[1,"融资租赁公司监督管理暂行办法","https://jrb.hubei.gov.cn/zfxxgk_GK2020/zc_GK2020/qtzdgkwj_GK2020/202007/P020200731364215379519.pdf#page=2","第五十五条","金融业务"],[2,"商业银行金融资产风险分类办法","https://www.hunan.gov.cn/zqt/zcsd/202302/t20230213_29244627.html","第四十八条","金融业务"],[3,"个人贷款管理办法","https://credit.mot.gov.cn/zhengcefagui/202408/t20240807_4147084.html","第五十二条","金融业务"],[6,"医疗机构管理条例","https://www.wxlx.gov.cn/doc/2022/06/06/3691952.shtml","第五十三条","医疗健康"],[7,"医疗器械监督管理条例","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_70607fc4160041a383e68ff6bfb2826f.html","第一百条","医疗健康"],[8,"药品生产监督管理办法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_65070d0ee03a4109ac831ee7b3cee51c.html.","第八十一条","医疗健康"],[9,"药品注册管理办法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_3275cb2a929d4c34ac8c0421b2a9c257.html","第一百二十四条","医疗健康"],[10,"医疗保障基金使用监督管理条例","https://xzfg.moj.gov.cn/law/download?LawID=676&t=1791508380072&type=pdf#page=1","第五十条","医疗健康"],[11,"城镇燃气管理条例","https://www.nea.gov.cn/2017-11/03/c_136725213.htm","第五十五条","能源公用"],[12,"电力监管条例","https://xbj.nea.gov.cn/xxgk/zcfg/xzfg/202311/t20231102_193746.html","第三十七条","能源公用"],[13,"电力供应与使用条例","https://xzfg.moj.gov.cn/law/download?LawID=1149&t=1778923276632&type=pdf#page=1","第四十五条","能源公用"],[14,"取水许可和水资源费征收管理条例","https://xzfg.moj.gov.cn/law/download?LawID=161&t=1778209859437&type=pdf#page=1","第五十八条","能源公用"],[15,"节约用水条例","https://www.mee.gov.cn/zcwj/gwywj/202403/t20240325_1069149.shtml","第五十二条","能源公用"],[16,"城镇排水与污水处理条例","https://xzfg.moj.gov.cn/law/download?LawID=366&t=1782439683507&type=pdf#page=1","第五十九条","能源公用"],[17,"煤矿安全培训规定","https://www.mem.gov.cn/gk/gwgg/201801/t20180119_241845.shtml","第五十条","能源公用"],[19,"收费公路管理条例","https://xxgk.mot.gov.cn/2020/jigou/fgs/202006/t20200623_3307999.html","第六十条","交通物流"],[20,"公路安全保护条例","https://xzfg.moj.gov.cn/front/law/detail?LawID=320&Query=%E5%85%AC%E8%B7%AF%E5%AE%89%E5%85%A8%E4%BF%9D+%E6%8A%A4%E6%9D%A1%E4%BE%8B","第七十七条","交通物流"],[21,"国内水路运输管理条例","https://www.mee.gov.cn/zcwj/gwywj/202001/t20200114_759326.shtml","第四十六条","交通物流"],[22,"港口经营管理规定","https://xxgk.mot.gov.cn/2020/gz/202112/t20211222_3632500.html","第五十二条","交通物流"],[23,"快递暂行条例","https://xzfg.moj.gov.cn/mobile/law/detail?LawID=1834","第五十九条","交通物流"],[24,"道路货物运输及站场管理规定","https://xxgk.mot.gov.cn/gz/202602/t20260213_4200294.html","第七十一条","交通物流"],[25,"城市房地产开发经营管理条例","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2023/art_f05f5252f3094b4b8bd7ec937f7c9946.html","第三十八条","工程地产"],[26,"建设工程质量管理条例","https://nxca.miit.gov.cn/zwgk/zcwj/flfg/art/2021/art_c1c8d42d93004b96ba641a3e01d97858.html","第一百三十七条","工程地产"],[27,"建设工程安全生产管理条例","https://xzfg.moj.gov.cn/law/download?LawID=43&t=1792653167008&type=pdf#page=1","第七十一条","工程地产"],[28,"建筑工程施工许可管理办法","https://www.mohurd.gov.cn/gongkai/zhengce/gzk/art/2022/art_17337_763815.html","第二十条","工程地产"],[29,"不动产登记暂行条例","https://xzfg.moj.gov.cn/law/download?LawID=1172&t=1779223328528&type=pdf#page=1","第三十五条","工程地产"],[30,"中华人民共和国土地管理法实施条例","https://ghzrzyw.beijing.gov.cn/zhengwuxinxi/zcfg/fg/202205/t20220524_2719605.html","第六十七条","工程地产"],[31,"住房租赁条例","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2026/art_925f3f41a36541c8b98252a660ed8467.html","第五十条","工程地产"],[32,"道路机动车辆生产企业及产品准入管理办法","https://www.miit.gov.cn/gyhxxhb/jgsj/cyzcyfgs/bmgz/jdcjxl/art/2018/art_9672933044d04df983d08fdea4bddeac.html","第四十七条","工业制造"],[33,"汽车销售管理办法","https://www.jsxishan.gov.cn/doc/2023/12/06/4127523.shtml","第三十七条","工业制造"],[34,"报废机动车回收管理办法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2023/art_b77eb0f24b084d0983ccba6a5b714d3c.html","第二十八条","工业制造"],[35,"农业机械安全监督管理条例","https://www.mee.gov.cn/zcwj/gwywj/202001/t20200114_759305.shtml","第六十条","工业制造"],[36,"中华人民共和国工业产品生产许可证管理条例","https://www.samr.gov.cn/zljds/zcfg/art/2023/art_e62362a5e0e94405bd5e763c04b13397.html","第七十条","工业制造"],[37,"中华人民共和国特种设备安全法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_ad5e293574484b48b45047ee0ede6099.html","第一百条","工业制造"],[38,"中华人民共和国畜牧法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2023/art_a0ccfd3dfa904c05833fbf9733c0f62d.html","第九十四条","农林食品"],[39,"生猪屠宰管理条例","https://app.www.gov.cn/govdata/gov/202107/22/473799/article.html","第四十五条","农林食品"],[40,"食品经营许可和备案管理办法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_91a91c26ae464a2f898952d5b84f62c6.html","第六十六条","农林食品"],[41,"食品生产许可管理办法","https://www.samr.gov.cn/zt/ndzt/2022n/qqwf/gzbs/art/2023/art_159e09aa5807436ba2e9c43397b573fd.html","第六十一条","农林食品"],[42,"中华人民共和国食品安全法实施条例","https://www.samr.gov.cn/tssps/zcwj/art/2023/art_8b8b119f412a4fa5bd4aceb3ecf8d364.html","第八十六条","农林食品"],[43,"农药管理条例","https://www.mee.gov.cn/zcwj/gwywj/202001/t20200108_758138.shtml","第六十六条","农林食品"],[44,"中华人民共和国烟草专卖法实施条例","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2023/art_4882f33442244df5bd570219964612b7.html","第六十六条","农林食品"],[46,"养老机构管理办法","https://www.jxln.gov.cn/lnzf/c138833/202608/264bda2ea58149c5aab45569098d0d5c.shtml","第四十九条","文旅民生"],[47,"中华人民共和国民办教育促进法实施条例","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2023/art_47095906531843fe944ee817135a6e37.html","第六十八条","文旅民生"],[48,"广播电视管理条例","https://xzfg.moj.gov.cn/mobile/law/detail?LawID=1190","第五十五条","文旅民生"],[49,"娱乐场所管理条例","https://xzfg.moj.gov.cn/mobile/law/detail?LawID=1536","第五十八条","文旅民生"],[51,"中华人民共和国电信条例","https://nxca.miit.gov.cn/zwgk/zcwj/flfg/art/2021/art_217b5c0e6aaf46f2a3f8471543acb382.html","第八十一条","数字通信"],[52,"互联网信息服务管理办法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2023/art_483f0dd8eb1b4dc5961e4e008bd4a083.html","第二十七条","数字通信"],[53,"网络数据安全管理条例","https://sdca.miit.gov.cn/zwgk/fgbz/art/2026/art_b6f63ba618e042069a14d1253dbf79e3.html","第六十四条","数字通信"],[54,"中华人民共和国无线电管理条例","https://ythxxfb.miit.gov.cn/ythzxfwpt/hlwmh/zcwj/xzxk/wxdhwxtx/art/2020/art_dc7049dfbad447dc80a18524d914a7b7.html","第八十五条","数字通信"],[55,"计算机软件保护条例","https://xzfg.moj.gov.cn/law/download?LawID=913&t=1785423645547&type=pdf#page=1","第三十三条","数字通信"],[56,"电信业务经营许可管理办法","https://jsca.miit.gov.cn/zwgk/zcwj/wjfb/art/2020/art_ca02b11d4f214af1b2202920498e1bdb.html","第五十三条","数字通信"],[57,"危险废物经营许可证管理办法","https://xzfg.moj.gov.cn/law/download?LawID=994&t=1778305370925&type=pdf#page=1","第三十三条","环保安全"],[58,"非煤矿矿山企业安全生产许可证实施办法","https://www.chinamine-safety.gov.cn/zfxxgk/fdzdgknr/zcfg/bmgz_01/fmks/200906/t20090608_405971.shtml","第五十一条","环保安全"],[59,"安全生产许可证条例","https://wap.miit.gov.cn/zwgk/zcwj/flfg/art/2020/art_e7578da4b6694da8b981041bf2ad4830.html","第二十四条","环保安全"],[61,"废弃电器电子产品回收处理管理条例","https://gdca.miit.gov.cn/ztzl/yhyshjzq/flfg/art/2022/art_e9e7dffeca66497aa5e4f188e9234639.html","第三十五条","环保安全"],[62,"固定资产投资项目节能审查和碳排放评价办法","https://fzggw.cq.gov.cn/zfxxgk/fdzdgknr/lzyj/gjbwgz/202601/t20260126_15354140_wap.html","第三十四条","环保安全"],[63,"中华人民共和国电子商务法","https://wap.miit.gov.cn/zwgk/zcwj/flfg/art/2022/art_fa48eb1becd2411eabf4081c716b62f6.html","第八十九条","批零商贸"],[65,"商业特许经营管理条例","https://xzfg.moj.gov.cn/law/download?LawID=188&t=1778182024105&type=pdf#page=1","第三十四条","批零商贸"],[66,"中华人民共和国消费者权益保护法实施条例","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2024/art_0aea188276a44f0baf940ab95ee00e0a.html","第五十三条","批零商贸"],[69,"贵州省大数据发展应用促进条例","https://www.nda.gov.cn/sjj/swdt/dfdt/1204/20251204210132652573723_mobile.html","第五十一条","贵州地方"],[70,"贵州省安全生产条例","https://www.yp.gov.cn/contents/2023/06/29/receive-daf255b1-f91d-4a7f-ac32-3d15b08873d9.html","第七十五条","贵州地方"],[74,"贵州省优化营商环境条例","https://www.yp.gov.cn/contents/2022/08/12/receive-3f87495a-bace-4c94-9912-cabd0100b748.html","第八十条","贵州地方"],[78,"中华人民共和国能源法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2025/art_feade8b820274803aee1c4a5ecb31bc7.html","第八十条","能源公用"],[79,"中华人民共和国危险化学品安全法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2026/art_4e160e51cc134696a183a5f531f097e5.html","第一百二十七条","环保安全"],[80,"中华人民共和国建筑法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/bgt/art/2023/art_2d49caf1d8b94ec692a02ff3b7cd545d.html","第八十五条","工程地产"],[81,"稀土管理条例","https://www.mee.gov.cn/zcwj/gwywj/202407/t20240701_1080564.shtml","第三十二条","工业制造"],[82,"金融租赁公司管理办法","https://www.hunan.gov.cn/zqt/zcsd/202409/t20240923_33460172.html","第九十九条","金融业务"],[84,"商业银行大额风险暴露管理办法","https://jrj.sh.gov.cn/YWTBZCCX166/20180507/0031-151724.html","第四十七条","金融业务"],[85,"中华人民共和国节约能源法","https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/tzsbs/art/2023/art_0cfc85aa82984eb2b10a5c8b63368bf0.html","第八十七条","工业制造"],[86,"中华人民共和国清洁生产促进法","https://xbj.nea.gov.cn/xxgk/zcfg/gjfl/202311/t20231102_193711.html","第四十二条","工业制造"],[87,"中华人民共和国煤炭法","https://jjjcz.mee.gov.cn/djfg/gjflfg/fl/201104/t20110401_444432.html","第八十一条","能源公用"],[88,"中华人民共和国农村集体经济组织法","https://fgs.moa.gov.cn/flfg/202409/t20240911_6462349.htm","第六十七条","工程地产"],[89,"中华人民共和国网络安全法","https://shca.miit.gov.cn/zwgk/zcwj/flfg/art/2025/art_c502acb4374848e0a7752925c72fe775.html","第八十一条","数字通信"]]
def cn(v):
    d='零一二三四五六七八九'
    if v<10:return d[v]
    if v>=100:return '一百'+(('零' if v<110 else '一' if v<120 else '')+cn(v-100) if v>100 else '')
    return (d[v//10] if v>=20 else '')+'十'+(d[v%10] if v%10 else '')
def get(item):
    key,title,url,last,group=item
    path=out/f'{100+key}.json'
    if path.exists():return
    try:
        assert urlparse(url).hostname.endswith('.gov.cn')
        r=requests.get(url,timeout=23,headers={'User-Agent':'Mozilla/5.0 (compatible; PolicyReader/1.0)'})
        r.raise_for_status()
        assert urlparse(r.url).hostname.endswith('.gov.cn')
        if r.content.startswith(b'%PDF'):
            pdf=fitz.open(stream=r.content,filetype='pdf')
            assert 1<len(pdf)<80
            txt=re.sub(r'\s','',''.join(p.get_text() for p in pdf))
            assert title in txt and last in txt,'pdf text'
            target=out/str(100+key)
            target.mkdir(exist_ok=True)
            for p in pdf:
                p.get_pixmap(matrix=fitz.Matrix(1.75,1.75)).save(str(target/f'{p.number}.jpg'),jpg_quality=81)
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
            flat='\n'.join(lines)
            assert title in re.sub(r'\s','',flat),'title'
            flat=re.sub(r'第\s*([一二三四五六七八九十百零\s]{1,10})条',lambda m:'第'+re.sub(r'\s','',m[1])+'条',flat)
            start=re.search(r'(?m)^第一条',flat)
            assert start,'start'
            pre=flat[:start.start()].splitlines()
            lines=flat[start.start():].splitlines()
            last={26:'第八十二条'}.get(key,last)
            end=next(j for j,l in enumerate(lines) if l.startswith(last))
            lines=lines[:end+1]
            full=''.join(lines)
            num=next(k for k in range(1,200) if last=='第'+cn(k)+'条')
            missing=[k for k in range(1,num+1) if '第'+cn(k)+'条' not in full]
            assert not missing,missing
            assert len(lines[-1])>8 and len(full)>800 and '\ufffd' not in full,'length'
            if pre and '第一章' in pre[-1].replace(' ','') and len(pre[-1])<35:lines.insert(0,pre[-1])
            obj={'lines':lines}
        obj.update(title=title,source=url)
        path.write_text(json.dumps(obj,ensure_ascii=False))
        print('OK',key,obj.get('pages') or lines[-1][:50])
    except Exception as e:print('ERROR',key,type(e).__name__,str(e)[:60])
with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(get,queue))

