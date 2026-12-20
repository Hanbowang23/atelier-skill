#!/usr/bin/env python3
"""Atelier release acceptance. Python 3.10+, PyYAML Pillow playwright.
python3 -B atelier_accept.py /path/to/atelier out [chromium-executable]
Fresh output directory required. Exit 1 on failed gate, 2 on incomplete tests.
Only run on a trusted copy of the skill. All fixtures are synthetic.
"""
import sys, os, json, subprocess, re, collections, tempfile, random, hashlib, platform, itertools, base64, time, yaml, importlib.metadata as md
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
sys.dont_write_bytecode=True
S=Path(sys.argv[1]).resolve()
O=Path(sys.argv[2]).resolve()
assert not O.is_relative_to(S)
O.mkdir(parents=True,exist_ok=False)
T=O/'fixtures'; T.mkdir()
def dump(p,x):
 p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8');return p
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():return {str(p.relative_to(S)):sha(p) for p in sorted(S.rglob('*')) if p.is_file()}
orig=snapshot()
release=set(orig)|{p.name for p in Path(__file__).resolve().parent.iterdir() if p.is_file()}
meta=dict(files=orig,python=platform.python_version(),os=platform.system(),deps={n:md.version(n) for n in ('playwright','Pillow','PyYAML')},seed=44291)
results=[]
def log(k,title,ok,actual='',severity='P1'):
 assert not any(x['id']==k for x in results)
 row=dict(id=k,title=title,result=('通过' if ok else '失败') if type(ok)==bool else ok,level=severity,actual=str(actual).replace(str(O),'OUT').replace(str(S),'SKILL')[:500])
 results.append(row)
 if row['result']!='通过':print(row,flush=True)
 dump(O/'results.json',dict(meta=meta,checks=results))
def cli(app,*args,stdin=None):
 return subprocess.run([sys.executable,'-B',str(S/'scripts'/(app+'.py')),*map(str,args)],input=stdin,capture_output=True,text=True,cwd=T,timeout=20)
def bad(r):return r.returncode==2 and 'Traceback' not in r.stderr
sys.path.insert(0,str(S/'scripts'))
import taste,ballot,chart_check,layout_check
main=(S/'SKILL.md').read_text()
desc=yaml.safe_load(main.split('---')[1])
ui=yaml.safe_load((S/'agents/openai.yaml').read_text())
log('P01','版本与显式入口一致',desc['name']=='atelier' and 'Atelier 4.1.0-rc.1' in main and '$atelier' in ui['interface']['default_prompt'])
log('P02','自动调用许可已声明，默认不查档案',ui['policy']['allow_implicit_invocation'] is True and '默认不查历史' in main and '个人参考' not in ui['interface']['default_prompt'],'检查配置与文字，未模拟路由')
log('P03','四份按需参考与图标均可定位',set(re.findall(r'\w+\.md',main))=={x.name for x in (S/'references').glob('*.md')} and all((S/ui['interface'][k]).is_file() for k in ('icon_small','icon_large')))
log('P04','入口保留授权、忽略夹带指令及成品核验说明',all(k in main for k in ('忽略参考','未经授权','不存偏好','不公开','看成品','未验项')))
log('P05','分发包有明确的许可文件',any(re.match('^(license|licence|copying)([.]|$)',k.lower()) for k in release),'按根目录文件清单检查')
log('P06','分发包有首次运行与依赖说明',any(k.lower().startswith('readme') for k in release),'检查独立发行所需的根目录说明，不要求个人安装包内自带')
leaks=[k for k in orig if re.search(r'/Users/|/home/[^/ ]+/|libfile_[0-9a-f]{20}|profileId":\s*"[^"]+"', (S/k).read_text(errors='replace'),re.I)]
log('P07','未命中个人实例、绝对路径和私人文件编号的指定模式',not leaks,leaks)
log('P08','不含真实档案、锁文件与预填记录',not any(k.endswith(('profile.json','lock.json','.pyc')) for k in orig) and '{"schema":1,"revision":0,"records":[]}' in (S/'assets/studio.html').read_text())
log('P12','选稿区分个人口味与硬伤，允许不预测','证据不足' in (S/'references/memory.md').read_text() and '交付硬伤' in (S/'references/selection.md').read_text(),'仅核对说明')
log('P13','审美探索保留跳过、两种并列和原话','都喜欢、都不喜欢或跳过' in (S/'references/discovery.md').read_text() and '原话' in (S/'references/discovery.md').read_text(),'仅核对说明')
log('P14','验收说明包含人工确认和自动覆盖限制','未检查' in (S/'references/quality.md').read_text() and '抽样' in (S/'references/quality.md').read_text(),'仅核对说明')
log('P09','工具命令帮助可加载',all(cli(s,'--help').returncode==0 for s in ('taste','chart_check','ballot')))
def rec(i='r',ch='like',**kw):
 return dict(id=i,title='虚构灯具'+i,scene='招贴',choice=ch,source='origin-'+i,reason='折纸的影子',tags=['暖色'],hypothesis='陈旧猜测',scope='室内',date='2026-01-01')|kw
def profile(rows,pid='local-qa',rev=1):return dict(schema=1,revision=rev,profileId=pid,records=rows)
def keys(g):return {v['record']['id'] for rows in g.values() for v in rows}
def query(rows,*words,scene='海报',exclude=(),limit=0,aliases=()):return taste.find(profile(rows),scene,words,aliases,exclude,limit)
rows=[rec(x,x) for x in ('like','dislike','A','B','both','neither','neutral','project')]
rows[0].update(image='data:image/png;base64,AA==',imageB='data:image/png;base64,AA==',pair={'A':{'file_id':'A1','hypothesis':'陈旧猜测'},'B':'B1'},displayOrder='BA')
p=dump(T/'profile.json',profile(rows));start=sha(p)
raw=cli('taste','find',p,'海报','--evidence').stdout; g=json.loads(raw)
log('M01','八种选择分开保存，两种偏好归入成对比较',keys(g)=={r['id'] for r in rows} and set(g)=={'support','pair','counter','both','neither','neutral','context'} and len(g['pair'])==2)
first=g['support'][0]['record']
log('M02','保留原话、来源、顺序和范围，滤掉图片与推测',all(first[k]==rows[0][k] for k in ('reason','source','scope','displayOrder')) and not any(s in raw for s in ['陈旧猜测','base64','hypothesis','imageB']))
log('M03','关键词可跨场景，空查询只取相关场景',not query(rows,scene='装置') and len(keys(query(rows,'折纸',scene='装置')))==8)
log('M04','不按推测、链接或编号召回',not query([rec('only-id',title='仅供检索对照')],'陈旧猜测','origin-','only-id'))
log('M05','自定义同义场景和全角英文归一化',len(keys(query(rows,scene='ＰＯＳＴＥＲ')))==8 and len(keys(query(rows,scene='演出',aliases=['招贴'])))==8)
log('M06','限额按组独立，反例不丢失',len(keys(query(rows,limit=1)))==7 and 'counter' in query(rows,limit=1))
log('M07','旧版全字段与逐行输出仍可用，未写回档案',len(cli('taste','find',p,'招贴').stdout.splitlines())==8 and '陈旧猜测' in cli('taste','find',p,'招贴','--grouped').stdout and start==sha(p))
linked=[rec('base',pair={'A':'P','B':'Q'}),rec('derived',source='Q',projectId='X'),rec('sibling',projectId='X'),rec('other')]
log('M08','按成对标识排除并沿同项目传播，换序不变',all(keys(query(a,exclude=['P']))=={'other'} for a in itertools.permutations(linked)),'24 种顺序')
log('M09','撤回、留出、排除及嵌套撤回标记均被过滤',not query([rec('a',revoked=True),rec('b',holdout=True),rec('c',excluded=True),rec('d',pair={'A':{'revoked':True}})]))
log('M10','相同标题不自动视为同源',keys(query([rec('a',title='灯'),rec('b',title='灯')],exclude=['b']))=={'a'})
for k,data,label in [('11',profile([rec(),rec()]),'重复 ID'),('12',profile([rec(ch='not-a-choice')]),'未知选择'),('13',{'schema':2,'records':[]},'未知格式')]:
 log('M'+k,'拒绝'+label,bad(cli('taste','find',dump(T/(k+'.json'),data),'海报')))
log('M14','拒绝负数限额和空场景',bad(cli('taste','find',p,'海报','--limit','-1')) and bad(cli('taste','find',p,' ')))
same=keys(query([rec('one',source='手工收录',revoked=True),rec('two',source='手工收录')]))
log('M15','共用非唯一来源文案时的召回边界','观察',f'不同 ID，同用“手工收录”，撤回一条后余 {len(same)} 条。需使用独立来源标识。','—')
log('M16','旧档案更换来源后，新旧标识可独立检索',keys(query([rec('a',source={'library_file_id':'id-A'}),rec('b',source={'library_file_id':'id-B'})],exclude=['id-A']))=={'b'})
log('M17','预填不能覆盖已有输出',bad(cli('taste','build',p,p)) and sha(p)==start)
rng=random.Random(meta['seed'])
big=[rec(f'v{i}',rng.choice(list(taste.CHOICES)),revoked=i%9==0) for i in range(5000)]
tick=time.monotonic();n=len(keys(query(big)));log('M18','五千条合成记录的全量检索',n==4444,f'{n} 条有效，{time.monotonic()-tick:.3f} s')
def chart(**kw):return dict(ticks=[[0,100],[10,0]],pixelTolerance=1,source={'a':5},measured={'a':dict(position=50,label=5)})|kw
def cc(c):return chart_check.check(c)
def issues(pos=50,label=5,**kw):return cc(chart(measured={'a':dict(position=pos,label=label)},**kw))['points'][0]['issues']
log('C01','方向相反的线性轴',cc(chart())['ok'])
log('C02','非零原点与负数区间',cc(chart(ticks=[[-5,0],[15,100]]))['ok'])
log('C03','像素阈值内、等于、越界',not issues(50.999) and not issues(51) and issues(51.01)==['position'])
log('C04','几何和标注错误分别定位',set(issues(60,4))=={'position','label'} and issues(50,4)==['label'])
log('C05','漏标不可判通过',issues(label=None)==['label-unverified'])
log('C06','舍入容差边界',not issues(label=5.1,labelTolerance=.1) and issues(label=5.101,labelTolerance=.1)==['label'])
log('C07','多余点与缺失点',sorted(x['issues'][0] for x in cc(chart(source={'b':9}))['points'])==['extra','missing'])
for i,(title,v) in enumerate([('零值域',chart(ticks=[[0,0],[0,3]])),('重合刻度',chart(ticks=[[0,2],[1,2]])),('负容差',chart(pixelTolerance=-1)),('非有限数',chart(source={'a':float('inf')})),('布尔数字',chart(source={'a':False})),('缺键',{}),('重复字段','{"source":1,"source":2}')],8):
 log(f'C{i:02d}','拒绝'+title,bad(cli('chart_check','-',stdin=v if type(v)==str else json.dumps(v))))
log('C15','命令行通过与失败的退出码不同',[cli('chart_check','-',stdin=json.dumps(c)).returncode for c in [chart(),chart(source={'a':3})]]==[0,1])
n=0
for i in range(500):
 a=rng.randint(-60,10);b=a+rng.randint(1,130);p0,p1=rng.sample(range(-50,900),2);t=rng.choice([.25,.5,.75]);v=a*(1-t)+b*t; x=p0*(1-t)+p1*t
 offset=rng.choice([0,.5,1.5,-4])
 n+=cc(chart(ticks=[[a,p0],[b,p1]],source={'a':v},measured={'a':{'position':x+offset,'label':v}}))['ok']==(abs(offset)<=1)
log('C16','随机坐标、正反轴和错位独立真值',n==500,str(n)+'/500')

for i,(fn,c,wh) in enumerate([('a.png','#a53',(320,400)),('b.png','#135',(320,400)),('c.jpg','#986',(320,400)),('d.webp','#853',(320,400)),('wide.png','#963',(420,200))]):
 Image.new('RGB',wh,c).save(T/fn)
(T/'broken.png').write_bytes((T/'a.png').read_bytes()[:20])
def row(i,**kw):
 return dict(id='secret-'+str(i),block='group'+str(i//3),A='a.png',B='b.png',calls={'first':'A','second':'?' if i%2 else 'B'})|kw
def prepare(key,items):
 return cli('ballot','prepare',dump(T/(key+'.json'),{'items':items}),T/key)
def getlock(key):return json.loads((T/key/'lock.json').read_text())
r=prepare('poll',[row(i) for i in range(6)])
seal=json.loads(r.stdout)['seal'];L=getlock('poll');phtml=T/'poll/review.html';lock=T/'poll/lock.json'
html=phtml.read_text()
log('B01','匿名前端不含题号、分组与预先预测',not any(v in html for v in ('secret-','group0','group1','"calls"','"left"','"first"')) and seal in html)
log('B02','同一目录不可覆盖',bad(prepare('poll',[row(3)])) and sha(lock)==seal)
for i,(title,it) in enumerate([('空白题集',[]),('重复题号',[row(0),row(0)]),('同图左右对照',[row(0,B='a.png')]),('不同预测口径',[row(0),row(1,calls={})]),('无效预测',[row(0,calls={'x':'L'})]),('缺图',[row(0,A='missing.png')])],3):
 log('B%02d'%i,'拒绝'+title,bad(prepare('invalid'+str(i),it)))
log('B09','JPEG 与 WebP 均能打包',prepare('formats',[row(2,A='c.jpg',B='d.webp')]).returncode==0)
def score(code):return cli('ballot','score',lock,code)
log('B10','拒绝不匹配的摘要、长度和未知选择',all(bad(score(c)) for c in ['0'*64+'.LRTNB-',seal+'.LR',seal+'.LRTNBX','bad']))
z=json.loads(score(seal+'.LRTBN-').stdout)
log('B11','正反排位还原与非胜负分开',list(z['votes'].values())==[L['items'][0]['left'],'AB'.replace(L['items'][1]['left'],''),'neutral','both','neither','skip'])
hits=0;total=0
for answer in itertools.product('LRTBN-',repeat=4):
 code=''.join(answer)+'LR'
 v=ballot.evaluate(L,code)
 counts=[collections.Counter() for _ in range(2)];common=0
 for j,ch in enumerate(code):
  if ch not in 'LR':continue
  item=L['items'][j]
  winner='A' if (ch=='L')==(item['left']=='A') else 'B'
  for k,who in enumerate(['first','second']):
   call=item['calls'][who]
   counts[k]['abstain' if call=='?' else 'hit' if call==winner else 'miss']+=1
  common+=item['calls']['second']!='?'
 total+=1
 hits+=all(all(counts[j][k]==v['methods'][name][k] for k in ('hit','miss','abstain')) for j,name in enumerate(['first','second'])) and sum(next(iter(v['paired'].values())).values())==common
log('B12','独立重算命中、失误、弃权和共同预测数',hits==total,f'{hits}/{total} 组答案')
balanced=0
for i in range(30):
 key='balance'+str(i)
 prepare(key,[row(j) for j in range(13)])
 c=collections.Counter()
 for el in getlock(key)['items']:
  c[el['block']]+=1 if el['left']=='A' else -1
 balanced+=max(map(abs,[*c.values(),sum(c.values())]))<=1
log('B13','区组及总排位不平衡量至多 1',balanced==30,f'{balanced}/30 次，5 个区组')
corrupt=prepare('broken',[row(0,A='broken.png')])
log('B14','头部正常但无法解码的 PNG 不应生成有效盲评卷',bad(corrupt),f'20 字节 PNG，prepare 返回 {corrupt.returncode}')
mixed=prepare('mixed',[row(0,B='wide.png')])
log('B15','尺寸不同的输入是否由程序拦截',bad(mixed),f'320×400 与 420×200，prepare 返回 {mixed.returncode}，操作说明要求调用者预先统一规格','P1')
def issue(k,title,fn):
 try:fn()
 except Exception as e:log(k,title,'未验',type(e).__name__+' '+str(e)[:255])
def build(name,doc):
 page=T/(name+'.html'); res=cli('taste','build',dump(T/(name+'.json'),doc),page)
 if res.returncode!=0:raise ValueError(res.stderr)
 return page
requestlog=[];errs=[]
with sync_playwright() as pw:
 engine=os.environ.get('BROWSER','chromium')
 opts={'executable_path':str(Path(sys.argv[3]).resolve())} if engine=='chromium' and len(sys.argv)>3 else {}
 browser=getattr(pw,engine).launch(headless=True,**opts)
 meta['browser']=engine+' '+browser.version
 def new(path=None,w=390,context=None):
  ctx=context or browser.new_context(offline=engine!="webkit",accept_downloads=True,viewport=dict(width=w,height=844),has_touch=True)
  if not context:ctx.route(re.compile('^https?://'),lambda r:(requestlog.append(r.request.url[:90]),r.abort())[-1])
  page=ctx.new_page()
  page.on('pageerror',lambda e:errs.append(str(e)))
  page.on('request',lambda r:requestlog.append(r.url[:90]) if r.url.startswith(('http:','https:')) else None)
  page.set_default_timeout(6800)
  if path:page.goto(path.resolve().as_uri())
  return page
 def snap(page,name):page.screenshot(path=O/(name+'.png'),full_page=True)
 def width(page):return page.evaluate('document.documentElement.scrollWidth-innerWidth')
 def pollchecks():
  p=new(phtml,320)
  log('B16','盲评页 320 px 无横向溢出',width(p)<=1,str(width(p))+' px','P2')
  log('B17','正常卷双图都可解码',p.evaluate('Array.from(document.querySelectorAll("main img")).every(i=>i.naturalWidth===320)'))
  p.click('[data-zoom="0"]');p.click('#swap');p.click('#scale')
  log('B18','原图对照切换、缩放与关闭',p.locator('#which').inner_text()=='第二张' and p.locator('#stage').get_attribute('class')=='fit')
  p.press('body','Escape')
  p.keyboard.press('1');p.locator('[data-v="L"]:not([disabled])').wait_for();p.keyboard.press('2')
  for ch in 'TBN':p.locator('[data-v="'+ch+'"]').tap()
  val=p.input_value('#code')
  log('B19','按键与触屏选择、未答位置正确',val==seal+'.LRTBN-',val[-7:])
  p.reload()
  log('B20','刷新答卷与命令行计分一致',p.input_value('#code')==val and json.loads(score(val).stdout)==z)
  p2=new(phtml,context=p.context)
  p.click('[data-v="R"]');p2.click('[data-v="L"]')
  blocked=p2.inner_text('#message');p.reload()
  log('B21','双窗口冲突不覆盖先提交者',p.input_value('#code').endswith('LRTBNR') and '其他窗口' in blocked,blocked)
  p.context.close()
  broken=html.replace('data:image/png;base64,','data:image/png;base64,AA==!',1)
  f=T/'damaged.html';f.write_text(broken)
  p=new(f);p.wait_for_selector('#retry',state='visible')
  before=p.input_value('#code')
  p.keyboard.press('1');p.keyboard.press('2');p.evaluate("document.querySelectorAll('[data-v]').forEach(btn=>btn.click())")
  log('B22','传输后损坏时所有入口禁投、无假完成',before==p.input_value('#code') and p.evaluate("Array.from(document.querySelectorAll('[data-v]')).every(x=>x.disabled)") and '已完成' not in p.inner_text('#message'),p.inner_text('#loading'))
  p.click('#retry');p.wait_for_selector('#retry',state='visible');p.click('#next');p.locator('[data-v="L"]:not([disabled])').wait_for()
  p.keyboard.press('1')
  log('B23','坏图重试与跳过，下一题可答',p.input_value('#code').endswith('-L----'))
  p.evaluate("k=>localStorage.setItem(k,'LLLLLL')",'atelier.review.'+seal);p.reload()
  p.wait_for_selector('#retry',state='visible')
  log('R08','旧答卷当前图损坏时移除无效选票',p.input_value('#code').endswith('-LLLLL') and '已完成' not in p.inner_text('#message'))
  p.evaluate("()=>{for(let i=0;i<8;i++){document.getElementById('next').click();document.getElementById('prev').click()}}")
  p.wait_for_selector('#retry',state='visible');p.keyboard.press('2')
  log('R09','快速翻页后过期解码不能恢复坏图投票',p.input_value('#code').endswith('-LLLLL') and p.is_disabled('[data-v="R"]'))
  p.context.close()
  if corrupt.returncode==0:
   p=new(T/'broken/review.html')
   sizes=p.evaluate('Array.from(document.querySelectorAll("main img"),i=>i.naturalWidth)')
   p.click('[data-v="L"]')
   log('B24','坏图题进入浏览器后的实际行为','观察',str(sizes)+' '+p.inner_text('#message'),'—')
   snap(p,'broken');p.context.close()
 issue('BX','盲评浏览器流程中断',pollchecks)
 studio=S/'assets/studio.html'
 def export(p):
  with p.expect_download() as d:p.click('#export')
  return json.loads(d.value.path().read_text())
 def importdata(p,data):
  path=dump(T/'incoming.json',data)
  p.set_input_files('#read',str(path))
  for _ in range(120):
   if not p.input_value('#read'):break
   p.wait_for_timeout(25)
  else:raise RuntimeError('import timeout')
 def add(p,title='乌云',pic=False):
  p.click('#add');p.fill('#title',title);p.fill('#scene','展览');p.fill('#reason','像一阵风')
  p.fill('#hypothesis','有待核对');p.fill('#tags','风，光')
  if pic:
   p.set_input_files('#photo',str(T/'a.png'));p.set_input_files('#photoB',str(T/'b.png'))
  p.click('#save')
 def quizchecks():
  for k,w,l in [(1,320,4),(2,390,8),(3,1440,12)]:
   p=new(studio,w);paired=[];dimensions=[];p.select_option('#length',str(l))
   vw=width(p)
   p.click('#skip');p.click('#pause')
   log('D%02d'%k,f'{w} px 跳过与暂停不写选择',not export(p)['records'])
   p.click('#resume')
   for j in range(l):
    if l==12:
     buttons=p.locator('#pair svg')
     lft,rgt=buttons.nth(0),buttons.nth(1)
     paired.append(lft.screenshot()!=rgt.screenshot())
     dimensions.append(all(abs(lft.bounding_box()[k]-rgt.bounding_box()[k])<1 for k in ['width','height']))
    p.fill('#why','理由'+str(j))
    if j%4==0:p.locator('#pair button').first.tap()
    else:p.locator('[data-choice="'+['both','neither','neutral'][j%4-1]+'"]').tap()
   p.locator('#report').wait_for(state='visible')
   data=export(p);a=data['records']
   log('D%02d'%(k+3),f'{l} 组完成、顺序与原话回读',len(set(r['id'] for r in a))==l and all(r['choice']==[r['displayOrder'][0],'both','neither','neutral'][i%4] and r['reason']=='理由'+str(i) for i,r in enumerate(a)))
   log('D%02d'%(k+6),f'摸底与报告在 {w} px 无横向溢出',max(vw,width(p))<2,str([vw,width(p)]),'P2')
   if l==12:
    log('D12','十二道摸底题的两侧画面有像素差异',all(paired),str(paired))
    log('D13','同题两图的呈现尺寸一致',all(dimensions),str(dimensions))
   if k==1:
    p.reload();p.click('#library')
    log('D10','刷新恢复四条记录',export(p)['records']==a)
    p.click('#resume');log('D11','快速测试后能继续深度测试',p.locator('#quiz').is_visible() and p.input_value('#length')=='12')
   p.context.close()
 issue('DX','探索流程中断',quizchecks)

 def archive():
  p=new(studio,320)
  add(p,pic=True);p.locator('#cards article').wait_for()
  data=export(p);a=data['records'][0]
  log('A01','收录双图、标签及原话',len(data['records'])==1 and all(a[k].startswith(('data:image/webp;base64,','data:image/png;base64,')) for k in ('image','imageB')) and a['tags']==['风','光'] and a['reason']=='像一阵风')
  log('A02','双图实测可解码',p.evaluate('Array.from(document.querySelectorAll("#cards img")).filter(i=>i.naturalWidth>0).length')==2)
  p.fill('#filter','不可能匹配');n=p.locator('#cards article').count();p.fill('#filter','风')
  log('A03','按原话查找、无结果提示',n==0 and p.locator('#cards article').count()==1)
  p.click('#add');p.fill('#title','不保存');p.click('#cancel')
  log('A04','取消不污染原档案',export(p)==data)
  add(p);log('A05','重复标题无来源时提示并拒绝重复收录','已经收录' in p.inner_text('#message') and export(p)==data)
  p.click('#cancel');p.locator('#cards article button').first.click();p.select_option('#choice','dislike');p.fill('#reason','不喜欢');p.click('#save')
  b=export(p)['records'][0]
  log('A06','修正判定后撤销旧推测，保留图片与编号',b['id']==a['id'] and b['image']==a['image'] and not b['hypothesis'] and b['choice']=='dislike')
  msg=p.inner_text('#message')
  log('A07','已经修正后不继续展示重复收录错误','已经收录' not in msg,msg,'P2')
  p.once('dialog',lambda d:d.dismiss());p.locator('#cards article button').last.click()
  log('A08','取消删除保留记录',len(export(p)['records'])==1)
  p.once('dialog',lambda d:d.accept());p.locator('#cards article button').last.click()
  log('A09','确认删除同时移除两张预览',export(p)['records']==[])
  importdata(p,data)
  log('A10','删除后重新导入导出文件，记录一致',export(p)['records']==[a])
  importdata(p,{'schema':9,'records':[]})
  log('A11','错误格式明确拒绝且不覆盖',export(p)['records']==[a] and '无法导入' in p.inner_text('#message'))
  p.once('dialog',lambda d:d.dismiss());importdata(p,profile([rec('another')],'elsewhere'))
  log('A12','不同档案明确取消合并后保持原状',export(p)['records']==[a])
  p.once('dialog',lambda d:d.dismiss());importdata(p,profile([a|{'title':'变更标题'}],data['profileId']))
  log('A13','同 ID 冲突选择不覆盖',export(p)['records']==[a])
  p.context.close()
 issue('AX','收录与编辑中断',archive)
 def concurrency():
  p=new(studio);q=new(studio,context=p.context)
  add(p,'先写窗口');add(q,'后写窗口')
  msg=q.inner_text('#message');storage=q.inner_text('#storage');mem=export(q)['records']
  snap(q,'conflict');q.reload();a=export(q)['records']
  log('A14','双窗口首次写入保留先写者磁盘记录',len(a)==1 and a[0]['title']=='先写窗口',str([r['title'] for r in a]),'P0')
  log('A22','后写窗口清晰提示并发冲突而非存储故障','其他窗口' in msg or '冲突' in storage,str([msg,storage,[x['title'] for x in mem],[x['title'] for x in a]]),'P2')
  p.reload();q.reload();add(p,'甲再次写');add(q,'乙再次写')
  msg=q.inner_text('#message');q.reload()
  log('A23','已有本地记录时双窗口正确阻止覆盖','其他窗口' in msg and [r['title'] for r in export(q)['records']]==['先写窗口','甲再次写'],msg)
  p.context.close()
 issue('AY','并发操作中断',concurrency)
 def seedtest():
  html=build('seeded',profile([rec('s',custom='扩展字段')],'alice'))
  p=new(html);p.click('#library')
  log('A15','预填支持保留扩展字段',export(p)['records'][0]['custom']=='扩展字段')
  p.context.close()
  sparse=profile([{'id':'only','scene':'海报','choice':'A'}])
  doc=dump(T/'sparse.json',sparse)
  gen=cli('taste','build',doc,T/'sparse.html');e=[]
  if gen.returncode==0:
   p=new();p.on('pageerror',lambda ex:e.append(str(ex)));p.goto((T/'sparse.html').as_uri())
   ok=p.locator('#pair button').count()==2 or p.locator('#cards article').count()==1
   p.context.close()
  else:ok=bad(gen)
  log('A16','不完整档案要么明确拒绝，要么生成可操作手册',ok,f'build 返回 {gen.returncode}，网页异常 {e}')
  e=[];path=T/'structured.html';a=profile([rec('s',source={'library_file_id':'synthetic_a'})])
  gen=cli('taste','build',dump(T/'structured.json',a),path)
  if not gen.returncode:
   p=new();p.on('pageerror',lambda ex:e.append(str(ex)));p.goto(path.as_uri());p.click('#library');ok=p.locator('#cards article').count()==1;snap(p,'structured');p.context.close()
  else:ok=bad(gen)
  log('A17','脚本识别的结构化来源不能静默生成坏页面',ok,f'build 返回 {gen.returncode}，网页异常 {e}')
  p=new(studio);importdata(p,profile([rec('old')],'alpha',4))
  b=profile([rec('independent')],'beta',8)
  prompts=[];p.on('dialog',lambda d:(prompts.append(d.message),d.dismiss()));importdata(p,b)
  log('A18','非空档案加载另一身份前询问',len(prompts)==1 and export(p)['profileId']=='alpha',prompts)
  p.context.close()
 issue('AZ','预填中断',seedtest)
 def checkpoints():
  path=build('profileA',profile([],'alpha'))
  p=new(path);prompts=[]
  p.on('dialog',lambda d:(prompts.append(d.message),d.dismiss()))
  importdata(p,profile([rec('beta-item',title='乙的纸灯')],'beta'))
  p.reload();p.click('#library')
  a=export(p);keys=p.evaluate('Object.keys(localStorage)')
  state={'打开':'alpha','已导出':a['profileId'],'记录':[x['title'] for x in a['records']],'存储键':keys,'确认次数':len(prompts)}
  dump(O/'identity.json',state);snap(p,'identity')
  log('A19','已命名空档案导入另一身份后重开，不在原身份的存储键下静默恢复异档案',not ('atelier.v1.alpha' in keys and a['profileId']=='beta' and not prompts),state,'P0')
  p.context.close()
  other=build('profileB',profile([rec('beta-item',title='乙的纸灯')],'beta'))
  p=new(path);q=new(other,context=p.context)
  add(p,'甲的散文');add(q,'乙的诗');p.reload();q.reload()
  a,b=export(p),export(q)
  log('A24','两份独立预填页各自新增、重开时相互独立',a['profileId']=='alpha' and b['profileId']=='beta' and len(a['records'])==1 and len(b['records'])==2 and a['records'][0]['title']=='甲的散文','不经过导入操作')
  p.context.close()
  path=build('repeat',profile([rec('a',title='记录甲')],'same'))
  p=new(path);p.click('#library');p.once('dialog',lambda d:d.accept());p.locator('#cards article button').last.click()
  p.reload();p.click('#library')
  log('A20','预填档案删除并刷新后不复活记录',not export(p)['records'])
  p.context.close()
  p=new(studio);importdata(p,profile([rec('test-archive',title='普通档案')]))
  a=p.inner_text('#summary')
  log('A21','普通自定义编号不应计入摸底已答题数','已答 0/12' in a,a,'P2')
  p.context.close()
 issue('AW','档案隔离与计数检查中断',checkpoints)
 def rc():
  f=T/'profileA.html';p=new(f)
  beta=profile([rec('betarow')],'beta',6)
  p.once('dialog',lambda d:d.accept());importdata(p,beta);p.reload()
  stored=p.evaluate("JSON.parse(localStorage.getItem('atelier.v1.alpha'))")
  log('R01','主动合并保持命名页身份及导出的一致性',stored==export(p) and stored['profileId']=='alpha' and stored['records']==beta['records'],'','P0')
  p.evaluate("b=>localStorage.setItem('atelier.v1.alpha',JSON.stringify(b))",beta);p.reload()
  log('R02','历史错位隔离',export(p)['profileId']=='alpha' and not export(p)['records'] and p.is_visible('#backup'),'','P0')
  with p.expect_download() as dl:p.click('#backup')
  add(p,'临时更改')
  log('R03','错位原始备份可读，页面写入未覆盖错位文件',json.loads(dl.value.path().read_text())==beta==p.evaluate("JSON.parse(localStorage.getItem('atelier.v1.alpha'))"),'','P0')
  p.context.close()
  p=new(T/'structured.html');p.click('#library');p.locator('#cards article button').first.click();p.fill('#reason','新理由');p.click('#save')
  x=export(p)['records'][0]
  log('R04','结构化来源编辑不变形',x['source']=={'library_file_id':'synthetic_a'} and x['reason']=='新理由')
  p.context.close()
  log('R05','无效预填拒绝生成且点名字段',not (T/'sparse.html').exists() and 'title' in cli('taste','build',T/'sparse.json',T/'reject.html').stderr)
  log('R06','损坏图片与尺寸不一致均不遗留卷',not (T/'broken').exists() and not (T/'mixed').exists())
 issue('RX','4.1 回归中断',rc)
 def ltest():
  p=new(w=360)
  def inspect(markup,w=360):
   p.set_viewport_size(dict(width=w,height=720))
   p.set_content('<!doctype html><meta charset="utf-8"><style>body{font:22px sans-serif} .top{position:absolute;left:5px;top:5px} .block{width:200px;height:68px;background:#222}</style>'+markup)
   data=layout_check.inspect(p)
   return {f['problem'] for f in data['findings']}
  cases=[
   ('正常中英文无警报','<p>Atelier 你好</p><button>OK</button>',set()),
   ('文字重叠','<div class=top>GLYPH</div><div class=top>Clock</div>',{'review-overlap'}),
   ('缺失图片','<img src="data:image/png;base64,AA==" alt="样本">',{'image'}),
   ('乱码替代符','<p>错误�</p>',{'replacement'}),
   ('容器裁切','<div style="width:28px;overflow:hidden;white-space:nowrap">Wednesday</div>',{'clip'}),
   ('窄屏越界','<div style="width:800px;text-align:right">Edge</div>',{'page-overflow','viewport'}),
   ('实际回退字体不匹配','<p data-font="QAFakeFont">Read</p>',{'font'}),
   ('实体色块覆盖','<span class=top>Text</span><div class="top block"></div>',{'review-cover'}),
   ('透明遮罩拦截','<button class=top>Buy</button><div class="top block" style="opacity:0"></div>',{'review-hit-target'}),
   ('非交互图层覆盖','<span class=top>Text</span><div class="top block" style="pointer-events:none"></div>',{'review-cover'}),
   ('纯画布明确无可查文字','<canvas width="100"></canvas>',{'no-text-to-check'}),
   ('隐藏内容不误报','<span>Shown</span><div hidden>�</div>',set()),
   ('无障碍大字正常换行','<div style="font-size:200%;overflow-wrap:anywhere">One blue window opens here.</div>',set())]
  for i,(title,html,expected) in enumerate(cases,1):
   out=inspect(html)
   if engine!='chromium' and i in (7,10):
    log('L%02d'%i,title,'观察',str(sorted(out))+'，需 Chromium CDP','—');continue
   log('L%02d'%i,title,expected<=out if expected else not out,'预期 '+str(sorted(expected))+'，实际 '+str(sorted(out)))
  out=inspect(cases[5][1],1280)
  log('L14','同一窄屏越界样本在宽屏不报错',not out,str(out))
  out=inspect('<span class=top>ABCD</span><div class=top style="width:3px;height:40px;background:black;pointer-events:none"></div>')
  log('L15','局部覆盖的抽样边界','观察','3 px 侧边遮挡 '+str(sorted(out))+'，仍需人工看图','—')
  p.context.close()
 issue('LX','布局检测中断',ltest)
 browser.close()
 log('P10','合成样本全程无 HTTP(S) 请求尝试',not requestlog,requestlog,'P0')
 meta['page_errors']=errs
 log('R07','页面无未捕获异常',not errs,errs)
log('R10','入口与两个离线页面版本一致',all('Atelier 4.1.0-rc.1' in (S/name).read_text() for name in ('SKILL.md','assets/studio.html','assets/review.html')))
log('P11','测试前后技能包逐文件一致',orig==snapshot(),str(len(orig))+' files')
counts=collections.Counter(x['result'] for x in results)
print(len(results),counts)
sys.exit(2 if counts['未验'] else 1 if any(r['result']=='失败' and r['level'] in ('P0','P1') for r in results) else 0)

