import gzip,hashlib,json,os,re,tarfile,urllib.request
BASE=os.path.expanduser('~/workspace/p175-silent-contract');RAW=os.path.join(BASE,'raw');os.makedirs(RAW,exist_ok=True)
RE=re.compile(r'^([a-z0-9][a-z0-9@._+-]*)(?:(>=|<=|=|>|<)([^\s:]+))?$')
def parse(e):
 m=RE.match(e.strip()) if isinstance(e,str) else None
 return m.group(1) if m else None
def fetch(url,dest):
 if os.path.exists(dest) and os.path.getsize(dest)>0:return 'cached'
 req=urllib.request.Request(url,headers={'User-Agent':'p175-pilot'})
 with urllib.request.urlopen(req,timeout=120) as r,open(dest+'.part','wb') as f:
  while c:=r.read(1<<20):f.write(c)
 os.rename(dest+'.part',dest);return 'downloaded'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for c in iter(lambda:f.read(1<<20),b''):h.update(c)
 return h.hexdigest()
def official(path):
 names,prov=set(),set()
 with tarfile.open(path,'r:gz') as tf:
  for mem in tf.getmembers():
   if not mem.name.endswith('/desc'):continue
   sec=None
   for line in tf.extractfile(mem).read().decode('utf-8','replace').splitlines():
    line=line.strip()
    if line.startswith('%') and line.endswith('%'):sec=line;continue
    if not line:continue
    if sec=='%NAME%':names.add(line)
    elif sec=='%PROVIDES%':
     p=parse(line)
     if p:prov.add(p)
 return names,prov
def classify(entries,universe,selfname=''):
 sup,absent,uns=[],[],0
 for e in entries or []:
  p=parse(e)
  if p is None:uns+=1;continue
  if p==selfname:continue
  sup.append({'entry':e,'name':p})
  if p not in universe:absent.append(p)
 if not sup:return 'NOT_DECLARANT',sup,absent,uns
 return ('F' if absent else ('U' if uns else 'N')),sup,absent,uns
def controls():
 uni={'git','python','java-runtime'}
 cases=[(['git'],'N'),(['gone-xyz'],'F'),(['python>=3.10'],'N'),(['java-runtime'],'N'),
 (['gone<2'],'F'),(['Bad Name!'],'NOT_DECLARANT'),(['git','Bad!'],'U'),(['selfpkg'],'NOT_DECLARANT'),
 ([],'NOT_DECLARANT'),(['git','gone'],'F'),(['python=3.12'],'N'),(['libfoo.so=1'],'F')]
 out=[]
 for e,exp in cases:
  cls,*_=classify(e,uni,'selfpkg');out.append({'entries':e,'expected':exp,'got':cls,'pass':cls==exp})
 return out
def main():
 sources={'aur-meta.json.gz':'https://aur.archlinux.org/packages-meta-ext-v1.json.gz',
 'core.db':'https://geo.mirror.pkgbuild.com/core/os/x86_64/core.db',
 'extra.db':'https://geo.mirror.pkgbuild.com/extra/os/x86_64/extra.db',
 'multilib.db':'https://geo.mirror.pkgbuild.com/multilib/os/x86_64/multilib.db'}
 hashes={}
 for fn,url in sources.items():
  d=os.path.join(RAW,fn);fetch(url,d);hashes[fn]={'sha256':sha(d),'bytes':os.path.getsize(d)}
 aur=json.load(gzip.open(os.path.join(RAW,'aur-meta.json.gz'),'rt'))
 universe={r['Name'] for r in aur if r.get('Name')}
 for r in aur:
  for e in r.get('Provides') or []:
   p=parse(e)
   if p:universe.add(p)
 off_sizes={}
 for repo in ('core','extra','multilib'):
  n,p=official(os.path.join(RAW,repo+'.db'));off_sizes[repo]=[len(n),len(p)];universe|=n|p
 decl=[]
 for r in aur:
  if r.get('Maintainer') is not None:continue
  cls,sup,absent,uns=classify(r.get('Conflicts'),universe,r['Name'])
  if cls=='NOT_DECLARANT':continue
  decl.append({'name':r['Name'],'version':r.get('Version'),'class':cls,'supported':sup,'absent':absent,'unsupported':uns,
   'sens_F':any('.so' not in a for a in absent),
   'hash':hashlib.sha256(('p175:'+r['Name']).encode()).hexdigest()})
 decl.sort(key=lambda x:x['hash']);pilot=decl[:36]
 # replay from cached snapshot reparse
 aur2=json.load(gzip.open(os.path.join(RAW,'aur-meta.json.gz'),'rt'));by={r['Name']:r for r in aur2}
 replay=[]
 for u in pilot[:6]:
  cls,_,absent,_=classify(by[u['name']].get('Conflicts'),universe,u['name'])
  replay.append({'name':u['name'],'exact':cls==u['class'] and absent==u['absent']})
 ctrl=controls();F=sum(u['class']=='F' for u in pilot);N=sum(u['class']=='N' for u in pilot);U=sum(u['class']=='U' for u in pilot)
 sens=sum(u['sens_F'] for u in pilot)
 summary={'mods_aur_records':len(aur),'universe':len(universe),'official':off_sizes,'declarants':len(decl),
 'additional_pool':len(decl)-36,'pilot_F':F,'pilot_N':N,'pilot_U':U,'conclusive':F+N,
 'bounds':[f'{F}/36',f'{F+U}/36'],'sensitivity_F':sens,
 'supported_entries':sum(len(u['supported']) for u in pilot),'absent_entries':sum(len(u['absent']) for u in pilot),
 'controls':f"{sum(c['pass'] for c in ctrl)}/{len(ctrl)}",'replay':f"{sum(r['exact'] for r in replay)}/6",
 'sources':hashes,'GO':F>=3 and sens>=3 and F+N>=33 and len(decl)-36>=240 and all(c['pass'] for c in ctrl) and all(r['exact'] for r in replay)}
 json.dump(summary,open(os.path.join(BASE,'summary.json'),'w'),indent=2)
 json.dump(pilot,open(os.path.join(RAW,'pilot_units.json'),'w'),indent=2)
 json.dump(replay,open(os.path.join(RAW,'replay.json'),'w'),indent=2)
 json.dump(ctrl,open(os.path.join(RAW,'controls.json'),'w'),indent=2)
 print(json.dumps(summary,indent=2))
 print('F units',[(u['name'],u['absent']) for u in pilot if u['class']=='F'])
if __name__=='__main__':main()

def main_study():
    # next 240 hash-order declarants, same snapshot/classifier
    import json as _j
    aur=_j.load(gzip.open(os.path.join(RAW,'aur-meta.json.gz'),'rt'))
    universe={r['Name'] for r in aur if r.get('Name')}
    for r in aur:
        for e in r.get('Provides') or []:
            p=parse(e)
            if p:universe.add(p)
    for repo in ('core','extra','multilib'):
        n,p=official(os.path.join(RAW,repo+'.db'));universe|=n|p
    decl=[]
    for r in aur:
        if r.get('Maintainer') is not None:continue
        cls,sup,absent,uns=classify(r.get('Conflicts'),universe,r['Name'])
        if cls=='NOT_DECLARANT':continue
        decl.append({'name':r['Name'],'version':r.get('Version'),'class':cls,'supported':sup,'absent':absent,'unsupported':uns,'sens_F':any('.so' not in a for a in absent),'hash':hashlib.sha256(('p175:'+r['Name']).encode()).hexdigest()})
    decl.sort(key=lambda x:x['hash'])
    main=decl[36:276]
    F=sum(u['class']=='F' for u in main);N=sum(u['class']=='N' for u in main);U=sum(u['class']=='U' for u in main)
    censusF=sum(u['class']=='F' for u in decl)
    out={'main_F':F,'main_N':N,'main_U':U,'main_conclusive':F+N,'main_bounds':[f'{F}/240',f'{F+U}/240'],
    'main_sensitivity_F':sum(u['sens_F'] for u in main),'main_supported':sum(len(u['supported']) for u in main),
    'main_absent_entries':sum(len(u['absent']) for u in main),'census_F':censusF,'census_n':len(decl)}
    _j.dump(out,open(os.path.join(BASE,'main_summary.json'),'w'),indent=2)
    _j.dump(main,open(os.path.join(RAW,'main_units.json'),'w'),indent=2)
    print(_j.dumps(out,indent=2))
    print('main F sample',[(u['name'],u['absent']) for u in main if u['class']=='F'][:15])
