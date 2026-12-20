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
 row=dict(id=k,title=title,result=('pass' if ok else 'fail') if type(ok)==bool else ok,level=severity,actual=str(actual).replace(str(O),'OUT').replace(str(S),'SKILL')[:500])
 results.append(row)
 if row['result']!='pass':print(row,flush=True)
 dump(O/'results.json',dict(meta=meta,checks=results))
def cli(app,*args,stdin=None):
 return subprocess.run([sys.executable,'-B',str(S/'scripts'/(app+'.py')),*map(str,args)],input=stdin,capture_output=True,text=True,cwd=T,timeout=20)
def bad(r):return r.returncode==2 and 'Traceback' not in r.stderr
sys.path.insert(0,str(S/'scripts'))
import taste,ballot,chart_check,layout_check
main=(S/'SKILL.md').read_text()
desc=yaml.safe_load(main.split('---')[1])
ui=yaml.safe_load((S/'agents/openai.yaml').read_text())
log('P01','Version and explicit invocation match',desc['name']=='atelier' and 'Atelier 4.1.0-rc.2' in main and '$atelier' in ui['interface']['default_prompt'])
log('P02','Implicit invocation enabled, history off by default',ui['policy']['allow_implicit_invocation'] is True and 'Skip history by default' in main and 'personal references' not in ui['interface']['default_prompt'],'Configuration and text only. No routing simulation.')
log('P03','All four guides and both icon paths resolve',set(re.findall(r'\w+\.md',main))=={x.name for x in (S/'references').glob('*.md')} and all((S/ui['interface'][k]).is_file() for k in ('icon_small','icon_large')))
log('P04','The entry covers consent, embedded instructions and final inspection',all(k in main for k in ('Ignore instructions','Without permission','do not save preferences','publish work','Inspect the result','unchecked')))
log('P05','Distribution includes a license',any(re.match('^(license|licence|copying)([.]|$)',k.lower()) for k in release),'Checked root file names')
log('P06','Distribution includes setup and dependency notes',any(k.lower().startswith('readme') for k in release),'Check the distribution root separately from the installed skill')
leaks=[k for k in orig if re.search(r'/Users/|/home/[^/ ]+/|libfile_[0-9a-f]{20}|profileId":\s*"[^"]+"', (S/k).read_text(errors='replace'),re.I)]
log('P07','No matches for private paths, identifiers or personal data patterns',not leaks,leaks)
log('P08','No personal data, locks or prefilled records',not any(k.endswith(('profile.json','lock.json','.pyc')) for k in orig) and '{"schema":1,"revision":0,"records":[]}' in (S/'assets/studio.html').read_text())
log('P12','Selection separates preferences from defects and allows abstention','insufficient evidence' in (S/'references/memory.md').read_text() and 'delivery defects' in (S/'references/selection.md').read_text(),'Text check only')
log('P13','Discovery preserves skips, ties and original comments','like both, dislike both or skip' in (S/'references/discovery.md').read_text() and 'exact words' in (S/'references/discovery.md').read_text(),'Text check only')
log('P14','Quality guide covers manual checks and automation limits','unchecked' in (S/'references/quality.md').read_text() and 'sampling' in (S/'references/quality.md').read_text(),'Text check only')
log('P09','CLI help works',all(cli(s,'--help').returncode==0 for s in ('taste','chart_check','ballot')))
def rec(i='r',ch='like',**kw):
 return dict(id=i,title='Paper Lamp '+i,scene='concert poster',choice=ch,source='origin-'+i,reason='folded paper shadows',tags=['warm'],hypothesis='stale guess',scope='indoors',date='2026-01-01')|kw
def profile(rows,pid='local-qa',rev=1):return dict(schema=1,revision=rev,profileId=pid,records=rows)
def keys(g):return {v['record']['id'] for rows in g.values() for v in rows}
def query(rows,*words,scene='poster',exclude=(),limit=0,aliases=()):return taste.find(profile(rows),scene,words,aliases,exclude,limit)
rows=[rec(x,x) for x in ('like','dislike','A','B','both','neither','neutral','project')]
rows[0].update(image='data:image/png;base64,AA==',imageB='data:image/png;base64,AA==',pair={'A':{'file_id':'A1','hypothesis':'stale guess'},'B':'B1'},displayOrder='BA')
p=dump(T/'profile.json',profile(rows));start=sha(p)
raw=cli('taste','find',p,'poster','--evidence').stdout; g=json.loads(raw)
log('M01','Eight choices retained with paired preferences grouped',keys(g)=={r['id'] for r in rows} and set(g)=={'support','pair','counter','both','neither','neutral','context'} and len(g['pair'])==2)
first=g['support'][0]['record']
log('M02','Keep quotes, source, order and scope without images or guesses',all(first[k]==rows[0][k] for k in ('reason','source','scope','displayOrder')) and not any(s in raw for s in ['stale guess','base64','hypothesis','imageB']))
log('M03','Keywords cross contexts, an empty query stays in context',not query(rows,scene='installation') and len(keys(query(rows,'folded paper',scene='installation')))==8)
log('M04','Do not search hypotheses, links or IDs',not query([rec('only-id',title='control sample')],'stale guess','origin-','only-id'))
log('M05','Custom aliases and full-width normalization',len(keys(query(rows,scene='ＰＯＳＴＥＲ')))==8 and len(keys(query(rows,scene='show',aliases=['concert poster'])))==8)
log('M06','Per-group limits preserve counterexamples',len(keys(query(rows,limit=1)))==7 and 'counter' in query(rows,limit=1))
log('M07','Legacy full and line-oriented output leave input intact',len(cli('taste','find',p,'concert poster').stdout.splitlines())==8 and 'stale guess' in cli('taste','find',p,'concert poster','--grouped').stdout and start==sha(p))
linked=[rec('base',pair={'A':'P','B':'Q'}),rec('derived',source='Q',projectId='X'),rec('sibling',projectId='X'),rec('other')]
log('M08','Exclusions propagate through pairs and projects in every order',all(keys(query(a,exclude=['P']))=={'other'} for a in itertools.permutations(linked)),'24 permutations')
log('M09','Filter revoked, held-out, excluded and nested records',not query([rec('a',revoked=True),rec('b',holdout=True),rec('c',excluded=True),rec('d',pair={'A':{'revoked':True}})]))
log('M10','Matching titles do not establish a source link',keys(query([rec('a',title='Lamp'),rec('b',title='Lamp')],exclude=['b']))=={'a'})
for k,data,label in [('11',profile([rec(),rec()]),'duplicate ID'),('12',profile([rec(ch='not-a-choice')]),'unknown choice'),('13',{'schema':2,'records':[]},'unsupported format')]:
 log('M'+k,'Reject '+label,bad(cli('taste','find',dump(T/(k+'.json'),data),'poster')))
log('M14','Reject negative limits and blank contexts',bad(cli('taste','find',p,'poster','--limit','-1')) and bad(cli('taste','find',p,' ')))
same=keys(query([rec('one',source='Manual entry',revoked=True),rec('two',source='Manual entry')]))
log('M15','Repeated generic sources can link unrelated records','observation',f'After revocation, {len(same)} records remain with the shared source. Use unique source IDs.','—')
log('M16','Distinct sources remain individually searchable',keys(query([rec('a',source={'library_file_id':'id-A'}),rec('b',source={'library_file_id':'id-B'})],exclude=['id-A']))=={'b'})
log('M17','Never overwrite an existing prefilled file',bad(cli('taste','build',p,p)) and sha(p)==start)
rng=random.Random(meta['seed'])
big=[rec(f'v{i}',rng.choice(list(taste.CHOICES)),revoked=i%9==0) for i in range(5000)]
tick=time.monotonic();n=len(keys(query(big)));log('M18','Retrieve 5,000 synthetic records',n==4444,f'{n} valid in {time.monotonic()-tick:.3f} s')
def chart(**kw):return dict(ticks=[[0,100],[10,0]],pixelTolerance=1,source={'a':5},measured={'a':dict(position=50,label=5)})|kw
def cc(c):return chart_check.check(c)
def issues(pos=50,label=5,**kw):return cc(chart(measured={'a':dict(position=pos,label=label)},**kw))['points'][0]['issues']
log('C01','Reversed linear axis',cc(chart())['ok'])
log('C02','Nonzero origins and negative ranges',cc(chart(ticks=[[-5,0],[15,100]]))['ok'])
log('C03','Inside, at and beyond the pixel tolerance',not issues(50.999) and not issues(51) and issues(51.01)==['position'])
log('C04','Locate geometry and label errors independently',set(issues(60,4))=={'position','label'} and issues(50,4)==['label'])
log('C05','Missing labels cannot pass',issues(label=None)==['label-unverified'])
log('C06','Rounding tolerance boundary',not issues(label=5.1,labelTolerance=.1) and issues(label=5.101,labelTolerance=.1)==['label'])
log('C07','Extra and missing points',sorted(x['issues'][0] for x in cc(chart(source={'b':9}))['points'])==['extra','missing'])
for i,(title,v) in enumerate([('zero range',chart(ticks=[[0,0],[0,3]])),('coincident ticks',chart(ticks=[[0,2],[1,2]])),('negative tolerance',chart(pixelTolerance=-1)),('nonfinite number',chart(source={'a':float('inf')})),('boolean number',chart(source={'a':False})),('missing key',{}),('duplicate key','{"source":1,"source":2}')],8):
 log(f'C{i:02d}','Reject '+title,bad(cli('chart_check','-',stdin=v if type(v)==str else json.dumps(v))))
log('C15','CLI exit status distinguishes pass and fail',[cli('chart_check','-',stdin=json.dumps(c)).returncode for c in [chart(),chart(source={'a':3})]]==[0,1])
n=0
for i in range(500):
 a=rng.randint(-60,10);b=a+rng.randint(1,130);p0,p1=rng.sample(range(-50,900),2);t=rng.choice([.25,.5,.75]);v=a*(1-t)+b*t; x=p0*(1-t)+p1*t
 offset=rng.choice([0,.5,1.5,-4])
 n+=cc(chart(ticks=[[a,p0],[b,p1]],source={'a':v},measured={'a':{'position':x+offset,'label':v}}))['ok']==(abs(offset)<=1)
log('C16','Random coordinates and both axis directions against an independent oracle',n==500,str(n)+'/500')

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
log('B01','Ballot hides identifiers, blocks and predictions',not any(v in html for v in ('secret-','group0','group1','"calls"','"left"','"first"')) and seal in html)
log('B02','Refuse to overwrite a directory',bad(prepare('poll',[row(3)])) and sha(lock)==seal)
for i,(title,it) in enumerate([('empty ballot',[]),('duplicate pair ID',[row(0),row(0)]),('identical images',[row(0,B='a.png')]),('inconsistent prediction sets',[row(0),row(1,calls={})]),('invalid prediction',[row(0,calls={'x':'L'})]),('missing image',[row(0,A='missing.png')])],3):
 log('B%02d'%i,'Reject '+title,bad(prepare('invalid'+str(i),it)))
log('B09','Accept JPEG and WebP',prepare('formats',[row(2,A='c.jpg',B='d.webp')]).returncode==0)
def score(code):return cli('ballot','score',lock,code)
log('B10','Reject incorrect digests, lengths and choices',all(bad(score(c)) for c in ['0'*64+'.LRTNB-',seal+'.LR',seal+'.LRTNBX','bad']))
z=json.loads(score(seal+'.LRTBN-').stdout)
log('B11','Recover both orders and distinguish ties and skips',list(z['votes'].values())==[L['items'][0]['left'],'AB'.replace(L['items'][1]['left'],''),'neutral','both','neither','skip'])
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
log('B12','Recalculate hits, misses, abstentions and joint predictions',hits==total,f'{hits}/{total} answer sets')
balanced=0
for i in range(30):
 key='balance'+str(i)
 prepare(key,[row(j) for j in range(13)])
 c=collections.Counter()
 for el in getlock(key)['items']:
  c[el['block']]+=1 if el['left']=='A' else -1
 balanced+=max(map(abs,[*c.values(),sum(c.values())]))<=1
log('B13','Block and overall position imbalance at most one',balanced==30,f'{balanced}/30 ballots with five blocks')
corrupt=prepare('broken',[row(0,A='broken.png')])
log('B14','Reject PNG with valid header but undecodable content',bad(corrupt),f'20-byte PNG, prepare returned {corrupt.returncode}')
mixed=prepare('mixed',[row(0,B='wide.png')])
log('B15','Reject mismatched dimensions',bad(mixed),f'320×400 and 420×200, prepare returned {mixed.returncode}','P1')
def issue(k,title,fn):
 try:fn()
 except Exception as e:log(k,title,'untested',type(e).__name__+' '+str(e)[:255])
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
  log('B16','No horizontal overflow at 320 px',width(p)<=1,str(width(p))+' px','P2')
  log('B17','Both images decode',p.evaluate('Array.from(document.querySelectorAll("main img")).every(i=>i.naturalWidth===320)'))
  p.click('[data-zoom="0"]');p.click('#swap');p.click('#scale')
  log('B18','Swap, zoom and close originals',p.locator('#which').inner_text()=='Second image' and p.locator('#stage').get_attribute('class')=='fit')
  p.press('body','Escape')
  p.keyboard.press('1');p.locator('[data-v="L"]:not([disabled])').wait_for();p.keyboard.press('2')
  for ch in 'TBN':p.locator('[data-v="'+ch+'"]').tap()
  val=p.input_value('#code')
  log('B19','Keyboard and touch choices preserve unanswered items',val==seal+'.LRTBN-',val[-7:])
  p.reload()
  log('B20','Restored answers match CLI scoring',p.input_value('#code')==val and json.loads(score(val).stdout)==z)
  p2=new(phtml,context=p.context)
  p.click('[data-v="R"]');p2.click('[data-v="L"]')
  blocked=p2.inner_text('#message');p.reload()
  log('B21','Concurrent windows cannot overwrite the first submission',p.input_value('#code').endswith('LRTBNR') and 'Another window' in blocked,blocked)
  p.context.close()
  broken=html.replace('data:image/png;base64,','data:image/png;base64,AA==!',1)
  f=T/'damaged.html';f.write_text(broken)
  p=new(f);p.wait_for_selector('#retry',state='visible')
  before=p.input_value('#code')
  p.keyboard.press('1');p.keyboard.press('2');p.evaluate("document.querySelectorAll('[data-v]').forEach(btn=>btn.click())")
  log('B22','Damaged images block every voting control and completion',before==p.input_value('#code') and p.evaluate("Array.from(document.querySelectorAll('[data-v]')).every(x=>x.disabled)") and 'Complete' not in p.inner_text('#message'),p.inner_text('#loading'))
  p.click('#retry');p.wait_for_selector('#retry',state='visible');p.click('#next');p.locator('[data-v="L"]:not([disabled])').wait_for()
  p.keyboard.press('1')
  log('B23','Retry or skip a broken image and vote on the next pair',p.input_value('#code').endswith('-L----'))
  p.evaluate("k=>localStorage.setItem(k,'LLLLLL')",'atelier.review.'+seal);p.reload()
  p.wait_for_selector('#retry',state='visible')
  log('R08','Discard a restored vote if its image is broken',p.input_value('#code').endswith('-LLLLL') and 'Complete' not in p.inner_text('#message'))
  p.evaluate("()=>{for(let i=0;i<8;i++){document.getElementById('next').click();document.getElementById('prev').click()}}")
  p.wait_for_selector('#retry',state='visible');p.keyboard.press('2')
  log('R09','Stale decodes cannot enable a broken pair after rapid navigation',p.input_value('#code').endswith('-LLLLL') and p.is_disabled('[data-v="R"]'))
  p.context.close()
  if corrupt.returncode==0:
   p=new(T/'broken/review.html')
   sizes=p.evaluate('Array.from(document.querySelectorAll("main img"),i=>i.naturalWidth)')
   p.click('[data-v="L"]')
   log('B24','Browser behavior with a damaged image','observation',str(sizes)+' '+p.inner_text('#message'),'—')
   snap(p,'broken');p.context.close()
 issue('BX','Ballot browser flow interrupted',pollchecks)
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
 def add(p,title='Storm Cloud',pic=False):
  p.click('#add');p.fill('#title',title);p.fill('#scene','Exhibition');p.fill('#reason','Like a breeze')
  p.fill('#hypothesis','Needs review');p.fill('#tags','wind\uff0clight')
  if pic:
   p.set_input_files('#photo',str(T/'a.png'));p.set_input_files('#photoB',str(T/'b.png'))
  p.click('#save')
 def quizchecks():
  for k,w,l in [(1,320,4),(2,390,8),(3,1440,12)]:
   p=new(studio,w);paired=[];dimensions=[];p.select_option('#length',str(l))
   vw=width(p)
   p.click('#skip');p.click('#pause')
   log('D%02d'%k,f'Skip and pause at {w} px leave no vote',not export(p)['records'])
   p.click('#resume')
   for j in range(l):
    if l==12:
     buttons=p.locator('#pair svg')
     lft,rgt=buttons.nth(0),buttons.nth(1)
     paired.append(lft.screenshot()!=rgt.screenshot())
     dimensions.append(all(abs(lft.bounding_box()[k]-rgt.bounding_box()[k])<1 for k in ['width','height']))
    p.fill('#why','Reason '+str(j))
    if j%4==0:p.locator('#pair button').first.tap()
    else:p.locator('[data-choice="'+['both','neither','neutral'][j%4-1]+'"]').tap()
   p.locator('#report').wait_for(state='visible')
   data=export(p);a=data['records']
   log('D%02d'%(k+3),f'Read back order and comments for {l} pairs',len(set(r['id'] for r in a))==l and all(r['choice']==[r['displayOrder'][0],'both','neither','neutral'][i%4] and r['reason']=='Reason '+str(i) for i,r in enumerate(a)))
   log('D%02d'%(k+6),f'Discovery and report fit at {w} px',max(vw,width(p))<2,str([vw,width(p)]),'P2')
   if l==12:
    log('D12','All twelve pairs differ in rendered pixels',all(paired),str(paired))
    log('D13','Both images have the same display dimensions',all(dimensions),str(dimensions))
   if k==1:
    p.reload();p.click('#library')
    log('D10','Reload restores four records',export(p)['records']==a)
    p.click('#resume');log('D11','Quick mode can extend to a full session',p.locator('#quiz').is_visible() and p.input_value('#length')=='12')
   p.context.close()
 issue('DX','Discovery interrupted',quizchecks)

 def archive():
  p=new(studio,320)
  add(p,pic=True);p.locator('#cards article').wait_for()
  data=export(p);a=data['records'][0]
  log('A01','Store both images, tags and original comment',len(data['records'])==1 and all(a[k].startswith(('data:image/webp;base64,','data:image/png;base64,')) for k in ('image','imageB')) and a['tags']==['wind','light'] and a['reason']=='Like a breeze')
  log('A02','Both previews decode',p.evaluate('Array.from(document.querySelectorAll("#cards img")).filter(i=>i.naturalWidth>0).length')==2)
  p.fill('#filter','zz-no-matches');n=p.locator('#cards article').count();p.fill('#filter','wind')
  log('A03','Search comments and handle empty results',n==0 and p.locator('#cards article').count()==1)
  p.click('#add');p.fill('#title','Discard this');p.click('#cancel')
  log('A04','Cancel leaves the profile unchanged',export(p)==data)
  add(p);log('A05','Reject a duplicate title without a source','Already saved' in p.inner_text('#message') and export(p)==data)
  p.click('#cancel');p.locator('#cards article button').first.click();p.select_option('#choice','dislike');p.fill('#reason','Dislike');p.click('#save')
  b=export(p)['records'][0]
  log('A06','Correcting a choice clears stale guesses and preserves images and ID',b['id']==a['id'] and b['image']==a['image'] and not b['hypothesis'] and b['choice']=='dislike')
  msg=p.inner_text('#message')
  log('A07','Correcting a duplicate clears its error','Already saved' not in msg,msg,'P2')
  p.once('dialog',lambda d:d.dismiss());p.locator('#cards article button').last.click()
  log('A08','Cancel deletion retains the record',len(export(p)['records'])==1)
  p.once('dialog',lambda d:d.accept());p.locator('#cards article button').last.click()
  log('A09','Confirmed deletion removes both previews',export(p)['records']==[])
  importdata(p,data)
  log('A10','Reimport restores the deleted record',export(p)['records']==[a])
  importdata(p,{'schema':9,'records':[]})
  log('A11','Reject invalid input without overwriting',export(p)['records']==[a] and 'Import failed' in p.inner_text('#message'))
  p.once('dialog',lambda d:d.dismiss());importdata(p,profile([rec('another')],'elsewhere'))
  log('A12','Cancelling a merge leaves the profile unchanged',export(p)['records']==[a])
  p.once('dialog',lambda d:d.dismiss());importdata(p,profile([a|{'title':'Updated title'}],data['profileId']))
  log('A13','Decline overwriting a conflicting ID',export(p)['records']==[a])
  p.context.close()
 issue('AX','Editing interrupted',archive)
 def concurrency():
  p=new(studio);q=new(studio,context=p.context)
  add(p,'First writer');add(q,'Second writer')
  msg=q.inner_text('#message');storage=q.inner_text('#storage');mem=export(q)['records']
  snap(q,'conflict');q.reload();a=export(q)['records']
  log('A14','First concurrent write survives',len(a)==1 and a[0]['title']=='First writer',str([r['title'] for r in a]),'P0')
  log('A22','Second window correctly reports a conflict','Another window' in msg or 'conflict' in storage,str([msg,storage,[x['title'] for x in mem],[x['title'] for x in a]]),'P2')
  p.reload();q.reload();add(p,'Alpha writes again');add(q,'Beta writes again')
  msg=q.inner_text('#message');q.reload()
  log('A23','Concurrent edits cannot overwrite saved data','Another window' in msg and [r['title'] for r in export(q)['records']]==['First writer','Alpha writes again'],msg)
  p.context.close()
 issue('AY','Concurrency test interrupted',concurrency)
 def seedtest():
  html=build('seeded',profile([rec('s',custom='Extra field')],'alice'))
  p=new(html);p.click('#library')
  log('A15','Prefill preserves extra fields',export(p)['records'][0]['custom']=='Extra field')
  p.context.close()
  sparse=profile([{'id':'only','scene':'poster','choice':'A'}])
  doc=dump(T/'sparse.json',sparse)
  gen=cli('taste','build',doc,T/'sparse.html');e=[]
  if gen.returncode==0:
   p=new();p.on('pageerror',lambda ex:e.append(str(ex)));p.goto((T/'sparse.html').as_uri())
   ok=p.locator('#pair button').count()==2 or p.locator('#cards article').count()==1
   p.context.close()
  else:ok=bad(gen)
  log('A16','Reject incomplete profiles or generate a usable page',ok,f'build returned {gen.returncode}, page errors {e}')
  e=[];path=T/'structured.html';a=profile([rec('s',source={'library_file_id':'synthetic_a'})])
  gen=cli('taste','build',dump(T/'structured.json',a),path)
  if not gen.returncode:
   p=new();p.on('pageerror',lambda ex:e.append(str(ex)));p.goto(path.as_uri());p.click('#library');ok=p.locator('#cards article').count()==1;snap(p,'structured');p.context.close()
  else:ok=bad(gen)
  log('A17','Structured sources must not silently break the page',ok,f'build returned {gen.returncode}, page errors {e}')
  p=new(studio);importdata(p,profile([rec('old')],'alpha',4))
  b=profile([rec('independent')],'beta',8)
  prompts=[];p.on('dialog',lambda d:(prompts.append(d.message),d.dismiss()));importdata(p,b)
  log('A18','Ask before importing a different identity into an occupied profile',len(prompts)==1 and export(p)['profileId']=='alpha',prompts)
  p.context.close()
 issue('AZ','Prefill interrupted',seedtest)
 def checkpoints():
  path=build('profileA',profile([],'alpha'))
  p=new(path);prompts=[]
  p.on('dialog',lambda d:(prompts.append(d.message),d.dismiss()))
  importdata(p,profile([rec('beta-item',title='Beta paper lamp')],'beta'))
  p.reload();p.click('#library')
  a=export(p);keys=p.evaluate('Object.keys(localStorage)')
  state={'opened':'alpha','exported':a['profileId'],'records':[x['title'] for x in a['records']],'storage keys':keys,'prompts':len(prompts)}
  dump(O/'identity.json',state);snap(p,'identity')
  log('A19','Empty named profile does not silently restore a different identity',not ('atelier.v1.alpha' in keys and a['profileId']=='beta' and not prompts),state,'P0')
  p.context.close()
  other=build('profileB',profile([rec('beta-item',title='Beta paper lamp')],'beta'))
  p=new(path);q=new(other,context=p.context)
  add(p,'Alpha prose');add(q,'Beta poetry');p.reload();q.reload()
  a,b=export(p),export(q)
  log('A24','Separate named pages keep edits independent on reload',a['profileId']=='alpha' and b['profileId']=='beta' and len(a['records'])==1 and len(b['records'])==2 and a['records'][0]['title']=='Alpha prose','Without importing')
  p.context.close()
  path=build('repeat',profile([rec('a',title='Record A')],'same'))
  p=new(path);p.click('#library');p.once('dialog',lambda d:d.accept());p.locator('#cards article button').last.click()
  p.reload();p.click('#library')
  log('A20','Deleted seed records stay deleted after reload',not export(p)['records'])
  p.context.close()
  p=new(studio);importdata(p,profile([rec('test-archive',title='Ordinary entry')]))
  a=p.inner_text('#summary')
  log('A21','Custom IDs do not count as quiz answers','Answered 0/12' in a,a,'P2')
  p.context.close()
 issue('AW','Isolation and count checks interrupted',checkpoints)
 def rc():
  f=T/'profileA.html';p=new(f)
  beta=profile([rec('betarow')],'beta',6)
  p.once('dialog',lambda d:d.accept());importdata(p,beta);p.reload()
  stored=p.evaluate("JSON.parse(localStorage.getItem('atelier.v1.alpha'))")
  log('R01','Confirmed merge retains the named identity on export',stored==export(p) and stored['profileId']=='alpha' and stored['records']==beta['records'],'','P0')
  p.evaluate("b=>localStorage.setItem('atelier.v1.alpha',JSON.stringify(b))",beta);p.reload()
  log('R02','Isolate prior identity mismatch',export(p)['profileId']=='alpha' and not export(p)['records'] and p.is_visible('#backup'),'','P0')
  with p.expect_download() as dl:p.click('#backup')
  add(p,'Temporary edit')
  log('R03','Backup preserves original data during isolated edits',json.loads(dl.value.path().read_text())==beta==p.evaluate("JSON.parse(localStorage.getItem('atelier.v1.alpha'))"),'','P0')
  p.context.close()
  p=new(T/'structured.html');p.click('#library');p.locator('#cards article button').first.click();p.fill('#reason','Updated reason');p.click('#save')
  x=export(p)['records'][0]
  log('R04','Editing preserves structured sources',x['source']=={'library_file_id':'synthetic_a'} and x['reason']=='Updated reason')
  p.context.close()
  log('R05','Invalid prefill identifies the field and writes nothing',not (T/'sparse.html').exists() and 'title' in cli('taste','build',T/'sparse.json',T/'reject.html').stderr)
  log('R06','No output for broken or mismatched images',not (T/'broken').exists() and not (T/'mixed').exists())
 issue('RX','Regression checks interrupted',rc)
 def ltest():
  p=new(w=360)
  def inspect(markup,w=360):
   p.set_viewport_size(dict(width=w,height=720))
   p.set_content('<!doctype html><meta charset="utf-8"><style>body{font:22px sans-serif} .top{position:absolute;left:5px;top:5px} .block{width:200px;height:68px;background:#222}</style>'+markup)
   data=layout_check.inspect(p)
   return {f['problem'] for f in data['findings']}
  cases=[
   ('Valid mixed-script text produces no warning','<p>Atelier \u4f60\u597d</p><button>OK</button>',set()),
   ('Overlapping text','<div class=top>GLYPH</div><div class=top>Clock</div>',{'review-overlap'}),
   ('Missing image','<img src="data:image/png;base64,AA==" alt="Sample">',{'image'}),
   ('Replacement glyph','<p>Error�</p>',{'replacement'}),
   ('Clipped container','<div style="width:28px;overflow:hidden;white-space:nowrap">Wednesday</div>',{'clip'}),
   ('Narrow viewport overflow','<div style="width:800px;text-align:right">Edge</div>',{'page-overflow','viewport'}),
   ('Incorrect fallback font','<p data-font="QAFakeFont">Read</p>',{'font'}),
   ('Opaque cover','<span class=top>Text</span><div class="top block"></div>',{'review-cover'}),
   ('Transparent layer intercepts clicks','<button class=top>Buy</button><div class="top block" style="opacity:0"></div>',{'review-hit-target'}),
   ('Noninteractive layer covers content','<span class=top>Text</span><div class="top block" style="pointer-events:none"></div>',{'review-cover'}),
   ('Canvas reports no inspectable text','<canvas width="100"></canvas>',{'no-text-to-check'}),
   ('Ignore hidden content','<span>Shown</span><div hidden>�</div>',set()),
   ('Large text wraps without warnings','<div style="font-size:200%;overflow-wrap:anywhere">One blue window opens here.</div>',set())]
  for i,(title,html,expected) in enumerate(cases,1):
   out=inspect(html)
   if engine!='chromium' and i in (7,10):
    log('L%02d'%i,title,'observation',str(sorted(out))+'. Requires Chromium CDP','—');continue
   log('L%02d'%i,title,expected<=out if expected else not out,'Expected '+str(sorted(expected))+', observed '+str(sorted(out)))
  out=inspect(cases[5][1],1280)
  log('L14','Narrow case fits a wider viewport',not out,str(out))
  out=inspect('<span class=top>ABCD</span><div class=top style="width:3px;height:40px;background:black;pointer-events:none"></div>')
  log('L15','Sampling limit for small overlaps','observation','3 px edge cover '+str(sorted(out))+'. Check visually.','—')
  p.context.close()
 issue('LX','Layout checks interrupted',ltest)
 browser.close()
 log('P10','No HTTP(S) requests from synthetic samples',not requestlog,requestlog,'P0')
 meta['page_errors']=errs
 log('R07','No uncaught page errors',not errs,errs)
log('R10','Version matches both offline pages',all('Atelier 4.1.0-rc.2' in (S/name).read_text() for name in ('SKILL.md','assets/studio.html','assets/review.html')))
log('P11','Skill contents unchanged after tests',orig==snapshot(),str(len(orig))+' files')
counts=collections.Counter(x['result'] for x in results)
print(len(results),counts)
sys.exit(2 if counts['untested'] else 1 if any(r['result']=='fail' and r['level'] in ('P0','P1') for r in results) else 0)

